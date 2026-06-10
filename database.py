import os
import sys
from dotenv import load_dotenv
from cv_parser import evaluate_cv, extract_text_from_pdf
from db_manager import init_db, insert_candidate, get_all_candidates

# Load environment variables from .env
load_dotenv()

# Default Job Description to evaluate candidates against
JOB_DESCRIPTION = """
Aranan Nitelikler:
- Python programlama dilinde en az 3 yıl deneyim
- Streamlit ile web arayüzü geliştirmiş olmak
- SQL/PostgreSQL veritabanlarında deneyimli
- İyi derecede Türkçe ve İngilizce iletişim becerisi
"""

def generate_sample_cv(file_path):
    """
    Generates a sample CV PDF for Ahmet Yılmaz using ReportLab.
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        
        c = canvas.Canvas(file_path, pagesize=letter)
        width, height = letter
        
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, height - 80, "Ahmet Yilmaz - Ozgecmis")
        
        c.setFont("Helvetica", 11)
        c.drawString(100, height - 110, "E-posta: ahmet.yilmaz@email.com")
        c.drawString(100, height - 125, "Telefon: +90 532 123 45 67")
        c.drawString(100, height - 140, "Adres: Kadikoy, Istanbul")
        
        c.setFont("Helvetica-Bold", 12)
        c.drawString(100, height - 180, "Deneyim:")
        c.setFont("Helvetica", 11)
        c.drawString(100, height - 200, "- Senior Python Developer, XYZ Teknoloji (2022 - Gunumuz)")
        c.drawString(120, height - 215, "Streamlit ile veri analitigi web panelleri gelistirilmesi.")
        c.drawString(120, height - 230, "PostgreSQL ve Redis veritabani optimizasyonlari.")
        c.drawString(100, height - 250, "- Yazilim Gelistirici, ABC Yazilim (2020 - 2022)")
        c.drawString(120, height - 265, "Python/Django tabanli RESTful API gelistirilmesi.")
        
        c.setFont("Helvetica-Bold", 12)
        c.drawString(100, height - 300, "Egitim:")
        c.setFont("Helvetica", 11)
        c.drawString(100, height - 320, "- Bilgisayar Muhendisligi Lisans, Bogazici Universitesi (2016-2020)")
        
        c.setFont("Helvetica-Bold", 12)
        c.drawString(100, height - 360, "Yetenekler:")
        c.setFont("Helvetica", 11)
        c.drawString(100, height - 380, "- Python, Streamlit, Django, FastAPI")
        c.drawString(100, height - 395, "- SQL, PostgreSQL, SQLite, MongoDB")
        c.drawString(100, height - 410, "- Git, Docker, Agile/Scrum")
        
        c.save()
        print(f"[Sample CV] Örnek CV oluşturuldu: {file_path}")
        return True
    except Exception as e:
        print(f"[Sample CV] Örnek CV oluşturulurken hata oluştu: {e}")
        return False

def main():
    # 1. Read files in test-data folder
    test_data_dir = "test-data"
    if not os.path.exists(test_data_dir):
        print(f"'{test_data_dir}' klasörü bulunamadı. Oluşturuluyor...")
        os.makedirs(test_data_dir)
        generate_sample_cv(os.path.join(test_data_dir, "Ahmet_Yilmaz_CV.pdf"))
        
    pdf_files = [f for f in os.listdir(test_data_dir) if f.lower().endswith(".pdf")]
    
    if not pdf_files:
        print(f"'{test_data_dir}' klasöründe PDF dosyası bulunamadı. Örnek bir CV oluşturuluyor...")
        generate_sample_cv(os.path.join(test_data_dir, "Ahmet_Yilmaz_CV.pdf"))
        pdf_files = [f for f in os.listdir(test_data_dir) if f.lower().endswith(".pdf")]

    # Initialize DB
    init_db()
    
    print(f"\nToplam {len(pdf_files)} yeni CV dosyası bulundu. İşleniyor...\n")
    
    for pdf_file in pdf_files:
        pdf_path = os.path.join(test_data_dir, pdf_file)
        print(f"--- {pdf_file} işleniyor ---")
        
        # 2. PDF metin ayıklama yeteneği
        try:
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()
        except Exception as e:
            print(f"Hata: {pdf_file} okunamadı: {e}")
            continue
            
        print("PDF metin ayıklama yeteneği çalıştırılıyor...")
        text = extract_text_from_pdf(pdf_bytes)
        if not text:
            print(f"Hata: {pdf_file} dosyasından metin ayıklanamadı.")
            continue
            
        # 3. Verileri kaydet (Yapay Zeka ile değerlendirme ve DB'ye ekleme)
        print("Yapay Zeka ile CV değerlendiriliyor...")
        result = evaluate_cv(JOB_DESCRIPTION, pdf_bytes)
        
        if result:
            isim = result.get("isim", "Bilinmiyor")
            email = result.get("email", "")
            uygun_mu = result.get("uygun_mu", False)
            neden = result.get("neden", "-")
            
            # Veritabanına kaydet
            print("Veritabanına kaydediliyor...")
            insert_candidate(pdf_file, isim, email, uygun_mu, neden)
            print(f"Başarıyla kaydedildi: {isim} (Uygun mu: {uygun_mu})\n")
        else:
            print(f"Hata: {pdf_file} değerlendirilemedi.\n")

if __name__ == "__main__":
    main()
