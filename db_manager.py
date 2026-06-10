import sqlite3
import pandas as pd
from datetime import datetime
import os
import hashlib
from dotenv import load_dotenv

load_dotenv()

DB_FILE = "candidates.db"

def hash_password(password, username):
    salt = username.lower()
    return hashlib.sha256((password + salt).encode("utf-8")).hexdigest()

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            name TEXT,
            email TEXT,
            is_suitable BOOLEAN,
            reason TEXT,
            created_at TIMESTAMP
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password_hash TEXT,
            created_at TIMESTAMP
        )
    ''')
    
    # Eğer hiç kullanıcı yoksa varsayılan admin kullanıcısını ekle
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        admin_user = os.getenv("ADMIN_USERNAME")
        admin_pass = os.getenv("ADMIN_PASSWORD")
        if admin_user and admin_pass:
            admin_hash = hash_password(admin_pass, admin_user)
            cursor.execute('''
                INSERT INTO users (username, password_hash, created_at)
                VALUES (?, ?, ?)
            ''', (admin_user, admin_hash, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        else:
            print("Uyarı: ADMIN_USERNAME veya ADMIN_PASSWORD çevresel değişkenleri tanımlanmamış. Varsayılan yönetici hesabı oluşturulmadı.")
        
    conn.commit()
    conn.close()

def register_user(username, password):
    if not username or not password:
        return False, "Kullanıcı adı veya şifre boş olamaz."
    
    username = username.strip()
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        # Önce kullanıcı adı var mı kontrol edelim
        cursor.execute("SELECT id FROM users WHERE LOWER(username) = LOWER(?)", (username,))
        if cursor.fetchone():
            conn.close()
            return False, "Bu kullanıcı adı zaten alınmış."
        
        password_hash = hash_password(password, username)
        cursor.execute('''
            INSERT INTO users (username, password_hash, created_at)
            VALUES (?, ?, ?)
        ''', (username, password_hash, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
        return True, "Kayıt başarıyla gerçekleştirildi."
    except Exception as e:
        conn.close()
        return False, f"Kayıt sırasında hata oluştu: {str(e)}"

def authenticate_user(username, password):
    if not username or not password:
        return False
    
    username = username.strip()
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT password_hash FROM users WHERE LOWER(username) = LOWER(?)", (username,))
        row = cursor.fetchone()
        conn.close()
        if row:
            stored_hash = row[0]
            if stored_hash == hash_password(password, username):
                return True
        return False
    except Exception:
        conn.close()
        return False


def insert_candidate(filename, name, email, is_suitable, reason):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO candidates (filename, name, email, is_suitable, reason, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (filename, name, email, is_suitable, reason, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def get_all_candidates():
    if not os.path.exists(DB_FILE):
        return pd.DataFrame()
        
    conn = sqlite3.connect(DB_FILE)
    # is_suitable boolean degerini SQL read kısmında dönüştürür.
    df = pd.read_sql_query("SELECT * FROM candidates ORDER BY created_at DESC", conn)
    conn.close()
    
    if not df.empty:
        df["is_suitable"] = df["is_suitable"].astype(bool)
        
    return df

def clear_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM candidates')
    conn.commit()
    conn.close()
