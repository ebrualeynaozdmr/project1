import streamlit as st
import pandas as pd
import os
from cv_parser import evaluate_cv
from email_sender import send_acceptance_email
from db_manager import init_db, insert_candidate, get_all_candidates, clear_db, register_user, authenticate_user

# Veritabanını ilk yüklemede başlat
init_db()

if "current_page" not in st.session_state:
    st.session_state["current_page"] = "💼 CV Analiz Arayüzü"

st.set_page_config(
    page_title="AI CV Tarayıcı",
    page_icon="💼",
    layout="wide"
)

# Minimal ve şık CSS
st.markdown("""
    <style>
    .main {background-color: #f7f9fc;}
    .stButton>button {width: 100%; border-radius: 8px; background-color: #4F46E5; color: white;}
    .stButton>button:hover {background-color: #4338CA; color: white;}
    .reportview-container {background: #f7f9fc;}
    h1 {color: #1F2937; font-family: 'Inter', sans-serif;}
    h2, h3 {color: #374151; font-family: 'Inter', sans-serif;}
    .success-text {color: #059669; font-weight: bold;}
    .fail-text {color: #DC2626; font-weight: bold;}
    </style>
""", unsafe_allow_html=True)

# ================= LOGIN KONTROLÜ =================
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if not st.session_state["authenticated"]:
    # Sayfayı yatayda üç parçaya bölüp form içeriğini ortalıyoruz
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 2, 1])
    
    with c2:
        st.markdown("<h2 style='text-align: center; color: #1F2937;'>🔐 Giriş Yap / Kayıt Ol</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #6b7280; margin-bottom: 2rem;'>CV Tarayıcı otomasyon sistemine erişmek için giriş yapın veya kayıt olun.</p>", unsafe_allow_html=True)
        
        tab_login, tab_register = st.tabs(["🔑 Giriş Yap", "📝 Kayıt Ol"])
        
        with tab_login:
            username = st.text_input("Kullanıcı Adı", placeholder="Kullanıcı adınızı girin...", key="login_username")
            password = st.text_input("Şifre", type="password", placeholder="Şifrenizi girin...", key="login_password")
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Giriş Yap", type="primary", use_container_width=True, key="login_btn"):
                if authenticate_user(username, password):
                    st.session_state["authenticated"] = True
                    st.rerun()
                else:
                    st.error("❌ Hatalı kullanıcı adı veya şifre!")
                    
        with tab_register:
            new_username = st.text_input("Yeni Kullanıcı Adı", placeholder="Yeni bir kullanıcı adı belirleyin...", key="reg_username")
            new_password = st.text_input("Şifre", type="password", placeholder="Güçlü bir şifre girin...", key="reg_password")
            confirm_password = st.text_input("Şifre Tekrar", type="password", placeholder="Şifrenizi tekrar girin...", key="reg_confirm")
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Kayıt Ol", type="primary", use_container_width=True, key="reg_btn"):
                if not new_username or not new_password:
                    st.error("❌ Kullanıcı adı ve şifre alanları boş bırakılamaz!")
                elif new_password != confirm_password:
                    st.error("❌ Girdiğiniz şifreler eşleşmiyor!")
                else:
                    success, msg = register_user(new_username, new_password)
                    if success:
                        st.success(f"🎉 {msg} Giriş Yap sekmesinden giriş yapabilirsiniz.")
                    else:
                        st.error(f"❌ {msg}")
                
    st.stop() # Başarılı bir giriş gerçekleşmeden alt satırlardaki hiçbir kod bölümünün çalışmamasını sağlar.
# ===================================================

st.title("💼 AI Destekli CV Tarama ve Otomasyon Sistemi")
st.markdown("Bu sistem, adayların yüklenen özgeçmişlerini (**CV**) yapay zeka aracılığıyla **İş Tanımı** ile eşleştirerek en uygun adayları seçer ve dilerseniz onlara otomatik **Mülakat Davet** maili atar.")
st.divider()

# Yan Menü: Ayarlar Kontrolü
with st.sidebar:
    if st.button("🚪 Çıkış Yap"):
        st.session_state["authenticated"] = False
        st.rerun()
        
    st.divider()
    st.header("⚙️ Sistem Durumu")
    
    api_key_val = os.getenv("GEMINI_API_KEY", "")
    smtp_email_val = os.getenv("SMTP_EMAIL", "")
    smtp_password_val = os.getenv("SMTP_PASSWORD", "")
    
    api_key_valid = api_key_val and api_key_val != "GEMINI_API_KEY" and len(api_key_val.strip()) > 10
    api_key_status = "✅ Tanımlı" if api_key_valid else "❌ Eksik veya Geçersiz"
    
    smtp_valid = smtp_email_val and smtp_email_val != "ornek@gmail.com" and smtp_password_val and smtp_password_val != "uygulama_sifresi_buraya"
    smtp_email_status = "✅ Tanımlı" if smtp_valid else "❌ Eksik veya Geçersiz"
    
    st.markdown(f"**Gemini API Anahtarı:** {api_key_status}")
    st.markdown(f"**Mail Gönderici:** {smtp_email_status}")
    
    st.divider()
    st.header("🛠️ Ayarları Güncelle")
    st.info("Bilgileri girip 'Kaydet' butonuna bastığınızda, ayarlarınız otomatik olarak güncellenecektir.")
    
    new_api_key = st.text_input("Gemini API Anahtarı", value=api_key_val if api_key_val != "GEMINI_API_KEY" else "", type="password", placeholder="AIzaSy...")
    new_smtp_email = st.text_input("SMTP Gönderici E-posta", value=smtp_email_val if smtp_email_val != "ornek@gmail.com" else "", placeholder="ornek@gmail.com")
    new_smtp_password = st.text_input("SMTP Uygulama Şifresi", value=smtp_password_val if smtp_password_val != "uygulama_sifresi_buraya" else "", type="password", placeholder="xxxx xxxx xxxx xxxx")
    
    if st.button("💾 Ayarları Kaydet", use_container_width=True):
        # Read current .env content to preserve existing keys (e.g. ADMIN_USERNAME, ADMIN_PASSWORD)
        updates = {
            "GEMINI_API_KEY": new_api_key if new_api_key else "GEMINI_API_KEY",
            "SMTP_EMAIL": new_smtp_email if new_smtp_email else "ornek@gmail.com",
            "SMTP_PASSWORD": new_smtp_password if new_smtp_password else "uygulama_sifresi_buraya"
        }
        
        lines = []
        keys_updated = set()
        if os.path.exists(".env"):
            with open(".env", "r", encoding="utf-8") as f:
                lines = f.readlines()
                
        new_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and "=" in stripped:
                key, _ = stripped.split("=", 1)
                key = key.strip()
                if key in updates:
                    new_lines.append(f'{key}="{updates[key]}"\n')
                    keys_updated.add(key)
                    continue
            new_lines.append(line)
            
        for key, val in updates.items():
            if key not in keys_updated:
                new_lines.append(f'{key}="{val}"\n')
                
        with open(".env", "w", encoding="utf-8") as f:
            f.writelines(new_lines)
        
        # Çevresel değişkenleri güncelle
        os.environ["GEMINI_API_KEY"] = new_api_key if new_api_key else "GEMINI_API_KEY"
        os.environ["SMTP_EMAIL"] = new_smtp_email if new_smtp_email else "ornek@gmail.com"
        os.environ["SMTP_PASSWORD"] = new_smtp_password if new_smtp_password else "uygulama_sifresi_buraya"
        
        # Gemini yapılandırmasını güncelle
        if new_api_key and new_api_key != "GEMINI_API_KEY":
            from google import genai
            # Yeni API anahtarı çevresel değişken olarak kaydedildiğinden cv_parser dinamik olarak kullanacaktır.
            
        st.success("✅ Ayarlar başarıyla kaydedildi!")
        st.rerun()
        
    st.divider()
    show_db = st.checkbox("🗄️ Geçmiş Kayıtları (Veritabanı) Göster")
    
    st.divider()
    st.subheader("🤖 Ajan Dosyaları (.agents)")
    agent_categories = ["Seçiniz...", "Kurallar (Rules)", "Yetenekler (Skills)", "İş Akışları (Workflows)"]
    selected_cat = st.selectbox("Kategori Seçin", agent_categories, key="agent_cat_selector")
    
    if selected_cat != "Seçiniz...":
        cat_dir = {
            "Kurallar (Rules)": ".agents/rules",
            "Yetenekler (Skills)": ".agents/skills",
            "İş Akışları (Workflows)": ".agents/workflows"
        }[selected_cat]
        
        if os.path.exists(cat_dir):
            files = [f for f in os.listdir(cat_dir) if f.endswith(".md")]
            if files:
                selected_file = st.selectbox("Dosya Seçin", files, key="agent_file_selector")
                file_path = os.path.join(cat_dir, selected_file)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        file_content = f.read()
                    st.markdown("---")
                    st.markdown(file_content)
                except Exception as e:
                    st.error(f"Dosya okuma hatası: {e}")
            else:
                st.info("Bu kategoride markdown dosyası bulunamadı.")
        else:
            st.error(f"Klasör bulunamadı: {cat_dir}")

# Ana Konteynerler
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("1. Kriterleri Belirleyin")
    job_description = st.text_area("Adayda aranan özellikler, işin tanımı: (Ne kadar detaylı olursa o kadar iyi analiz edilir)", height=250, placeholder="- En az 3 yıl Python tecrübesi\n- Streamlit kütüphanesine hakimiyet\n- SQL veritabanı bilgisi...")

with col2:
    st.subheader("2. CV'leri Yükleyin")
    uploaded_files = st.file_uploader("Değerlendirilecek PDF formatındaki özgeçmişleri seçin:", accept_multiple_files=True, type=['pdf'])

# Analiz Süreci
if st.button("🚀 Analizi Başlat", type="primary"):
    if not job_description:
        st.error("Lütfen bir İş Tanımı (aranan özellikler) girin!")
    elif not uploaded_files:
        st.error("Lütfen taranacak CV'leri (PDF) yükleyin!")
    elif not os.getenv("GEMINI_API_KEY"):
         st.error("Gemini API anahtarı ayarlanmamış! Lütfen `.env` dosyasına anahtarınızı ekleyin.")
    else:
        # Analiz başladı
        st.session_state["results"] = []  # Sonuçları state'te tutalım (tekrardan mail atarken silinmemesi için)
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for idx, uploaded_file in enumerate(uploaded_files):
            status_text.text(f"{uploaded_file.name} analiz ediliyor...")
            
            # 1. PDF Byte verisini oku
            pdf_bytes = uploaded_file.read()
            
            # 2. Yapay zeka değerlendirmesi
            if pdf_bytes:
                res = evaluate_cv(job_description, pdf_bytes)
                if res:
                    isim = res.get("isim", "Bilinmiyor")
                    email = res.get("email", "")
                    uygun_mu = res.get("uygun_mu", False)
                    neden = res.get("neden", "-")
                    
                    st.session_state["results"].append({
                        "Dosya": uploaded_file.name,
                        "İsim": isim,
                        "Email": email,
                        "Uygun Mu": uygun_mu,
                        "Neden": neden
                    })
                    
                    # Veritabanına da kalıcı olarak ekle
                    insert_candidate(uploaded_file.name, isim, email, uygun_mu, neden)
                else:
                    st.session_state["results"].append({
                        "Dosya": uploaded_file.name,
                        "İsim": "Hata",
                        "Email": "",
                        "Uygun Mu": False,
                        "Neden": "Analiz gerçekleştirilemedi."
                    })
            else:
                st.session_state["results"].append({
                        "Dosya": uploaded_file.name,
                        "İsim": "Okunamadı",
                        "Email": "",
                        "Uygun Mu": False,
                        "Neden": "PDF içeriği okunabilir metin barındırmıyor."
                    })
            
            # Progress bar'ı güncelle
            progress_bar.progress((idx + 1) / len(uploaded_files))
            
        status_text.success("Analiz tamamlandı!")

st.divider()

# Eğer sonuçlar varsa Listele
if "results" in st.session_state and len(st.session_state["results"]) > 0:
    st.subheader("📊 Analiz Sonuçları")
    
    # Uygun ve uygun olmayanlar diye filtreleme
    approved = [r for r in st.session_state["results"] if r["Uygun Mu"]]
    rejected = [r for r in st.session_state["results"] if not r["Uygun Mu"]]

    # İki tab'da göster
    tab1, tab2 = st.tabs([f"✅ Kabul Edilenler ({len(approved)})", f"❌ Reddedilenler ({len(rejected)})"])
    
    with tab1:
        if approved:
            col_list, col_detail = st.columns([1, 2], gap="medium")
            with col_list:
                st.write("**Aday Listesi**")
                candidate_names = [f"👤 {r['İsim']} ({r['Dosya']})" for r in approved]
                selected_candidate_name = st.radio("Seçilen Aday", candidate_names, key="approved_selector", label_visibility="collapsed")
                selected_idx = candidate_names.index(selected_candidate_name)
                selected_candidate = approved[selected_idx]
            
            with col_detail:
                st.markdown(f"### 👤 {selected_candidate['İsim']}")
                st.markdown(f"**Dosya Adı:** `{selected_candidate['Dosya']}`")
                st.markdown(f"**E-posta:** `{selected_candidate['Email'] or 'Belirtilmemiş'}`")
                
                st.markdown("##### 📝 Uygunluk / Kabul Gerekçesi")
                st.success(selected_candidate['Neden'])
                
                st.divider()
                
                st.markdown("##### 📧 Adaya Bilgilendirme")
                col_mail_btn1, col_mail_btn2 = st.columns(2)
                with col_mail_btn1:
                    if st.button("Mülakat Davet E-postası Gönder", key=f"send_mail_single_{selected_idx}"):
                        if not os.getenv("SMTP_EMAIL") or not os.getenv("SMTP_PASSWORD"):
                            st.error("SMTP Mail ayarları .env dosyasında eksik! Mail gönderilemez.")
                        elif not selected_candidate["Email"]:
                            st.warning("Bu adayın e-posta adresi bulunamadığı için mail gönderilemiyor.")
                        else:
                            with st.spinner("E-posta gönderiliyor..."):
                                success, msg = send_acceptance_email(selected_candidate['Email'], selected_candidate['İsim'])
                            if success:
                                st.success(msg)
                            else:
                                st.error(msg)
                with col_mail_btn2:
                    if st.button("📧 Tüm Kabul Edilenlere Mail Gönder", key="send_all_approved_mail"):
                        if not os.getenv("SMTP_EMAIL") or not os.getenv("SMTP_PASSWORD"):
                            st.error("SMTP Mail ayarları .env dosyasında eksik! Mail gönderilemez.")
                        else:
                            success_count = 0
                            for candidate in approved:
                                if candidate["Email"]:
                                    with st.spinner(f"{candidate['Email']} adresine gönderiliyor..."):
                                        success, msg = send_acceptance_email(candidate['Email'], candidate['İsim'])
                                    if success:
                                        success_count += 1
                                        st.success(msg)
                                    else:
                                        st.error(msg)
                                else:
                                    st.warning(f"{candidate['İsim']} adayı için e-posta adresi bulunamadığı için atlandı.")
                            st.success(f"Toplam {success_count} mail başarıyla gönderildi!")
        else:
            st.info("Kriterlere uyan aday bulunamadı.")
            
    with tab2:
        if rejected:
            col_list, col_detail = st.columns([1, 2], gap="medium")
            with col_list:
                st.write("**Aday Listesi**")
                candidate_names = [f"👤 {r['İsim']} ({r['Dosya']})" for r in rejected]
                selected_candidate_name = st.radio("Seçilen Aday", candidate_names, key="rejected_selector", label_visibility="collapsed")
                selected_idx = candidate_names.index(selected_candidate_name)
                selected_candidate = rejected[selected_idx]
            
            with col_detail:
                st.markdown(f"### 👤 {selected_candidate['İsim']}")
                st.markdown(f"**Dosya Adı:** `{selected_candidate['Dosya']}`")
                st.markdown(f"**E-posta:** `{selected_candidate['Email'] or 'Belirtilmemiş'}`")
                
                st.markdown("##### ❌ Reddedilme Gerekçesi")
                st.error(selected_candidate['Neden'])
        else:
            st.info("Bütün adaylar iş tanımına uygun görünüyor!")

# Veritabanı Görüntüleme Bölümü
if show_db:
    st.divider()
    st.subheader("🗄️ Geçmişte Taranan Tüm CV'ler (Veritabanı)")
    df_db = get_all_candidates()
    
    if not df_db.empty:
        # Daha güzel bir görünüm için is_suitable boolean değerini mapping ile emojiye çevirelim
        df_display = df_db.copy()
        df_display['is_suitable'] = df_display['is_suitable'].apply(lambda x: '✅ Uygun' if x else '❌ Uygun Değil')
        st.dataframe(df_display, use_container_width=True)
        
        if st.button("🗑️ Tüm Veritabanını Temizle", type="secondary"):
            clear_db()
            st.rerun()
    else:
        st.info("Veritabanında henüz hiçbir CV analizi kaydı bulunmuyor.")

