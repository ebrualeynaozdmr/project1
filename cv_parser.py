import json
import os
import io
from pypdf import PdfReader
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()

class CVAnalysis(BaseModel):
    isim: str
    email: str
    uygun_mu: bool
    neden: str

def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key and api_key != "GEMINI_API_KEY":
        return genai.Client(api_key=api_key)
    return genai.Client()

def extract_text_from_pdf(pdf_bytes):
    try:
        pdf_file = io.BytesIO(pdf_bytes)
        reader = PdfReader(pdf_file)
        lines = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                for line in text.splitlines():
                    # Satır satır oku
                    lines.append(line)
        print(f"[PDF Metin Ayıklama] {len(reader.pages)} sayfa ve {len(lines)} satır başarıyla okundu.")
        return "\n".join(lines)
    except Exception as e:
        print(f"PDF metin ayıklama hatası: {e}")
        return ""

def evaluate_cv(job_description, pdf_bytes):
    try:
        # pypdf ile PDF metnini ayıkla ve satır satır oku
        extracted_text = extract_text_from_pdf(pdf_bytes)
        
        prompt = f"""
        Aşağıda bir İş Tanımı (Aranan Özellikler) ve bir adayın Özgeçmiş (CV) metni verilmiştir.
        Adayın bu iş tanımına uygun olup olmadığını detaylı bir şekilde analiz et.
        
        İş Tanımı:
        {job_description}

        Adayın Özgeçmiş Metni:
        {extracted_text}
        """
        
        client = get_client()
        
        models_to_try = ['gemini-2.5-flash', 'gemini-2.5-flash-lite', 'gemini-flash-latest']
        last_exception = None
        
        for model_name in models_to_try:
            try:
                print(f"[Gemini Analiz] {model_name} ile istek gönderiliyor...")
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=CVAnalysis,
                        temperature=0.2,
                        top_p=0.95,
                        top_k=40,
                        max_output_tokens=1024,
                    ),
                )
                result = json.loads(response.text)
                return result
            except Exception as e:
                error_str = str(e).lower()
                # 503 UNAVAILABLE, 429 veya kota/aşırı yoğunluk durumlarında fallback yapalım
                if "503" in error_str or "unavailable" in error_str or "quota" in error_str or "exhausted" in error_str or "429" in error_str:
                    print(f"[Model Fallback] {model_name} başarısız oldu ({e}). Diğer model deneniyor...")
                    last_exception = e
                    continue
                else:
                    # Yetkilendirme (401) vb. kritik hatalarda doğrudan hata fırlat
                    raise e
                    
        if last_exception:
            raise last_exception
            
    except Exception as e:
        from security_utils import sanitize_sensitive_data
        error_msg = sanitize_sensitive_data(str(e))
        print(f"Hata oluştu: {error_msg}")
        
        # Hata tipine göre kullanıcı dostu bir nesne dönelim
        if "API_KEY_INVALID" in error_msg or "API key not valid" in error_msg or "UNAUTHENTICATED" in error_msg:
            return {
                "isim": "Hata",
                "email": "",
                "uygun_mu": False,
                "neden": "Hata: Tanımlanan Gemini API anahtarı geçersiz! Lütfen sol menüdeki 'Ayarları Güncelle' kısmına geçerli bir API anahtarı (AIzaSy...) girip kaydedin."
            }
        elif "quota" in error_msg.lower() or "ResourceExhausted" in error_msg or "429" in error_msg:
            return {
                "isim": "Hata",
                "email": "",
                "uygun_mu": False,
                "neden": "Hata: Gemini API kullanım kotası sınırına ulaşıldı veya model aşırı yoğun. Lütfen bir süre bekleyin veya farklı bir API anahtarı kullanın."
            }
        elif "503" in error_msg or "unavailable" in error_msg.lower():
            return {
                "isim": "Hata",
                "email": "",
                "uygun_mu": False,
                "neden": "Hata: Gemini sunucuları şu anda aşırı yoğun (503 Service Unavailable). Lütfen birkaç saniye sonra tekrar deneyin."
            }
        else:
            return {
                "isim": "Hata",
                "email": "",
                "uygun_mu": False,
                "neden": f"Hata: Analiz sırasında teknik bir sorun oluştu ({error_msg[:100]})."
            }
