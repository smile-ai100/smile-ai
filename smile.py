import streamlit as st
import os
import io
import math
import time
import re
import html
import random
import hashlib
import sqlite3
from urllib.parse import quote_plus
import requests
import pandas as pd
import yfinance as yf
from datetime import datetime, date, time as dt_time
from PIL import Image
from pypdf import PdfReader
from gtts import gTTS
from google import genai
from google.genai import types
from ddgs import DDGS

# ==========================================
# ⚙️ SİSTEM AYARLARI
# ==========================================
DEFAULT_API_KEY = os.environ.get("GEMINI_API_KEY", "AQ.Ab8RN6LaVSaObXRERYhecRt6ozpN611I9GfRuoKaS5n0AkRxhg")
DB_NAME = "smile_db.sqlite"

st.set_page_config(page_title="Smile AI — Enterprise AI Operating System", page_icon="🤖", layout="wide")

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True
if "ui_lang" not in st.session_state:
    st.session_state.ui_lang = "🇺🇸 EN"

# ==========================================
# 🎨 KOYU / AÇIK TEMA & KURUMSAL CSS
# ==========================================
def tema_css_uygula(koyu_mod=True):
    if koyu_mod:
        bg_main = "#0E1117"
        bg_sidebar = "#141821"
        bg_card = "linear-gradient(145deg, #171B26, #1F2433)"
        text_main = "#F3F4F6"
        text_muted = "#9CA3AF"
        border_gold = "rgba(212, 175, 55, 0.45)"
        input_bg = "#1A1F2C"
    else:
        bg_main = "#FAF9F6"
        bg_sidebar = "#F2EFE9"
        bg_card = "linear-gradient(145deg, #1B1812, #2B2416)"
        text_main = "#18181B"
        text_muted = "#52525B"
        border_gold = "rgba(184, 134, 11, 0.45)"
        input_bg = "#FFFFFF"

    st.markdown(
        f"<meta name='google' content='notranslate'><style>"
        f"html{{translate:no;}}"
        f".stApp{{background-color:{bg_main};color:{text_main};}}"
        f"section[data-testid='stSidebar']{{background-color:{bg_sidebar};border-right:1px solid {border_gold};}}"
        f".smile-header-wrap{{display:flex;align-items:center;gap:14px;margin-bottom:4px;}}"
        f".smile-gold-badge{{width:48px;height:48px;border-radius:14px;background:linear-gradient(145deg,#1b1812,#2b2416);"
        f"border:1.5px solid rgba(212,175,55,0.65);box-shadow:0 6px 18px rgba(184,134,11,0.18);"
        f"display:flex;align-items:center;justify-content:center;flex-shrink:0;}}"
        f".smile-main-title{{font-size:1.85rem;font-weight:700;line-height:1.15;margin:0;letter-spacing:-0.02em;color:{text_main};}}"
        f".pomodoro-box,.scorecard-box{{border:1.5px solid rgba(212,175,55,0.55);border-radius:14px;padding:16px;"
        f"background:{bg_card};color:#fff8dc;margin-bottom:12px;}}"
        f".pomodoro-box{{text-align:center;}}"
        f".pomodoro-time{{font-size:2.5rem;font-weight:700;color:#fff8dc;letter-spacing:0.04em;margin:4px 0;}}"
        f"[data-testid='stChatInput']>div{{border-radius:14px !important;border:1.5px solid {border_gold} !important;"
        f"background-color:{input_bg} !important;padding:3px 8px !important;}}"
        f"[data-testid='stChatInput']>div:focus-within{{border-color:#d4af37 !important;box-shadow:0 6px 20px rgba(212,175,55,0.22) !important;}}"
        f"div[data-testid='stMetric']{{border:1px solid {border_gold};border-radius:12px;padding:10px 14px;"
        f"background:{'rgba(23,27,38,0.85)' if koyu_mod else 'rgba(255,255,255,0.85)'};}}"
        f".stCaption{{color:{text_muted} !important;}}"
        f"</style>",
        unsafe_allow_html=True
    )

tema_css_uygula(st.session_state.dark_mode)

SMILE_ALTIN_LOGO_SVG = (
    "<div class='smile-gold-badge' title='Enterprise AI'>"
    "<svg width='32' height='32' viewBox='0 0 64 64' fill='none' xmlns='http://www.w3.org/2000/svg'>"
    "<defs><linearGradient id='smileGoldGrad' x1='10' y1='8' x2='54' y2='56' gradientUnits='userSpaceOnUse'>"
    "<stop offset='0%' stop-color='#FFF0A6'/><stop offset='50%' stop-color='#D4AF37'/><stop offset='100%' stop-color='#8C6210'/>"
    "</linearGradient></defs>"
    "<circle cx='32' cy='33' r='22' stroke='url(#smileGoldGrad)' stroke-width='2.3'/>"
    "<path d='M14 23C19 13 45 13 50 23' stroke='url(#smileGoldGrad)' stroke-width='2.4' stroke-linecap='round'/>"
    "<rect x='18' y='26' width='11' height='8' rx='2.5' stroke='url(#smileGoldGrad)' stroke-width='2.2'/>"
    "<rect x='35' y='26' width='11' height='8' rx='2.5' stroke='url(#smileGoldGrad)' stroke-width='2.2'/>"
    "<line x1='29' y1='30' x2='35' y2='30' stroke='url(#smileGoldGrad)' stroke-width='2.2'/>"
    "<circle cx='23.5' cy='30' r='1.5' fill='#FFF0A6'/>"
    "<circle cx='40.5' cy='30' r='1.5' fill='#FFF0A6'/>"
    "<path d='M32 31L30.8 36H33.2' stroke='url(#smileGoldGrad)' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/>"
    "<path d='M24 42C26.5 45.2 29.2 46.5 32 46.5C34.8 46.5 37.5 45.2 40 42' stroke='url(#smileGoldGrad)' stroke-width='2.4' stroke-linecap='round'/>"
    "</svg></div>"
)

def smile_baslik_goster(baslik_metni):
    guvenli_baslik = html.escape(baslik_metni)
    html_satir = f"<div class='smile-header-wrap'>{SMILE_ALTIN_LOGO_SVG}<div class='smile-main-title'>{guvenli_baslik}</div></div>"
    st.markdown(html_satir, unsafe_allow_html=True)

def guvenli_sayi(deger):
    if deger is None:
        return None
    try:
        sayi = float(deger)
        if math.isnan(sayi) or math.isinf(sayi):
            return None
        return sayi
    except Exception:
        return None

BILINEN_GLOBAL_SEMBOLLER = {
    "AAPL", "MSFT", "NVDA", "TSLA", "AMZN", "GOOGL", "GOOG", "META", "NFLX",
    "AMD", "INTC", "SPY", "QQQ", "VOO", "BRK-B", "JPM", "BAC", "V", "MA",
    "DIS", "KO", "PEP", "WMT", "NKE", "BABA", "PLTR", "COIN", "UBER", "ORCL"
}

def sembol_normalize_et(ham_sembol):
    temiz = ham_sembol.strip().upper().replace(" ", "")
    if not temiz:
        return ""
    if "." in temiz or "=" in temiz or "-" in temiz or "^" in temiz:
        return temiz
    if temiz in BILINEN_GLOBAL_SEMBOLLER:
        return temiz
    if temiz.isalpha() and 4 <= len(temiz) <= 6:
        return f"{temiz}.IS"
    return temiz

def df_csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8-sig")

def safe_pdf_text(text):
    tr_map = str.maketrans("çğıöşüÇĞİÖŞÜ₺€", "cgiosuCGIOSUTLE")
    cleaned = (text or "").translate(tr_map)
    return cleaned.encode("latin-1", "replace").decode("latin-1")

def dokuman_dosya_uret(icerik, format_secim):
    temiz_metin = icerik or ""
    if format_secim == "DOCX (.docx)":
        try:
            from docx import Document
            doc = Document()
            for satir in temiz_metin.split("\n"):
                doc.add_paragraph(satir)
            buf = io.BytesIO()
            doc.save(buf)
            buf.seek(0)
            return buf.read(), "smile_document.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        except Exception:
            return temiz_metin.encode("utf-8"), "smile_document.txt", "text/plain"
    elif format_secim == "PDF (.pdf)":
        try:
            from fpdf import FPDF
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=11)
            pdf.multi_cell(0, 7, safe_pdf_text(temiz_metin))
            return bytes(pdf.output(dest="S")), "smile_document.pdf", "application/pdf"
        except Exception:
            return temiz_metin.encode("utf-8"), "smile_document.txt", "text/plain"
    elif format_secim == "Python (.py)":
        return temiz_metin.encode("utf-8"), "smile_code.py", "text/x-python"
    elif format_secim == "HTML (.html)":
        return temiz_metin.encode("utf-8"), "smile_page.html", "text/html"
    else:
        return temiz_metin.encode("utf-8"), "smile_document.txt", "text/plain"

def fatura_pdf_uret(sirket_adi, musteri_adi, musteri_email, fatura_no, kalem_aciklama, tutar, vergi_orani, para_birimi="$", belge_tipi="INVOICE", kurumsal_footer=""):
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 18)
        pdf.cell(0, 12, safe_pdf_text(sirket_adi.upper()), ln=True)
        pdf.set_font("Arial", "", 10)
        pdf.cell(0, 6, f"{belge_tipi} #: {safe_pdf_text(fatura_no)}   |   DATE: {datetime.now().strftime('%Y-%m-%d')}", ln=True)
        pdf.ln(8)
        pdf.set_font("Arial", "B", 11)
        pdf.cell(0, 7, "PREPARED FOR:", ln=True)
        pdf.set_font("Arial", "", 11)
        pdf.cell(0, 6, safe_pdf_text(musteri_adi), ln=True)
        if musteri_email:
            pdf.cell(0, 6, safe_pdf_text(musteri_email), ln=True)
        pdf.ln(10)
        pdf.set_font("Arial", "B", 11)
        pdf.cell(130, 9, "SERVICE / DELIVERABLE", border=1)
        pdf.cell(55, 9, "AMOUNT", border=1, ln=True, align="R")
        pdf.set_font("Arial", "", 11)
        pdf.cell(130, 10, safe_pdf_text(kalem_aciklama[:65]), border=1)
        pdf.cell(55, 10, f"{safe_pdf_text(para_birimi)}{tutar:,.2f}", border=1, ln=True, align="R")
        vergi_tutar = tutar * (vergi_orani / 100.0)
        genel_toplam = tutar + vergi_tutar
        pdf.ln(4)
        pdf.cell(130, 8, "Subtotal:", align="R")
        pdf.cell(55, 8, f"{safe_pdf_text(para_birimi)}{tutar:,.2f}", ln=True, align="R")
        pdf.cell(130, 8, f"Tax ({vergi_orani:.1f}%):", align="R")
        pdf.cell(55, 8, f"{safe_pdf_text(para_birimi)}{vergi_tutar:,.2f}", ln=True, align="R")
        pdf.set_font("Arial", "B", 12)
        pdf.cell(130, 10, "TOTAL:", align="R")
        pdf.cell(55, 10, f"{safe_pdf_text(para_birimi)}{genel_toplam:,.2f}", ln=True, align="R")
        pdf.ln(14)
        pdf.set_font("Arial", "I", 9)
        alt_bilgi = kurumsal_footer.strip() if kurumsal_footer.strip() else f"Generated securely via {sirket_adi} AI Operating System."
        pdf.multi_cell(0, 6, safe_pdf_text(alt_bilgi))
        return bytes(pdf.output(dest="S")), f"{belge_tipi}_{fatura_no}.pdf", "application/pdf"
    except Exception:
        metin = f"{sirket_adi}\n{belge_tipi} #{fatura_no}\nClient: {musteri_adi}\nItem: {kalem_aciklama}\nTotal: {para_birimi}{tutar * (1 + vergi_orani/100):,.2f}\n{kurumsal_footer}"
        return metin.encode("utf-8"), f"{belge_tipi}_{fatura_no}.txt", "text/plain"

def yonetim_karnesi_pdf_uret(sirket_adi, kullanici, skor, ozet_satirlar, kurumsal_footer=""):
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, safe_pdf_text(f"{sirket_adi} — WEEKLY EXECUTIVE SCORECARD"), ln=True)
        pdf.set_font("Arial", "", 10)
        pdf.cell(0, 6, f"Generated by: {safe_pdf_text(kullanici.upper())} | Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True)
        pdf.ln(6)
        pdf.set_font("Arial", "B", 13)
        pdf.cell(0, 9, f"OPERATIONAL HEALTH SCORE: {skor} / 100", ln=True)
        pdf.ln(4)
        pdf.set_font("Arial", "", 11)
        for satir in ozet_satirlar:
            pdf.multi_cell(0, 7, safe_pdf_text(f"- {satir}"))
        if kurumsal_footer.strip():
            pdf.ln(10)
            pdf.set_font("Arial", "I", 9)
            pdf.multi_cell(0, 6, safe_pdf_text(kurumsal_footer))
        return bytes(pdf.output(dest="S")), "Executive_Scorecard.pdf", "application/pdf"
    except Exception:
        metin = "\n".join(ozet_satirlar)
        return metin.encode("utf-8"), "Executive_Scorecard.txt", "text/plain"

def destek_widget_kodu_uret(sirket_adi, renk_hex="#D4AF37", karsilama="Hi! How can our team help you today?"):
    guvenli_ad = html.escape(sirket_adi)
    guvenli_karsilama = html.escape(karsilama)
    return f"""<!-- {guvenli_ad} AI Live Support Widget -->
<div id="smile-ai-widget" style="position:fixed;bottom:20px;right:20px;z-index:9999;font-family:sans-serif;">
  <div id="smile-chat-box" style="display:none;width:320px;background:#161618;color:#fff;border:1px solid {renk_hex};border-radius:14px;overflow:hidden;box-shadow:0 12px 30px rgba(0,0,0,0.35);margin-bottom:10px;">
    <div style="background:{renk_hex};color:#111;padding:12px 14px;font-weight:700;display:flex;justify-content:space-between;">
      <span>{guvenli_ad} Support</span>
      <span style="cursor:pointer;" onclick="document.getElementById('smile-chat-box').style.display='none'">✕</span>
    </div>
    <div id="smile-msgs" style="padding:12px;height:210px;overflow-y:auto;font-size:13px;">
      <div style="background:#26262a;padding:8px 10px;border-radius:8px;margin-bottom:8px;">{guvenli_karsilama}</div>
    </div>
    <div style="display:flex;border-top:1px solid #333;padding:8px;">
      <input id="smile-in" type="text" placeholder="Ask a question..." style="flex:1;background:#222;color:#fff;border:none;padding:8px;border-radius:6px;outline:none;"/>
      <button onclick="sendSmileMsg()" style="margin-left:6px;background:{renk_hex};color:#111;border:none;padding:0 12px;border-radius:6px;font-weight:700;cursor:pointer;">Send</button>
    </div>
  </div>
  <button onclick="var b=document.getElementById('smile-chat-box');b.style.display=(b.style.display==='none'?'block':'none');" style="background:{renk_hex};color:#111;border:none;border-radius:999px;padding:13px 20px;font-weight:700;cursor:pointer;box-shadow:0 6px 18px rgba(0,0,0,0.25);">
    💬 Chat with {guvenli_ad}
  </button>
</div>
<script>
function sendSmileMsg() {{
  var inp = document.getElementById('smile-in');
  if(!inp.value.trim()) return;
  var box = document.getElementById('smile-msgs');
  box.innerHTML += '<div style="text-align:right;margin-bottom:8px;"><span style="background:{renk_hex};color:#111;padding:7px 10px;border-radius:8px;display:inline-block;">'+inp.value+'</span></div>';
  setTimeout(function(){{
    box.innerHTML += '<div style="background:#26262a;padding:8px 10px;border-radius:8px;margin-bottom:8px;">Thanks! Our AI assistant has logged your request per {guvenli_ad} policy.</div>';
    box.scrollTop = box.scrollHeight;
  }}, 400);
  inp.value = '';
}}
</script>"""

def google_maps_linkleri_olustur(sorgu_metni):
    temiz = sorgu_metni.strip()
    enc = quote_plus(temiz)
    return (
        f"https://www.google.com/maps/search/?api=1&query={enc}",
        f"https://www.google.com/maps/dir/?api=1&destination={enc}",
        f"https://maps.google.com/maps?q={enc}&t=&z=13&ie=UTF8&iwloc=&output=embed"
    )

def harita_sorusu_mu(metin):
    if not metin:
        return False
    anahtarlar = [
        "avm", "alışveriş merkezi", "market", "nerede", "yol tarifi", "harita", "google maps", "maps",
        "eczane", "hastane", "restoran", "kafe", "cafe", "banka", "atm", "otopark", "istasyon", "metro",
        "yakınımda", "yakındaki", "mall", "near me", "directions", "restaurant", "pharmacy", "hospital"
    ]
    kucuk = metin.lower()
    return any(k in kucuk for k in anahtarlar)

def web_aramasi_gerekli_mi(metin):
    if not metin:
        return False
    temiz = metin.strip().lower()
    selamlar = {"selam", "merhaba", "slm", "sa", "naber", "nasılsın", "nailsın", "hi", "hello", "hey", "günaydın", "iyi akşamlar"}
    if temiz in selamlar or (len(temiz.split()) <= 2 and any(s in temiz for s in selamlar)):
        return False
    return True

# ==========================================
# 🌍 KÜRESEL CANLI HAVA DURUMU
# ==========================================
WMO_HAVA_DURUMU = {
    0: ("☀️", "Açık", "Clear"),
    1: ("🌤️", "Az Bulutlu", "Mainly Clear"),
    2: ("⛅", "Parçalı Bulutlu", "Partly Cloudy"),
    3: ("☁️", "Kapalı", "Overcast"),
    45: ("🌫️", "Sisli", "Fog"),
    48: ("🌫️", "Kırağılı Sis", "Rime Fog"),
    51: ("🌦️", "Hafif Çisenti", "Light Drizzle"),
    61: ("🌧️", "Hafif Yağmurlu", "Light Rain"),
    63: ("🌧️", "Yağmurlu", "Rain"),
    65: ("⛈️", "Kuvvetli Yağmur", "Heavy Rain"),
    71: ("🌨️", "Hafif Karlı", "Light Snow"),
    73: ("❄️", "Kar Yağışlı", "Snow"),
    80: ("🌦️", "Sağanak Yağışlı", "Rain Showers"),
    95: ("⛈️", "Fırtına", "Thunderstorm"),
}

@st.cache_data(ttl=600)
def global_hava_durumu_cek(sehir_sorgusu="New York"):
    temiz_sorgu = (sehir_sorgusu or "New York").strip()
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={quote_plus(temiz_sorgu)}&count=1&language=en&format=json"
        geo_res = requests.get(geo_url, timeout=5).json()
        sonuclar = geo_res.get("results")
        if not sonuclar:
            return None
        ilk = sonuclar[0]
        lat, lon = ilk["latitude"], ilk["longitude"]
        bulunan_ad = ilk.get("name", temiz_sorgu)
        ulke_kodu = ilk.get("country_code", "")
        w_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&timezone=auto"
        w_res = requests.get(w_url, timeout=5).json()
        cur = w_res.get("current", {})
        sicaklik_c = cur.get("temperature_2m")
        nem = cur.get("relative_humidity_2m")
        kod = cur.get("weather_code", 0)
        ikon, tr_aciklama, en_aciklama = WMO_HAVA_DURUMU.get(kod, ("🌤️", "Parçalı Bulutlu", "Partly Cloudy"))
        if sicaklik_c is not None:
            return {
                "sehir": f"{bulunan_ad}, {ulke_kodu}" if ulke_kodu else bulunan_ad,
                "ikon": ikon,
                "c": round(sicaklik_c, 1),
                "f": round((sicaklik_c * 9 / 5) + 32, 1),
                "nem": nem,
                "tr": tr_aciklama,
                "en": en_aciklama
            }
    except Exception:
        pass
    return None

# ==========================================
# 🛡️ SMILE AI DLP / PII GÜVENLİK MOTORU
# ==========================================
def luhn_kart_gecerli_mi(kart_str):
    temiz = re.sub(r"[\s-]", "", kart_str)
    if not temiz.isdigit() or len(temiz) not in (15, 16):
        return False
    toplam = 0
    ters = temiz[::-1]
    for i, ch in enumerate(ters):
        n = int(ch)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        toplam += n
    return toplam % 10 == 0

def hassas_veri_tara(metin):
    if not metin:
        return False, []
    tespitler = []
    if re.search(r"\b[1-9][0-9]{10}\b", metin) or re.search(r"(tc|t\.c\.|kimlik|tckn)[^\d]{0,15}\d{9,11}", metin, re.IGNORECASE):
        tespitler.append("National ID / TCKN")
    if re.search(r"\b\d{3}-\d{2}-\d{4}\b", metin):
        tespitler.append("US Social Security Number (SSN)")
    if re.search(r"\bTR\s?[0-9]{2}(?:\s?[0-9]{4}){5}\s?[0-9]{2}\b", metin, re.IGNORECASE):
        tespitler.append("Bank IBAN")
    for kart_aday in re.findall(r"\b(?:\d{4}[\s-]?){3}\d{3,4}\b", metin):
        if luhn_kart_gecerli_mi(kart_aday):
            tespitler.append("Credit / Debit Card Number")
            break
    if re.search(r"\b(AIza[0-9A-Za-z\-_]{25,}|AQ\.[0-9A-Za-z\-_]{25,}|sk-[0-9A-Za-z]{20,})\b", metin):
        tespitler.append("Secret API Key / Access Token")
    return (len(tespitler) > 0), tespitler

def metin_hassas_veri_sansurle(metin):
    temiz = re.sub(r"\b[1-9][0-9]{10}\b", "[ID_REDACTED]", metin or "")
    temiz = re.sub(r"\b\d{3}-\d{2}-\d{4}\b", "[SSN_REDACTED]", temiz)
    temiz = re.sub(r"\bTR\s?[0-9]{2}(?:\s?[0-9]{4}){5}\s?[0-9]{2}\b", "[IBAN_REDACTED]", temiz, flags=re.IGNORECASE)
    temiz = re.sub(r"\b(?:\d{4}[\s-]?){3}\d{3,4}\b", "[CARD_REDACTED]", temiz)
    temiz = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", "[EMAIL_REDACTED]", temiz)
    temiz = re.sub(r"\b(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3}\)?[\s-]?)\d{3}[\s-]?\d{4}\b", "[PHONE_REDACTED]", temiz)
    return temiz

def pdf_hassas_veri_maskele(metin):
    temiz = re.sub(r"\b[1-9][0-9]{10}\b", "[ID_REDACTED]", metin)
    temiz = re.sub(r"\b\d{3}-\d{2}-\d{4}\b", "[SSN_REDACTED]", temiz)
    temiz = re.sub(r"\bTR\s?[0-9]{2}(?:\s?[0-9]{4}){5}\s?[0-9]{2}\b", "[IBAN_REDACTED]", temiz, flags=re.IGNORECASE)
    return temiz

def webhook_bildirimi_gonder(webhook_url, mesaj_metni):
    url = (webhook_url or "").strip()
    if not url.startswith(("http://", "https://")):
        return False
    try:
        requests.post(url, json={"text": mesaj_metni, "content": mesaj_metni}, timeout=4)
        return True
    except Exception:
        return False

def smile_guvenlik_ayarlari():
    return [
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HARASSMENT, threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE),
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE),
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE),
        types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE),
    ]

# --- VERİTABANI ALTYAPISI ---
def sifre_hashle(sifre):
    tuz = "SmileAI_Enterprise_2026_Salt"
    return hashlib.sha256((sifre + tuz).encode("utf-8")).hexdigest()

def db_baslat():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS kullanicilar (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici_adi TEXT UNIQUE NOT NULL, email TEXT DEFAULT '', sifre_hash TEXT NOT NULL, olusturma_tarihi TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS sirket_ayarlari (kullanici TEXT PRIMARY KEY, sirket_adi TEXT DEFAULT 'Smile AI Enterprise', rol TEXT DEFAULT 'Admin', lisans_plani TEXT DEFAULT 'Pro Team ($49/mo)', webhook_url TEXT DEFAULT '', custom_api_key TEXT DEFAULT '', footer_text TEXT DEFAULT '', stripe_url TEXT DEFAULT 'https://buy.stripe.com/test_demo')")
    for kolon, varsayilan in [("custom_api_key", "''"), ("footer_text", "''"), ("stripe_url", "'https://buy.stripe.com/test_demo'")]:
        try:
            c.execute(f"ALTER TABLE sirket_ayarlari ADD COLUMN {kolon} TEXT DEFAULT {varsayilan}")
        except Exception:
            pass
    c.execute("CREATE TABLE IF NOT EXISTS dlp_denetim_gunlugu (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, veri_turu TEXT NOT NULL, kaynak TEXT NOT NULL, aksiyon TEXT DEFAULT 'Blocked & Redacted', tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS sirket_bilgi_bankasi (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, baslik TEXT NOT NULL, kategori TEXT DEFAULT 'SOP / Policy', icerik TEXT NOT NULL, tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS rakipler (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, rakip_adi TEXT NOT NULL, web_sitesi TEXT DEFAULT '', notlar TEXT DEFAULT '', tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS crm_musteriler (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, sirket TEXT NOT NULL, yetkili TEXT DEFAULT '', email TEXT DEFAULT '', tutar REAL DEFAULT 0.0, asama TEXT DEFAULT 'Lead', tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS okr_hedefler (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, hedef_adi TEXT NOT NULL, tur TEXT DEFAULT 'Revenue', mevcut_deger REAL DEFAULT 0.0, hedef_deger REAL DEFAULT 100.0, birim TEXT DEFAULT '$', tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS faturalar (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, fatura_no TEXT NOT NULL, musteri TEXT NOT NULL, aciklama TEXT NOT NULL, tutar REAL NOT NULL, vergi_orani REAL DEFAULT 0.0, durum TEXT DEFAULT 'Sent', tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS urunler (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL DEFAULT 'legacy', urun_adi TEXT NOT NULL, fiyat REAL NOT NULL, para_birimi TEXT DEFAULT 'TL', durum TEXT DEFAULT 'Normal', tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS hafiza (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL DEFAULT 'legacy', kategori TEXT DEFAULT 'Genel', bilgi TEXT NOT NULL, tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS sohbet_odalari (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, baslik TEXT NOT NULL, guncelleme_tarihi TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS sohbet_mesajlari (id INTEGER PRIMARY KEY AUTOINCREMENT, oda_id INTEGER NOT NULL, kullanici TEXT NOT NULL, rol TEXT NOT NULL, icerik TEXT NOT NULL, tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS portfoy (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, sembol TEXT NOT NULL, adet REAL NOT NULL, alis_fiyati REAL NOT NULL, hedef_fiyat REAL DEFAULT 0.0, stop_loss REAL DEFAULT 0.0, is_simulasyon INTEGER DEFAULT 1, tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS animsaticilar (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, baslik TEXT NOT NULL, hedef_tarih TEXT NOT NULL, hedef_saat TEXT NOT NULL, oncelik TEXT DEFAULT 'Normal', tamamlandi INTEGER DEFAULT 0, olusturma_tarihi TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS dil_kelimeler (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, hedef_dil TEXT NOT NULL, kelime TEXT NOT NULL, anlami TEXT NOT NULL, xp INTEGER DEFAULT 10, tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS dil_aktivite (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, gun TEXT NOT NULL, UNIQUE(kullanici, gun))")
    c.execute("CREATE TABLE IF NOT EXISTS notlar (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, baslik TEXT NOT NULL, icerik TEXT NOT NULL, etiket TEXT DEFAULT 'Genel', tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS butce_kayitlari (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, tur TEXT NOT NULL, kategori TEXT NOT NULL, aciklama TEXT NOT NULL, tutar REAL NOT NULL, tarih TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS odak_kayitlari (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici TEXT NOT NULL, konu TEXT NOT NULL, dakika INTEGER NOT NULL, tarih TEXT NOT NULL)")
    conn.commit()
    conn.close()

def eski_verileri_devret(kullanici_adi):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE urunler SET kullanici = ? WHERE kullanici = 'legacy'", (kullanici_adi,))
    c.execute("UPDATE hafiza SET kullanici = ? WHERE kullanici = 'legacy'", (kullanici_adi,))
    conn.commit()
    conn.close()

# --- KURUMSAL SQL FONKSİYONLARI ---
def sirket_ayarlari_getir(kullanici):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT sirket_adi, rol, lisans_plani, webhook_url, COALESCE(custom_api_key, ''), COALESCE(footer_text, ''), COALESCE(stripe_url, 'https://buy.stripe.com/test_demo') FROM sirket_ayarlari WHERE kullanici = ?", (kullanici,))
    row = c.fetchone()
    if not row:
        c.execute("INSERT INTO sirket_ayarlari (kullanici, sirket_adi, rol, lisans_plani, webhook_url, custom_api_key, footer_text, stripe_url) VALUES (?, 'Smile AI Enterprise', 'Admin', 'Pro Team ($49/mo)', '', '', '', 'https://buy.stripe.com/test_demo')", (kullanici,))
        conn.commit()
        row = ("Smile AI Enterprise", "Admin", "Pro Team ($49/mo)", "", "", "", "https://buy.stripe.com/test_demo")
    conn.close()
    return {
        "sirket_adi": row[0],
        "rol": row[1],
        "lisans_plani": row[2],
        "webhook_url": row[3],
        "custom_api_key": row[4],
        "footer_text": row[5],
        "stripe_url": row[6]
    }

def sirket_ayarlari_guncelle(kullanici, sirket_adi, rol, lisans_plani, webhook_url, custom_api_key="", footer_text="", stripe_url=""):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        "UPDATE sirket_ayarlari SET sirket_adi = ?, rol = ?, lisans_plani = ?, webhook_url = ?, custom_api_key = ?, footer_text = ?, stripe_url = ? WHERE kullanici = ?",
        (sirket_adi.strip() or "Smile AI Enterprise", rol, lisans_plani, webhook_url.strip(), custom_api_key.strip(), footer_text.strip(), stripe_url.strip() or "https://buy.stripe.com/test_demo", kullanici)
    )
    conn.commit()
    conn.close()

def dlp_log_ekle(kullanici, veri_turleri, kaynak="Chat Input"):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    tur_str = ", ".join(veri_turleri) if isinstance(veri_turleri, list) else str(veri_turleri)
    c.execute("INSERT INTO dlp_denetim_gunlugu (kullanici, veri_turu, kaynak, aksiyon, tarih) VALUES (?, ?, ?, 'Blocked & Redacted', ?)", (kullanici, tur_str, kaynak, simdi))
    conn.commit()
    conn.close()
    ayar = sirket_ayarlari_getir(kullanici)
    if ayar.get("webhook_url"):
        webhook_bildirimi_gonder(ayar["webhook_url"], f"🛡️ [DLP ALERT] '{kullanici}' attempted to send sensitive data ({tur_str}) via {kaynak}. Action: Blocked.")

def dlp_loglari_getir(kullanici, en_ui=True):
    conn = sqlite3.connect(DB_NAME)
    q = (
        "SELECT id AS ID, veri_turu AS Detected_PII, kaynak AS Source, aksiyon AS Action, tarih AS Timestamp FROM dlp_denetim_gunlugu WHERE kullanici = ? ORDER BY id DESC"
        if en_ui else
        "SELECT id AS ID, veri_turu AS Tespit_Edilen_Veri, kaynak AS Kaynak, aksiyon AS Islem, tarih AS Tarih FROM dlp_denetim_gunlugu WHERE kullanici = ? ORDER BY id DESC"
    )
    df = pd.read_sql_query(q, conn, params=(kullanici,))
    conn.close()
    return df

def sop_ekle_sql(kullanici, baslik, kategori, icerik):
    if hassas_veri_tara(baslik + " " + icerik)[0]:
        return False
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("INSERT INTO sirket_bilgi_bankasi (kullanici, baslik, kategori, icerik, tarih) VALUES (?, ?, ?, ?, ?)", (kullanici, baslik.strip(), kategori.strip(), icerik.strip(), simdi))
    conn.commit()
    conn.close()
    return True

def sop_sil_sql(sop_id, kullanici):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM sirket_bilgi_bankasi WHERE id = ? AND kullanici = ?", (int(sop_id), kullanici))
    conn.commit()
    conn.close()

def sop_getir(kullanici, en_ui=True):
    conn = sqlite3.connect(DB_NAME)
    q = (
        "SELECT id AS ID, baslik AS Title, kategori AS Category, icerik AS Policy, tarih AS Date FROM sirket_bilgi_bankasi WHERE kullanici = ? ORDER BY id DESC"
        if en_ui else
        "SELECT id AS ID, baslik AS Baslik, kategori AS Departman, icerik AS Kural_Icerigi, tarih AS Tarih FROM sirket_bilgi_bankasi WHERE kullanici = ? ORDER BY id DESC"
    )
    df = pd.read_sql_query(q, conn, params=(kullanici,))
    conn.close()
    return df

def rakip_ekle_sql(kullanici, rakip_adi, web_sitesi, notlar):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d")
    c.execute("INSERT INTO rakipler (kullanici, rakip_adi, web_sitesi, notlar, tarih) VALUES (?, ?, ?, ?, ?)", (kullanici, rakip_adi.strip(), web_sitesi.strip(), notlar.strip(), simdi))
    conn.commit()
    conn.close()

def rakip_sil_sql(rid, kullanici):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM rakipler WHERE id = ? AND kullanici = ?", (int(rid), kullanici))
    conn.commit()
    conn.close()

def rakipleri_getir(kullanici, en_ui=True):
    conn = sqlite3.connect(DB_NAME)
    q = (
        "SELECT id AS ID, rakip_adi AS Competitor, web_sitesi AS Website, notlar AS Notes, tarih AS Added FROM rakipler WHERE kullanici = ? ORDER BY id DESC"
        if en_ui else
        "SELECT id AS ID, rakip_adi AS Rakip_Firma, web_sitesi AS Web_Sitesi, notlar AS Notlar, tarih AS Tarih FROM rakipler WHERE kullanici = ? ORDER BY id DESC"
    )
    df = pd.read_sql_query(q, conn, params=(kullanici,))
    conn.close()
    return df

def crm_ekle_sql(kullanici, sirket, yetkili, email, tutar, asama="Lead"):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("INSERT INTO crm_musteriler (kullanici, sirket, yetkili, email, tutar, asama, tarih) VALUES (?, ?, ?, ?, ?, ?, ?)",
              (kullanici, sirket.strip(), yetkili.strip(), email.strip(), float(tutar), asama, simdi))
    conn.commit()
    conn.close()
    if asama == "Won":
        okr_gelir_ilerlet(kullanici, float(tutar))

def crm_asama_guncelle_sql(crm_id, kullanici, yeni_asama):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT tutar, asama FROM crm_musteriler WHERE id = ? AND kullanici = ?", (int(crm_id), kullanici))
    row = c.fetchone()
    c.execute("UPDATE crm_musteriler SET asama = ? WHERE id = ? AND kullanici = ?", (yeni_asama, int(crm_id), kullanici))
    conn.commit()
    conn.close()
    if row and row[1] != "Won" and yeni_asama == "Won":
        okr_gelir_ilerlet(kullanici, float(row[0]))

def crm_getir(kullanici):
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT id AS ID, sirket AS Company, yetkili AS Contact, email AS Email, tutar AS Deal_Value, asama AS Stage, tarih AS Date FROM crm_musteriler WHERE kullanici = ? ORDER BY id DESC", conn, params=(kullanici,))
    conn.close()
    return df

def okr_ekle_sql(kullanici, hedef_adi, tur, mevcut_deger, hedef_deger, birim="$"):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d")
    c.execute("INSERT INTO okr_hedefler (kullanici, hedef_adi, tur, mevcut_deger, hedef_deger, birim, tarih) VALUES (?, ?, ?, ?, ?, ?, ?)",
              (kullanici, hedef_adi.strip(), tur, float(mevcut_deger), max(1.0, float(hedef_deger)), birim, simdi))
    conn.commit()
    conn.close()

def okr_gelir_ilerlet(kullanici, ek_tutar):
    if ek_tutar <= 0:
        return
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE okr_hedefler SET mevcut_deger = mevcut_deger + ? WHERE kullanici = ? AND tur = 'Revenue'", (float(ek_tutar), kullanici))
    conn.commit()
    conn.close()

def okr_sil_sql(okr_id, kullanici):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM okr_hedefler WHERE id = ? AND kullanici = ?", (int(okr_id), kullanici))
    conn.commit()
    conn.close()

def okr_getir(kullanici):
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT id AS ID, hedef_adi AS Objective, tur AS Type, mevcut_deger AS Current, hedef_deger AS Target, birim AS Unit FROM okr_hedefler WHERE kullanici = ? ORDER BY id DESC", conn, params=(kullanici,))
    conn.close()
    return df

def fatura_kaydet_sql(kullanici, fatura_no, musteri, aciklama, tutar, vergi_orani=0.0):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d")
    c.execute("INSERT INTO faturalar (kullanici, fatura_no, musteri, aciklama, tutar, vergi_orani, durum, tarih) VALUES (?, ?, ?, ?, ?, ?, 'Issued', ?)",
              (kullanici, fatura_no, musteri.strip(), aciklama.strip(), float(tutar), float(vergi_orani), simdi))
    conn.commit()
    conn.close()

def faturalari_getir(kullanici):
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT id AS ID, fatura_no AS Invoice_No, musteri AS Client, aciklama AS Description, tutar AS Subtotal, vergi_orani AS Tax_Pct, durum AS Status, tarih AS Date FROM faturalar WHERE kullanici = ? ORDER BY id DESC", conn, params=(kullanici,))
    conn.close()
    return df

def butce_ekle_sql(kullanici, tur, kategori, aciklama, tutar):
    if hassas_veri_tara(aciklama)[0]:
        return False
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("INSERT INTO butce_kayitlari (kullanici, tur, kategori, aciklama, tutar, tarih) VALUES (?, ?, ?, ?, ?, ?)",
              (kullanici, tur.strip(), kategori.strip(), aciklama.strip(), float(tutar), simdi))
    conn.commit()
    conn.close()
    if tur.strip() == "Gelir":
        okr_gelir_ilerlet(kullanici, float(tutar))
    return True

def butce_getir(kullanici):
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT id AS ID, tur AS Type, kategori AS Category, aciklama AS Description, tutar AS Amount, tarih AS Date FROM butce_kayitlari WHERE kullanici = ? ORDER BY id DESC", conn, params=(kullanici,))
    conn.close()
    if df.empty:
        return df, 0.0, 0.0, 0.0
    toplam_gelir = float(df[df["Type"] == "Gelir"]["Amount"].sum())
    toplam_gider = float(df[df["Type"] == "Gider"]["Amount"].sum())
    return df, toplam_gelir, toplam_gider, toplam_gelir - toplam_gider

def odak_kaydet_sql(kullanici, konu, dakika):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("INSERT INTO odak_kayitlari (kullanici, konu, dakika, tarih) VALUES (?, ?, ?, ?)", (kullanici, konu.strip() or "Deep Work", int(dakika), simdi))
    conn.commit()
    conn.close()

def odak_getir(kullanici):
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT id AS ID, konu AS Topic, dakika AS Minutes, tarih AS Date FROM odak_kayitlari WHERE kullanici = ? ORDER BY id DESC", conn, params=(kullanici,))
    conn.close()
    return df, (int(df["Minutes"].sum()) if not df.empty else 0)

def dil_aktivite_kaydet(kullanici):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO dil_aktivite (kullanici, gun) VALUES (?, ?)", (kullanici, date.today().strftime("%Y-%m-%d")))
    conn.commit()
    conn.close()

def animsatici_ekle_sql(kullanici, baslik, hedef_tarih_str, hedef_saat_str="09:00", oncelik="Normal"):
    if hassas_veri_tara(baslik)[0]:
        return False
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("INSERT INTO animsaticilar (kullanici, baslik, hedef_tarih, hedef_saat, oncelik, tamamlandi, olusturma_tarihi) VALUES (?, ?, ?, ?, ?, 0, ?)",
              (kullanici, baslik.strip(), hedef_tarih_str.strip(), hedef_saat_str.strip(), oncelik.strip(), simdi))
    conn.commit()
    conn.close()
    return True

def animsatici_durum_guncelle_sql(kayit_id, kullanici, tamamlandi_deger):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE animsaticilar SET tamamlandi = ? WHERE id = ? AND kullanici = ?", (int(tamamlandi_deger), int(kayit_id), kullanici))
    conn.commit()
    conn.close()

def animsatici_sil_sql(kayit_id, kullanici):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM animsaticilar WHERE id = ? AND kullanici = ?", (int(kayit_id), kullanici))
    conn.commit()
    conn.close()

def animsaticilari_analiz_et(kullanici, en_ui=False):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, baslik, hedef_tarih, hedef_saat, oncelik, tamamlandi FROM animsaticilar WHERE kullanici = ? ORDER BY tamamlandi ASC, hedef_tarih ASC, hedef_saat ASC", (kullanici,))
    kayitlar = c.fetchall()
    conn.close()
    if not kayitlar:
        return pd.DataFrame(), []
    simdi = datetime.now()
    bugun_str = simdi.strftime("%Y-%m-%d")
    satirlar, aktif_uyarilar = [], []
    for aid, baslik, h_tarih, h_saat, _, tamamlandi in kayitlar:
        try:
            hedef_dt = datetime.strptime(f"{h_tarih} {h_saat}", "%Y-%m-%d %H:%M")
            fark = hedef_dt - simdi
            kalan_saniye = fark.total_seconds()
        except Exception:
            kalan_saniye = 999999
        if tamamlandi == 1:
            durum_str = "✅ Done" if en_ui else "✅ Tamamlandı"
            kalan_str = "Completed" if en_ui else "Tamamlandı"
        elif kalan_saniye <= 0:
            durum_str = "🔔 DUE NOW!" if en_ui else "🔔 ZAMANI GELDİ!"
            kalan_str = "Now" if en_ui else "Süresi Geldi"
            aktif_uyarilar.append(f"🔔 **{baslik}** *({h_tarih} — {h_saat})*")
        elif h_tarih == bugun_str:
            durum_str = "🟠 Today" if en_ui else "🟠 Bugün"
            kalan_str = f"Today ({h_saat})" if en_ui else f"Bugün ({h_saat})"
            aktif_uyarilar.append(f"⏰ **{baslik}** *({h_saat})*")
        else:
            gun_kaldi = max(1, fark.days + (1 if fark.seconds > 0 else 0))
            durum_str = "🟢 Scheduled" if en_ui else "🟢 Planlandı"
            kalan_str = f"{gun_kaldi}d" if en_ui else f"{gun_kaldi} gün"
        if en_ui:
            satirlar.append({"ID": aid, "Status": durum_str, "Date": h_tarih, "Time": h_saat, "Task": baslik, "Remaining": kalan_str})
        else:
            satirlar.append({"ID": aid, "Durum": durum_str, "Tarih": h_tarih, "Saat": h_saat, "Görev": baslik, "Kalan": kalan_str})
    return pd.DataFrame(satirlar), aktif_uyarilar

# --- HESAP & SOHBET ---
def kullanici_kaydet(kullanici_adi, email, sifre):
    k_adi, mail = kullanici_adi.strip().lower(), email.strip().lower()
    if len(k_adi) < 3 or "@" not in mail or len(sifre) < 4:
        return False, "Invalid username, email, or password."
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id FROM kullanicilar WHERE kullanici_adi = ? OR (email != '' AND LOWER(email) = ?)", (k_adi, mail))
    if c.fetchone():
        conn.close()
        return False, "Username or email already exists."
    c.execute("INSERT INTO kullanicilar (kullanici_adi, email, sifre_hash, olusturma_tarihi) VALUES (?, ?, ?, ?)", (k_adi, mail, sifre_hashle(sifre), datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()
    eski_verileri_devret(k_adi)
    return True, "Account created."

def kullanici_dogrula(giris_kimligi, sifre):
    kimlik = giris_kimligi.strip().lower()
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT kullanici_adi, sifre_hash FROM kullanicilar WHERE kullanici_adi = ? OR LOWER(email) = ?", (kimlik, kimlik))
    kayit = c.fetchone()
    conn.close()
    if kayit and kayit[1] == sifre_hashle(sifre):
        eski_verileri_devret(kayit[0])
        return True, kayit[0]
    return False, None

def metni_sese_cevir(metin, dil="en"):
    try:
        temiz = re.sub(r"<[^>]+>|https?://\S+|[#*`_>\[\]\|]", " ", metin)
        temiz = re.sub(r"\s+", " ", temiz).strip()
        if not temiz:
            return None
        tts = gTTS(text=temiz[:900], lang=dil, slow=False)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        return buf.read()
    except Exception:
        return None

def yeni_oda_olustur(kullanici, baslik="New Chat"):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO sohbet_odalari (kullanici, baslik, guncelleme_tarihi) VALUES (?, ?, ?)", (kullanici, baslik, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    yid = c.lastrowid
    conn.commit()
    conn.close()
    return yid

def kullanici_odalarini_getir(kullanici):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, baslik, guncelleme_tarihi FROM sohbet_odalari WHERE kullanici = ? ORDER BY id DESC", (kullanici,))
    odalar = c.fetchall()
    conn.close()
    return odalar

def oda_mesajlarini_getir(oda_id, kullanici):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT rol, icerik FROM sohbet_mesajlari WHERE oda_id = ? AND kullanici = ? ORDER BY id ASC", (oda_id, kullanici))
    satirlar = c.fetchall()
    conn.close()
    return [{"rol": r[0], "icerik": r[1]} for r in satirlar]

def mesaj_kaydet_sql(oda_id, kullanici, rol, icerik):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO sohbet_mesajlari (oda_id, kullanici, rol, icerik, tarih) VALUES (?, ?, ?, ?, ?)", (oda_id, kullanici, rol, icerik, simdi))
    if rol == "user":
        c.execute("SELECT baslik FROM sohbet_odalari WHERE id = ? AND kullanici = ?", (oda_id, kullanici))
        mevcut = c.fetchone()
        if mevcut and mevcut[0] in ("Yeni Sohbet", "New Chat"):
            temiz_baslik = icerik.replace("🎙️", "").strip().replace("\n", " ")
            kisa_baslik = (temiz_baslik[:32] + "...") if len(temiz_baslik) > 32 else temiz_baslik
            c.execute("UPDATE sohbet_odalari SET baslik = ?, guncelleme_tarihi = ? WHERE id = ?", (kisa_baslik, simdi, oda_id))
    conn.commit()
    conn.close()

def oda_sil_sql(oda_id, kullanici):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM sohbet_mesajlari WHERE oda_id = ? AND kullanici = ?", (oda_id, kullanici))
    c.execute("DELETE FROM sohbet_odalari WHERE id = ? AND kullanici = ?", (oda_id, kullanici))
    conn.commit()
    conn.close()

def portfoy_ekle_sql(kullanici, sembol, adet, alis_fiyati):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO portfoy (kullanici, sembol, adet, alis_fiyati, tarih) VALUES (?, ?, ?, ?, ?)",
              (kullanici, sembol_normalize_et(sembol), float(adet), float(alis_fiyati), datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()

def portfoy_getir_sql(kullanici):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, sembol, adet, alis_fiyati FROM portfoy WHERE kullanici = ? ORDER BY id DESC", (kullanici,))
    kayitlar = c.fetchall()
    conn.close()
    return kayitlar

@st.cache_data(ttl=120)
def canli_fiyat_tekil(sembol):
    try:
        gecmis = yf.Ticker(sembol).history(period="5d")
        ser = gecmis["Close"].dropna()
        return round(float(ser.iloc[-1]), 2) if not ser.empty else None
    except Exception:
        return None

def portfoy_analiz_tablosu_olustur(kullanici, usd_kuru):
    kayitlar = portfoy_getir_sql(kullanici)
    if not kayitlar:
        return pd.DataFrame(), 0.0, 0.0
    satirlar, top_maliyet, top_guncel = [], 0.0, 0.0
    kur = usd_kuru or 38.5
    for pid, sembol, adet, alis in kayitlar:
        is_try = sembol.endswith(".IS")
        carpan = 1.0 if is_try else kur
        guncel = canli_fiyat_tekil(sembol)
        birim = "₺" if is_try else "$"
        top_maliyet += (adet * alis) * carpan
        if guncel is not None:
            top_guncel += (adet * guncel) * carpan
            kz = (adet * guncel) - (adet * alis)
            satirlar.append({"ID": pid, "Asset": sembol, "Shares": adet, "Entry": f"{alis:,.2f} {birim}", "Current": f"{guncel:,.2f} {birim}", "P&L": f"{kz:+,.2f} {birim}"})
    return pd.DataFrame(satirlar), round(top_maliyet, 2), round(top_guncel, 2)

def hafiza_ekle_sql(kullanici, kategori, bilgi):
    if hassas_veri_tara(bilgi)[0]:
        return False
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id FROM hafiza WHERE kullanici = ? AND LOWER(bilgi) = LOWER(?)", (kullanici, bilgi.strip()))
    if c.fetchone() is None:
        c.execute("INSERT INTO hafiza (kullanici, kategori, bilgi, tarih) VALUES (?, ?, ?, ?)", (kullanici, kategori.strip(), bilgi.strip(), datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit()
    conn.close()
    return True

def tum_hafizayi_getir(kullanici, en_ui=True):
    conn = sqlite3.connect(DB_NAME)
    q = (
        "SELECT id AS ID, kategori AS Category, bilgi AS Fact, tarih AS Date FROM hafiza WHERE kullanici = ? ORDER BY id DESC"
        if en_ui else
        "SELECT id AS ID, kategori AS Kategori, bilgi AS Bilgi, tarih AS Tarih FROM hafiza WHERE kullanici = ? ORDER BY id DESC"
    )
    df = pd.read_sql_query(q, conn, params=(kullanici,))
    conn.close()
    return df

@st.cache_data(ttl=30)
def canli_doviz_kuru():
    try:
        r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5).json().get("rates", {})
        u = guvenli_sayi(r.get("TRY"))
        eur_r = guvenli_sayi(r.get("EUR"))
        if u and eur_r:
            return round(u, 2), round(u / eur_r, 2)
    except Exception:
        pass
    return 38.50, 41.80

@st.cache_data(ttl=120)
def borsa_verisi_cek(sembol, periyot="1mo"):
    try:
        gecmis = yf.Ticker(sembol).history(period=periyot)
        temiz_df = gecmis.dropna(subset=["Close"])
        son = guvenli_sayi(temiz_df["Close"].iloc[-1])
        onc = guvenli_sayi(temiz_df["Close"].iloc[-2]) if len(temiz_df) > 1 else son
        deg = round(((son - onc) / onc) * 100, 2) if (onc and onc > 0) else 0.0
        return {"sembol": sembol.upper(), "son_fiyat": round(son, 2), "gunluk_degisim": deg, "grafik_df": temiz_df[["Close"]]}
    except Exception:
        return None

def pdf_metin_cikar(pdf_dosyasi):
    reader = PdfReader(pdf_dosyasi)
    metin = ""
    for sayfa in reader.pages[:15]:
        metin += (sayfa.extract_text() or "") + "\n"
    return pdf_hassas_veri_maskele(metin[:14000])

def tablo_dosyasi_oku(yuklenen_tablo):
    ad = yuklenen_tablo.name.lower()
    if ad.endswith(".csv"):
        try:
            return pd.read_csv(yuklenen_tablo)
        except Exception:
            yuklenen_tablo.seek(0)
            return pd.read_csv(yuklenen_tablo, sep=";")
    return pd.read_excel(yuklenen_tablo)

def internette_ara(sorgu, dil_ek="", max_sonuc=5):
    try:
        sonuclar = DDGS().text(f"{sorgu} {dil_ek}".strip(), max_results=max_sonuc)
        if not sonuclar:
            return "No direct results.", []
        metin_listesi, kaynaklar = [], []
        for s in sonuclar:
            baslik, ozet, link = s.get("title", "").strip(), s.get("body", "").strip(), s.get("href", "").strip()
            metin_listesi.append(f"- {baslik}: {ozet}")
            if baslik and link.startswith(("http://", "https://")):
                kaynaklar.append(f'<li><a href="{html.escape(link, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(baslik)}</a></li>')
        return "\n".join(metin_listesi), kaynaklar[:4]
    except Exception as e:
        return f"Search unavailable ({e}).", []

db_baslat()

if "son_harita_sorgusu" not in st.session_state:
    st.session_state.son_harita_sorgusu = "Austin Texas Tech Hub"
if "studyo_icerik" not in st.session_state:
    st.session_state.studyo_icerik = "# Enterprise AI Studio\n# Generated Python scripts, HTML pages, and executive reports appear here automatically.\n\ndef hello_enterprise():\n    return 'Workspace Ready!'\n\nprint(hello_enterprise())"
if "uretilen_gorsel_bytes" not in st.session_state:
    st.session_state.uretilen_gorsel_bytes = None
if "pomodoro_bitis" not in st.session_state:
    st.session_state.pomodoro_bitis = None
if "pomodoro_sure_dk" not in st.session_state:
    st.session_state.pomodoro_sure_dk = 25
if "pomodoro_konu" not in st.session_state:
    st.session_state.pomodoro_konu = "Client Strategy & Coding"
if "hava_sehir_girdi" not in st.session_state:
    st.session_state.hava_sehir_girdi = "New York"

# ==========================================
# 🔐 KİMLİK DOĞRULAMA
# ==========================================
if "aktif_kullanici" not in st.session_state:
    st.session_state.aktif_kullanici = None

if st.session_state.aktif_kullanici is None:
    st.markdown("<br>", unsafe_allow_html=True)
    _, orta_kolon, _ = st.columns([1, 1.4, 1])
    with orta_kolon:
        smile_baslik_goster("Smile AI Enterprise")
        st.caption("DLP & PII Protected B2B AI Operating System — CRM, OKR, Invoicing, Legal & Studio")
        tab_giris, tab_kayit = st.tabs(["🔑 Sign In / Giriş", "📝 Sign Up / Kayıt"])
        with tab_giris:
            with st.form("giris_formu"):
                g_kimlik = st.text_input("Username or Email", placeholder="ayaz")
                g_sifre = st.text_input("Password", type="password")
                if st.form_submit_button("Sign In / Giriş Yap", width="stretch"):
                    ok, bulunan_user = kullanici_dogrula(g_kimlik, g_sifre)
                    if ok:
                        st.session_state.aktif_kullanici = bulunan_user
                        st.session_state.aktif_oda_id = None
                        st.rerun()
                    else:
                        st.error("Invalid credentials / Hatalı giriş.")
        with tab_kayit:
            with st.form("kayit_formu"):
                k_kullanici = st.text_input("Username")
                k_email = st.text_input("Work Email", placeholder="founder@company.com")
                k_sifre = st.text_input("Password", type="password")
                k_sifre_tekrar = st.text_input("Confirm Password", type="password")
                if st.form_submit_button("Create Account", width="stretch"):
                    if k_sifre != k_sifre_tekrar:
                        st.warning("Passwords do not match.")
                    else:
                        basarili_mi, mesaj = kullanici_kaydet(k_kullanici, k_email, k_sifre)
                        if basarili_mi:
                            st.session_state.aktif_kullanici = k_kullanici.strip().lower()
                            st.session_state.aktif_oda_id = None
                            st.rerun()
                        else:
                            st.error(mesaj)
    st.stop()

# ==========================================
# 🚀 OTURUM AÇMIŞ KURUMSAL PLATFORM
# ==========================================
aktif_user = st.session_state.aktif_kullanici
sirket_ayar = sirket_ayarlari_getir(aktif_user)
sirket_adi = sirket_ayar["sirket_adi"]
kullanici_rol = sirket_ayar["rol"]
lisans_plani = sirket_ayar["lisans_plani"]
webhook_url = sirket_ayar["webhook_url"]
custom_api_key = sirket_ayar["custom_api_key"]
footer_text = sirket_ayar["footer_text"]
stripe_url = sirket_ayar["stripe_url"]
ETKIN_API_KEY = custom_api_key if custom_api_key.strip() else DEFAULT_API_KEY

kullanici_odalari = kullanici_odalarini_getir(aktif_user)
if not kullanici_odalari:
    yeni_oda_olustur(aktif_user, "Executive Workspace")
    kullanici_odalari = kullanici_odalarini_getir(aktif_user)

oda_id_listesi = [o[0] for o in kullanici_odalari]
if "aktif_oda_id" not in st.session_state or st.session_state.aktif_oda_id not in oda_id_listesi:
    st.session_state.aktif_oda_id = oda_id_listesi[0]

aktif_oda_id = st.session_state.aktif_oda_id
aktif_oda_baslik = next((o[1] for o in kullanici_odalari if o[0] == aktif_oda_id), "Executive Workspace")

if "bekleyen_alan_idx" in st.session_state and st.session_state.bekleyen_alan_idx is not None:
    st.session_state.alan_idx = st.session_state.pop("bekleyen_alan_idx")
if "alan_idx" not in st.session_state:
    st.session_state.alan_idx = 0

en_ui = st.session_state.ui_lang == "🇺🇸 EN"

ALAN_SECENEKLERI = {
    0: ("🏠 Home & Operations", "🏠 Ana Merkez & Operasyon"),
    1: ("🤝 Sales, CRM & OKRs", "🤝 Satış, CRM & OKR Hedefler"),
    2: ("⚖️ Legal, Invoicing & Finance", "⚖️ Hukuk, Fatura & Finans"),
    3: ("🎓 Studio, Widget & Content", "🎓 Stüdyo, Widget & İçerik"),
    4: ("🛡️ Security, SOP & Intel", "🛡️ Güvenlik, Bilgi Bankası & İstihbarat")
}

# --- SOL MENÜ ---
with st.sidebar:
    c_u1, c_u2, c_u3 = st.columns([1.3, 1, 0.7])
    with c_u1:
        st.success(f"👤 **{aktif_user.upper()}**")
    with c_u2:
        st.selectbox("Lang", ["🇺🇸 EN", "🇹🇷 TR"], key="ui_lang", label_visibility="collapsed")
    with c_u3:
        tema_ikon = "☀️" if st.session_state.dark_mode else "🌙"
        if st.button(tema_ikon, help="Toggle Dark / Light Theme", width="stretch"):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

    en_ui = st.session_state.ui_lang == "🇺🇸 EN"
    st.caption(f"🏢 **{sirket_adi}** ({kullanici_rol}) • `{lisans_plani}`")

    st.markdown("### 🌤️ Global Weather" if en_ui else "### 🌤️ Küresel Hava Durumu")
    w_c1, w_c2 = st.columns([2.2, 1])
    with w_c1:
        girilen_sehir = st.text_input("City", value=st.session_state.hava_sehir_girdi, placeholder="New York, Austin, London, Ankara...", label_visibility="collapsed")
    with w_c2:
        if st.button("Go" if en_ui else "Bul", width="stretch"):
            if girilen_sehir.strip():
                st.session_state.hava_sehir_girdi = girilen_sehir.strip()
                st.rerun()
    if girilen_sehir.strip() and girilen_sehir.strip() != st.session_state.hava_sehir_girdi:
        st.session_state.hava_sehir_girdi = girilen_sehir.strip()

    st.divider()
    st.markdown("### 🧭 Workspace Modules" if en_ui else "### 🧭 Çalışma Alanları")
    secilen_alan_idx = st.radio(
        "Workspace",
        options=[0, 1, 2, 3, 4],
        format_func=lambda idx: ALAN_SECENEKLERI[idx][0] if en_ui else ALAN_SECENEKLERI[idx][1],
        key="alan_idx",
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("### 💬 Chat Threads" if en_ui else "### 💬 Sohbet Odaları")
    c_soh1, c_soh2 = st.columns([3, 1])
    with c_soh1:
        if st.button("➕ New Thread" if en_ui else "➕ Yeni Sohbet", width="stretch", type="primary"):
            st.session_state.aktif_oda_id = yeni_oda_olustur(aktif_user, "New Chat" if en_ui else "Yeni Sohbet")
            st.rerun()
    with c_soh2:
        if st.button("🗑️", help="Delete Thread" if en_ui else "Sohbeti Sil", width="stretch"):
            oda_sil_sql(aktif_oda_id, aktif_user)
            st.session_state.aktif_oda_id = None
            st.rerun()

    for oda_id, oda_baslik, _ in kullanici_odalari[:6]:
        isaret = "🟢" if oda_id == aktif_oda_id else "🗨️"
        if st.button(f"{isaret} {oda_baslik}", key=f"oda_btn_{oda_id}", width="stretch"):
            st.session_state.aktif_oda_id = oda_id
            st.rerun()

    st.divider()
    with st.expander("🏢 White-Label, BYOK & Billing" if en_ui else "🏢 Marka, BYOK & Ödeme Ayarları", expanded=False):
        if kullanici_rol == "Admin":
            wl_sirket = st.text_input("Company Name" if en_ui else "Şirket Adı (White-Label)", value=sirket_adi)
            wl_rol = st.selectbox("Active Role" if en_ui else "Aktif Rol", ["Admin", "Member", "Auditor"], index=["Admin", "Member", "Auditor"].index(kullanici_rol))
            wl_plan = st.selectbox("License Tier" if en_ui else "Lisans Paketi", ["Starter Trial (14 Days)", "Pro Team ($49/mo)", "Enterprise Custom ($199/mo)"], index=1)
            wl_api = st.text_input("Own Gemini API Key (BYOK)" if en_ui else "Kendi Gemini API Anahtarınız (BYOK)", value=custom_api_key, type="password", placeholder="Optional — AIza...")
            wl_footer = st.text_input("PDF Letterhead / Footer" if en_ui else "PDF Antet / Alt Bilgi", value=footer_text, placeholder="Acme Corp • 500 Congress Ave, Austin TX")
            wl_stripe = st.text_input("Stripe Checkout Link" if en_ui else "Stripe Ödeme Linki", value=stripe_url)
            wl_webhook = st.text_input("Slack / Teams Webhook URL", value=webhook_url, placeholder="https://hooks.slack.com/services/...")
            if st.button("💾 Save Settings" if en_ui else "💾 Ayarları Kaydet", width="stretch", type="primary"):
                sirket_ayarlari_guncelle(aktif_user, wl_sirket, wl_rol, wl_plan, wl_webhook, wl_api, wl_footer, wl_stripe)
                st.success("Saved / Kaydedildi.")
                time.sleep(0.3)
                st.rerun()
        else:
            st.info(f"Role / Rol: **{kullanici_rol}**")
            if st.button("Switch to Admin" if en_ui else "Admin Moduna Dön", width="stretch"):
                sirket_ayarlari_guncelle(aktif_user, sirket_adi, "Admin", lisans_plani, webhook_url, custom_api_key, footer_text, stripe_url)
                st.rerun()

        sesli_yanit_aktif = st.toggle("🔊 Voice Output" if en_ui else "🔊 Sesli Yanıt", value=False)
        canli_arama_aktif = st.toggle("🌐 Live Web Search" if en_ui else "🌐 Canlı Web Arama", value=True)
        kvkk_kalkan_aktif = st.toggle("🔒 DLP & PII Shield" if en_ui else "🔒 DLP Veri Kalkanı", value=True)
        if st.button("🚪 Sign Out" if en_ui else "🚪 Çıkış Yap", width="stretch"):
            st.session_state.aktif_kullanici = None
            st.session_state.aktif_oda_id = None
            st.rerun()

# --- VERİLERİ YÜKLE ---
usd_try, eur_try = canli_doviz_kuru()
hava_veri = global_hava_durumu_cek(st.session_state.hava_sehir_girdi)
df_animsaticilar, aktif_takvim_uyarilari = animsaticilari_analiz_et(aktif_user, en_ui=en_ui)
df_butce, toplam_gelir, toplam_gider, butce_bakiye = butce_getir(aktif_user)
df_odak, toplam_odak_dk = odak_getir(aktif_user)
df_crm = crm_getir(aktif_user)
df_okr = okr_getir(aktif_user)
df_faturalar = faturalari_getir(aktif_user)
df_sop = sop_getir(aktif_user, en_ui=en_ui)
df_rakipler = rakipleri_getir(aktif_user, en_ui=en_ui)
df_dlp = dlp_loglari_getir(aktif_user, en_ui=en_ui)
df_hafiza = tum_hafizayi_getir(aktif_user, en_ui=en_ui)

takip_sembolu = st.session_state.get("secili_grafik_sembol", "NVDA" if en_ui else "THYAO.IS")
bist_data = borsa_verisi_cek("^GSPC" if en_ui else "XU100.IS", "5d")
df_portfoy, p_maliyet_tl, p_guncel_tl = portfoy_analiz_tablosu_olustur(aktif_user, usd_try)

# --- BAŞLIK & ÜST METRİK KARTLARI ---
h_sol, h_sag1, h_sag2 = st.columns([4.4, 1.1, 0.9])
with h_sol:
    aktif_alan_baslik = ALAN_SECENEKLERI[secilen_alan_idx][0 if en_ui else 1].split(" ", 1)[1]
    smile_baslik_goster(f"{sirket_adi} — {aktif_alan_baslik}")
    byok_durum = "BYOK Active" if custom_api_key.strip() else "Managed Cloud Key"
    st.caption(
        f"User: **{aktif_user.upper()}** ({kullanici_rol}) | Plan: **{lisans_plani}** | {byok_durum} | DLP: **{len(df_dlp)} Blocked**"
        if en_ui else
        f"Kullanıcı: **{aktif_user.upper()}** ({kullanici_rol}) | Paket: **{lisans_plani}** | {byok_durum} | DLP: **{len(df_dlp)} Engellendi**"
    )
with h_sag1:
    st.write("")
    st.link_button("💳 Upgrade Plan" if en_ui else "💳 Planı Yükselt", stripe_url, width="stretch")
with h_sag2:
    st.write("")
    if st.button("🔄 Refresh" if en_ui else "🔄 Yenile", width="stretch"):
        canli_doviz_kuru.clear()
        borsa_verisi_cek.clear()
        canli_fiyat_tekil.clear()
        global_hava_durumu_cek.clear()
        st.rerun()

m1, m2, m3, m4, m5 = st.columns([1.3, 1, 1, 1, 1.1])
with m1:
    if hava_veri:
        m1.metric(
            label=f"{hava_veri['ikon']} {hava_veri['sehir']}",
            value=f"{hava_veri['f']}°F" if en_ui else f"{hava_veri['c']}°C",
            delta=f"{hava_veri['c']}°C • {hava_veri['en']}" if en_ui else f"{hava_veri['tr']} • Nem %{hava_veri['nem']}"
        )
    else:
        m1.metric("🌤️ Weather" if en_ui else "🌤️ Hava Durumu", "N/A")

crm_pipeline_toplam = float(df_crm[df_crm["Stage"] != "Lost"]["Deal_Value"].sum()) if not df_crm.empty else 0.0
crm_won_toplam = float(df_crm[df_crm["Stage"] == "Won"]["Deal_Value"].sum()) if not df_crm.empty else 0.0

with m2:
    m2.metric("🤝 CRM Pipeline" if en_ui else "🤝 CRM Hattı", f"${crm_pipeline_toplam:,.0f}", f"Won: ${crm_won_toplam:,.0f}")
with m3:
    m3.metric("💵 USD / TRY", f"{usd_try:,.2f} ₺")
with m4:
    m4.metric("🇺🇸 S&P 500" if en_ui else "🏛️ BIST 100", f"{bist_data['son_fiyat']:,.0f}" if bist_data else "N/A", f"{bist_data['gunluk_degisim']}%" if bist_data else None)
with m5:
    if p_guncel_tl > 0 and p_maliyet_tl > 0:
        kar_yuzde = round(((p_guncel_tl - p_maliyet_tl) / p_maliyet_tl) * 100, 2)
        gosterim_deger = f"${(p_guncel_tl / usd_try):,.0f}" if en_ui else f"{p_guncel_tl:,.0f} ₺"
        m5.metric("💼 Portfolio" if en_ui else "💼 Portföy", gosterim_deger, f"%{kar_yuzde:+.2f}")
    else:
        para_simge = "$" if en_ui else "₺"
        m5.metric("💰 Budget" if en_ui else "💰 Bütçe", f"{para_simge}{butce_bakiye:,.0f}", f"-{para_simge}{toplam_gider:,.0f}")

for takvim_uyari in aktif_takvim_uyarilari:
    st.info(takvim_uyari)

st.divider()

# ==========================================
# 🖥️ ANA ÇALIŞMA ALANI (SOL: SOHBET | SAĞ: 5 KURUMSAL MODÜL)
# ==========================================
col1, col2 = st.columns([1.15, 1.25])

with col2:
    # ------------------------------------------
    # MODÜL 0: HOME & OPERATIONS
    # ------------------------------------------
    if secilen_alan_idx == 0:
        t_score, t_takvim, t_butce, t_pomodoro = st.tabs([
            "📊 Executive Scorecard" if en_ui else "📊 Yönetim Karnesi",
            "📅 Calendar" if en_ui else "📅 Takvim",
            "💰 Budget & Audit" if en_ui else "💰 Bütçe & Denetim",
            "⏱️ Pomodoro"
        ])

        with t_score:
            adim1_ok = sirket_adi != "Smile AI Enterprise"
            adim2_ok = not df_sop.empty
            adim3_ok = not df_dlp.empty
            with st.expander("🚀 3-Step Quick Setup Guide" if en_ui else "🚀 3 Adımlı Hızlı Kurulum Rehberi", expanded=not (adim1_ok and adim2_ok)):
                st.markdown(
                    (
                        f"- {'✅' if adim1_ok else '⬜'} **Step 1:** Set your Company Name & Letterhead in *White-Label Settings*.\n"
                        f"- {'✅' if adim2_ok else '⬜'} **Step 2:** Publish your first policy in *Security, SOP & Intel*.\n"
                        f"- {'✅' if adim3_ok else '⬜'} **Step 3:** Test the DLP Shield by typing `123-45-6789` in chat."
                    )
                    if en_ui else
                    (
                        f"- {'✅' if adim1_ok else '⬜'} **Adım 1:** Sol menüden *Marka & BYOK Ayarları* kısmına şirket adınızı girin.\n"
                        f"- {'✅' if adim2_ok else '⬜'} **Adım 2:** *Güvenlik, Bilgi Bankası* sekmesinden ilk şirket kuralınızı ekleyin.\n"
                        f"- {'✅' if adim3_ok else '⬜'} **Adım 3:** Sohbete `123-45-6789` yazarak DLP Veri Kalkanını test edin."
                    )
                )

            okr_ort = 0.0
            if not df_okr.empty:
                oranlar = [min(100.0, (r["Current"] / r["Target"]) * 100.0) for _, r in df_okr.iterrows() if r["Target"] > 0]
                okr_ort = round(sum(oranlar) / len(oranlar), 1) if oranlar else 0.0
            verimlilik_skoru = min(100, int(40 + (okr_ort * 0.3) + min(20, len(df_dlp) * 4) + min(10, toplam_odak_dk // 25)))

            kart_ust = "WEEKLY EXECUTIVE PERFORMANCE SCORECARD" if en_ui else "HAFTALIK YÖNETİCİ PERFORMANS KARNESİ"
            kart_alt = "Operational Health" if en_ui else "Operasyonel Verimlilik"
            kart_detay = (
                f"OKR Avg: <b>%{okr_ort}</b> • CRM Won: <b>${crm_won_toplam:,.0f}</b> • DLP Blocked: <b>{len(df_dlp)}</b> • Focus: <b>{toplam_odak_dk} min</b>"
                if en_ui else
                f"OKR Ort: <b>%{okr_ort}</b> • Kapanan CRM: <b>${crm_won_toplam:,.0f}</b> • Engellenen Sızıntı: <b>{len(df_dlp)}</b> • Odak: <b>{toplam_odak_dk} dk</b>"
            )
            st.markdown(
                f"<div class='scorecard-box'>"
                f"<div style='color:#d4af37;font-size:0.8rem;letter-spacing:0.06em;'>{kart_ust}</div>"
                f"<div style='font-size:2.1rem;font-weight:700;margin:4px 0;'>{verimlilik_skoru} / 100 <span style='font-size:1rem;color:#90ee90;'>{kart_alt}</span></div>"
                f"<div style='font-size:0.88rem;color:#ddd;'>{kart_detay}</div>"
                f"</div>",
                unsafe_allow_html=True
            )

            sc_c1, sc_c2, sc_c3 = st.columns(3)
            with sc_c1:
                ozet_maddeler = [
                    f"Company: {sirket_adi} | Plan: {lisans_plani}",
                    f"Closed CRM Revenue (Won): ${crm_won_toplam:,.2f} (Pipeline: ${crm_pipeline_toplam:,.2f})",
                    f"Average Quarterly OKR Completion: %{okr_ort}",
                    f"DLP / PII Security Shield Prevented Leaks: {len(df_dlp)} incidents",
                    f"Net Budget Balance: {butce_bakiye:+,.2f} | Focus Logged: {toplam_odak_dk} minutes"
                ]
                sc_bytes, sc_name, sc_mime = yonetim_karnesi_pdf_uret(sirket_adi, aktif_user, verimlilik_skoru, ozet_maddeler, footer_text)
                st.download_button(
                    "📥 Scorecard PDF" if en_ui else "📥 Karne (PDF)",
                    data=sc_bytes, file_name=sc_name, mime=sc_mime, width="stretch", type="primary"
                )
            with sc_c2:
                if st.button("☀️ Morning Brief" if en_ui else "☀️ Sabah Brifingi", width="stretch"):
                    st.session_state.bekleyen_ders_komutu = (
                        "Give me a 4-bullet Morning Executive Brief summarizing today's calendar tasks, open CRM pipeline, active OKRs, and budget balance."
                        if en_ui else
                        "Bugünkü takvim görevlerimi, açık CRM anlaşmalarımı, aktif OKR hedeflerimi ve bütçe durumumu 4 maddelik kısa bir Sabah Yönetici Brifingi olarak özetle."
                    )
                    st.rerun()
            with sc_c3:
                if st.button("🔄 Shift Handover" if en_ui else "🔄 Devir Teslim", width="stretch"):
                    st.session_state.bekleyen_ders_komutu = (
                        "Generate a crisp End-of-Day Shift Handover Note summarizing completed tasks, open CRM deals, and next-day priorities."
                        if en_ui else
                        "Bugün tamamlanan görevleri, açık CRM fırsatlarını ve yarının önceliklerini özetleyen kısa bir Mesai Devir Teslim Notu oluştur."
                    )
                    st.rerun()

            if not df_hafiza.empty:
                st.caption("🧠 Organization Memory" if en_ui else "🧠 Kurumsal Hafıza Kayıtları")
                st.dataframe(df_hafiza, width="stretch", hide_index=True)

        with t_takvim:
            with st.expander("➕ Schedule Event / Reminder" if en_ui else "➕ Etkinlik / Anımsatıcı Ekle", expanded=df_animsaticilar.empty):
                with st.form("takvim_form", clear_on_submit=True):
                    a_bas = st.text_input("Task / Meeting" if en_ui else "Görev / Toplantı", placeholder="Board Demo with US Client")
                    tc1, tc2 = st.columns(2)
                    with tc1:
                        a_tar = st.date_input("Date" if en_ui else "Tarih", value=date.today(), min_value=date.today())
                    with tc2:
                        a_saat = st.time_input("Time" if en_ui else "Saat", value=dt_time(14, 0))
                    if st.form_submit_button("Add to Calendar" if en_ui else "Takvime Ekle", width="stretch", type="primary"):
                        if a_bas.strip() and animsatici_ekle_sql(aktif_user, a_bas, a_tar.strftime("%Y-%m-%d"), a_saat.strftime("%H:%M")):
                            st.rerun()
            if not df_animsaticilar.empty:
                st.dataframe(df_animsaticilar, width="stretch", hide_index=True)
                sec_aid = st.selectbox("Task ID" if en_ui else "Görev ID", df_animsaticilar["ID"].tolist())
                ac1, ac2 = st.columns(2)
                with ac1:
                    if st.button("✅ Mark Done" if en_ui else "✅ Tamamlandı", width="stretch"):
                        animsatici_durum_guncelle_sql(sec_aid, aktif_user, 1)
                        st.rerun()
                with ac2:
                    if st.button("🗑️ Delete" if en_ui else "🗑️ Sil", width="stretch"):
                        animsatici_sil_sql(sec_aid, aktif_user)
                        st.rerun()

        with t_butce:
            bk1, bk2, bk3 = st.columns(3)
            bk1.metric("Income" if en_ui else "Gelir", f"{toplam_gelir:,.0f}")
            bk2.metric("Expenses" if en_ui else "Gider", f"{toplam_gider:,.0f}")
            bk3.metric("Net", f"{butce_bakiye:+,.0f}")
            with st.expander("➕ Log Income / Expense" if en_ui else "➕ Gelir / Gider Ekle", expanded=df_butce.empty):
                with st.form("butce_form", clear_on_submit=True):
                    bt1, bt2 = st.columns(2)
                    with bt1:
                        b_tur = st.selectbox("Type" if en_ui else "Tür", ["Gider", "Gelir"])
                    with bt2:
                        b_kat = st.selectbox("Category" if en_ui else "Kategori", ["SaaS & Cloud", "Marketing", "Payroll", "Client Revenue", "Travel", "Other"])
                    b_acik = st.text_input("Description" if en_ui else "Açıklama", placeholder="AWS Hosting / Client Retainer")
                    b_tut = st.number_input("Amount" if en_ui else "Tutar", min_value=1.0, step=50.0)
                    if st.form_submit_button("Save Entry" if en_ui else "Kaydet", width="stretch", type="primary"):
                        if b_acik.strip() and butce_ekle_sql(aktif_user, b_tur, b_kat, b_acik, b_tut):
                            st.rerun()
            if not df_butce.empty:
                st.dataframe(df_butce, width="stretch", hide_index=True)
                if st.button("🔍 Run SaaS Subscription & Expense Audit" if en_ui else "🔍 Abonelik & Gider Tasarruf Denetimi", width="stretch"):
                    st.session_state.bekleyen_ders_komutu = (
                        "Audit my logged expenses in Budget and highlight recurring SaaS subscriptions or potential cost-saving opportunities."
                        if en_ui else
                        "Bütçe kayıtlarımdaki giderleri denetle; tekrarlayan yazılım aboneliklerini ve aylık tasarruf fırsatlarını 3 maddede listele."
                    )
                    st.rerun()

        with t_pomodoro:
            p_konu_in = st.text_input("Focus Session Topic" if en_ui else "Odak Konusu", value=st.session_state.pomodoro_konu)
            st.session_state.pomodoro_konu = p_konu_in
            p_dk_secim = st.selectbox("Duration (min)" if en_ui else "Süre (Dakika)", [15, 25, 45, 60], index=1)
            if st.session_state.pomodoro_bitis:
                kalan_sn = int(st.session_state.pomodoro_bitis - time.time())
                if kalan_sn > 0:
                    st.markdown(f"<div class='pomodoro-box'><div style='color:#d4af37;'>🔥 FOCUS ACTIVE</div><div class='pomodoro-time'>{kalan_sn//60:02d}:{kalan_sn%60:02d}</div></div>", unsafe_allow_html=True)
                    pm1, pm2 = st.columns(2)
                    with pm1:
                        if st.button("🔄 Refresh" if en_ui else "🔄 Yenile", width="stretch"):
                            st.rerun()
                    with pm2:
                        if st.button("✅ Complete" if en_ui else "✅ Tamamla", width="stretch", type="primary"):
                            odak_kaydet_sql(aktif_user, p_konu_in, st.session_state.pomodoro_sure_dk)
                            st.session_state.pomodoro_bitis = None
                            st.rerun()
                else:
                    odak_kaydet_sql(aktif_user, p_konu_in, st.session_state.pomodoro_sure_dk)
                    st.session_state.pomodoro_bitis = None
                    st.rerun()
            else:
                st.markdown(f"<div class='pomodoro-box'><div style='color:#d4af37;'>⏱️ READY</div><div class='pomodoro-time'>{p_dk_secim:02d}:00</div></div>", unsafe_allow_html=True)
                if st.button("▶️ Start Focus Timer" if en_ui else "▶️ Sayacı Başlat", width="stretch", type="primary"):
                    st.session_state.pomodoro_sure_dk = p_dk_secim
                    st.session_state.pomodoro_bitis = time.time() + (p_dk_secim * 60)
                    st.rerun()
            if not df_odak.empty:
                st.dataframe(df_odak.head(8), width="stretch", hide_index=True)

    # ------------------------------------------
    # MODÜL 1: SALES, CRM, OKRs & GROWTH
    # ------------------------------------------
    elif secilen_alan_idx == 1:
        t_crm, t_okr, t_outreach, t_roi = st.tabs([
            "🤝 CRM & Churn Alert" if en_ui else "🤝 CRM & Kayıp Uyarısı",
            "🎯 OKR Goals" if en_ui else "🎯 OKR Hedefler",
            "✉️ Sales & Case Study" if en_ui else "✉️ Satış & Vaka Analizi",
            "📈 ROI Calculator" if en_ui else "📈 ROI Hesaplayıcı"
        ])

        with t_crm:
            with st.expander("➕ Add New Deal / Client" if en_ui else "➕ Yeni Müşteri Anlaşması Ekle", expanded=df_crm.empty):
                with st.form("crm_form", clear_on_submit=True):
                    cc1, cc2 = st.columns(2)
                    with cc1:
                        c_sirket = st.text_input("Company Name" if en_ui else "Şirket Adı", placeholder="Apex Logistics LLC")
                        c_email = st.text_input("Contact Email" if en_ui else "Yetkili E-Posta", placeholder="vp@apexlogistics.com")
                    with cc2:
                        c_yetkili = st.text_input("Decision Maker" if en_ui else "Karar Verici", placeholder="John Miller, VP Ops")
                        c_tutar = st.number_input("Deal Value ($)" if en_ui else "Anlaşma Tutarı ($)", min_value=0.0, value=5000.0, step=500.0)
                    c_asama = st.selectbox("Stage" if en_ui else "Aşama", ["Lead", "Proposal", "Negotiation", "Won", "Lost"])
                    if st.form_submit_button("Save Deal" if en_ui else "CRM'e Kaydet", width="stretch", type="primary"):
                        if c_sirket.strip():
                            crm_ekle_sql(aktif_user, c_sirket, c_yetkili, c_email, c_tutar, c_asama)
                            st.rerun()

            if not df_crm.empty:
                acik_firsatlar = df_crm[df_crm["Stage"].isin(["Lead", "Proposal", "Negotiation"])]
                if not acik_firsatlar.empty:
                    st.warning(
                        f"⚠️ **Follow-Up Alert:** {len(acik_firsatlar)} open deals waiting in pipeline (${acik_firsatlar['Deal_Value'].sum():,.0f})."
                        if en_ui else
                        f"⚠️ **Takip Uyarısı:** CRM hattında kapanmayı bekleyen {len(acik_firsatlar)} açık anlaşma var (${acik_firsatlar['Deal_Value'].sum():,.0f})."
                    )
                st.dataframe(df_crm, width="stretch", hide_index=True)
                u1, u2, u3 = st.columns([1, 1.3, 1])
                with u1:
                    sec_cid = st.selectbox("Deal ID", df_crm["ID"].tolist())
                with u2:
                    yeni_st = st.selectbox("New Stage" if en_ui else "Yeni Aşama", ["Lead", "Proposal", "Negotiation", "Won", "Lost"])
                with u3:
                    st.write("")
                    st.write("")
                    if st.button("Update" if en_ui else "Güncelle", width="stretch", type="primary"):
                        crm_asama_guncelle_sql(sec_cid, aktif_user, yeni_st)
                        st.rerun()

        with t_okr:
            with st.expander("➕ Create Quarterly OKR" if en_ui else "➕ Çeyreklik OKR Hedefi Ekle", expanded=df_okr.empty):
                with st.form("okr_form", clear_on_submit=True):
                    o_ad = st.text_input("Objective Title" if en_ui else "Hedef Başlığı", placeholder="Q1 US Enterprise Revenue Target")
                    oc1, oc2, oc3 = st.columns(3)
                    with oc1:
                        o_tur = st.selectbox("Type" if en_ui else "Tür", ["Revenue", "Clients", "Custom"])
                    with oc2:
                        o_mevcut = st.number_input("Current" if en_ui else "Mevcut", min_value=0.0, value=0.0, step=500.0)
                    with oc3:
                        o_hedef = st.number_input("Target" if en_ui else "Hedef", min_value=1.0, value=50000.0, step=1000.0)
                    if st.form_submit_button("Save OKR" if en_ui else "Hedefi Kaydet", width="stretch", type="primary"):
                        if o_ad.strip():
                            okr_ekle_sql(aktif_user, o_ad, o_tur, o_mevcut, o_hedef, "$" if o_tur == "Revenue" else "#")
                            st.rerun()

            if not df_okr.empty:
                for _, row in df_okr.iterrows():
                    oran = min(1.0, float(row["Current"]) / float(row["Target"])) if row["Target"] > 0 else 0.0
                    st.markdown(f"**{row['Objective']}** — `{row['Unit']}{row['Current']:,.0f} / {row['Unit']}{row['Target']:,.0f}` (**%{oran*100:.1f}**)")
                    st.progress(oran)
                sil_oid = st.selectbox("Remove OKR ID" if en_ui else "Silinecek Hedef ID", df_okr["ID"].tolist())
                if st.button("🗑️ Delete OKR" if en_ui else "🗑️ Hedefi Sil", width="stretch"):
                    okr_sil_sql(sil_oid, aktif_user)
                    st.rerun()

        with t_outreach:
            hedef_sirket_in = st.text_input("Target Company / Quote" if en_ui else "Hedef Şirket veya Müşteri Yorumu", value=df_crm.iloc[0]["Company"] if not df_crm.empty else "Acme Corp — VP of Operations")
            eposta_tipi = st.selectbox(
                "Sales Asset Type" if en_ui else "Satış İçeriği Türü",
                [
                    "Cold Outreach Email (Value-First)",
                    "LinkedIn Decision-Maker Connection Message (3 Sentences)",
                    "Objection Handler (Price / Security Pushback)",
                    "Customer Quote -> B2B Case Study"
                ]
            )
            ek_not = st.text_input("Context / Objection / Testimonial" if en_ui else "Detay / İtiraz / Müşteri Yorumu", value="Client asked how we prevent employees from leaking sensitive data to AI.")
            if st.button("✨ Generate Sales Asset" if en_ui else "✨ Satış İçeriği Üret", width="stretch", type="primary"):
                st.session_state.bekleyen_ders_komutu = (
                    f"Act as a top US Enterprise Account Executive for '{sirket_adi}'. Task: {eposta_tipi} for '{hedef_sirket_in}'. "
                    f"Context: {ek_not}. Keep it crisp, persuasive, and aligned with US B2B standards."
                )
                st.rerun()

        with t_roi:
            st.caption("Show US prospects how much time & compliance risk your AI Workspace saves them." if en_ui else "ABD'li müşteriye yazılımınızın aylık zaman ve maliyet tasarrufunu gösterin.")
            calisan_sayisi = st.slider("Number of Employees" if en_ui else "Çalışan Sayısı", min_value=5, max_value=500, value=25, step=5)
            saatlik_ucret = st.number_input("Avg. Hourly Cost ($)" if en_ui else "Ortalama Saatlik Maliyet ($)", min_value=15.0, value=45.0, step=5.0)
            haftalik_tasarruf_saat = calisan_sayisi * 3.5
            aylik_tasarruf_usd = haftalik_tasarruf_saat * 4 * saatlik_ucret
            rc1, rc2 = st.columns(2)
            rc1.metric("Monthly Hours Saved" if en_ui else "Aylık Zaman Tasarrufu", f"{haftalik_tasarruf_saat*4:,.0f} hrs")
            rc2.metric("Estimated Monthly Value" if en_ui else "Tahmini Aylık Getiri", f"${aylik_tasarruf_usd:,.0f} / mo")

    # ------------------------------------------
    # MODÜL 2: LEGAL, INVOICING & FINANCE
    # ------------------------------------------
    elif secilen_alan_idx == 2:
        t_fatura, t_nda, t_portfoy = st.tabs([
            "📄 Invoice & Proposal PDF" if en_ui else "📄 Fatura & Teklif PDF",
            "⚖️ Contract & Vendor Risk" if en_ui else "⚖️ Sözleşme & Tedarikçi Riski",
            "💼 Portfolio & Market" if en_ui else "💼 Portföy & Borsa"
        ])

        with t_fatura:
            with st.form("fatura_form"):
                fc1, fc2 = st.columns(2)
                with fc1:
                    b_tipi = st.selectbox("Document Type" if en_ui else "Belge Türü", ["INVOICE", "PROPOSAL"])
                    f_no = st.text_input("Document #" if en_ui else "Belge No", value=f"DOC-{random.randint(1000,9999)}")
                    f_musteri = st.text_input("Client Company" if en_ui else "Müşteri Şirket", placeholder="Apex Logistics LLC")
                with fc2:
                    f_email = st.text_input("Client Email" if en_ui else "Müşteri E-Posta", placeholder="billing@apexlogistics.com")
                    f_aciklama = st.text_input("Service / Scope" if en_ui else "Hizmet / Kapsam", placeholder="Enterprise AI Workspace Annual License")
                    f_tutar = st.number_input("Subtotal ($)" if en_ui else "Tutar ($)", min_value=1.0, value=2500.0, step=100.0)
                f_vergi = st.number_input("Tax / VAT (%)" if en_ui else "Vergi / KDV (%)", min_value=0.0, max_value=50.0, value=0.0, step=1.0)
                if st.form_submit_button("🧾 Generate Branded PDF" if en_ui else "🧾 Antetli PDF Oluştur", width="stretch", type="primary"):
                    if f_musteri.strip() and f_aciklama.strip():
                        fatura_kaydet_sql(aktif_user, f_no, f_musteri, f_aciklama, f_tutar, f_vergi)
                        pdf_b, pdf_n, pdf_m = fatura_pdf_uret(sirket_adi, f_musteri, f_email, f_no, f_aciklama, f_tutar, f_vergi, "$", b_tipi, footer_text)
                        st.session_state.son_fatura_pdf = (pdf_b, pdf_n, pdf_m)
                        st.success(f"{b_tipi} {f_no} ready!")

            if st.session_state.get("son_fatura_pdf"):
                pb, pn, pm = st.session_state.son_fatura_pdf
                st.download_button(f"📥 Download {pn}", data=pb, file_name=pn, mime=pm, width="stretch", type="primary")
            if not df_faturalar.empty:
                st.dataframe(df_faturalar, width="stretch", hide_index=True)
                if st.button("✉️ Draft Polite Payment Reminder Email" if en_ui else "✉️ Nazik Ödeme Hatırlatma E-Postası Yaz", width="stretch"):
                    son_f = df_faturalar.iloc[0]
                    st.session_state.bekleyen_ders_komutu = (
                        f"Draft a polite, professional US business payment reminder email to '{son_f['Client']}' regarding Invoice #{son_f['Invoice_No']} for ${son_f['Subtotal']:,.2f}."
                    )
                    st.rerun()

        with t_nda:
            analiz_modu = st.radio(
                "Analysis Type" if en_ui else "Analiz Türü",
                ["Contract / NDA Red Flag Scan", "Vendor / Partner Trust Scorecard (0-10)"],
                horizontal=True
            )
            sozlesme_metni = st.text_area(
                "Paste Contract Text or Vendor Details" if en_ui else "Sözleşme Metnini veya Tedarikçi Bilgilerini Yapıştırın",
                height=140,
                placeholder="Paste clauses, indemnification terms, or vendor website/description..."
            )
            if st.button("🔍 Run Risk Assessment" if en_ui else "🔍 Risk Değerlendirmesi Çalıştır", width="stretch", type="primary"):
                if sozlesme_metni.strip():
                    if "Vendor" in analiz_modu:
                        st.session_state.bekleyen_ders_komutu = (
                            "Act as a US Enterprise Procurement & Security Auditor. Evaluate this vendor/partner and output a 0-10 Trust Scorecard covering data privacy, reliability, and contract risk:\n\n"
                            f"{sozlesme_metni[:6000]}"
                        )
                    else:
                        st.session_state.bekleyen_ders_komutu = (
                            "Act as a senior US commercial contract attorney. Analyze the following contract/NDA text for red flags "
                            "(auto-renewal traps, uncapped liability, IP ownership transfer, unilateral termination). "
                            f"List risk level (High/Medium/Low) and suggested redline edits:\n\n{sozlesme_metni[:6000]}"
                        )
                    st.rerun()

        with t_portfoy:
            if not df_portfoy.empty:
                st.dataframe(df_portfoy, width="stretch", hide_index=True)
            with st.expander("➕ Add Asset / View Chart" if en_ui else "➕ Varlık Ekle / Grafik", expanded=df_portfoy.empty):
                pc1, pc2, pc3 = st.columns([1.2, 1, 1])
                with pc1:
                    p_sem = st.text_input("Ticker", placeholder="NVDA / AAPL / THYAO")
                with pc2:
                    p_adt = st.number_input("Shares", min_value=0.01, value=10.0)
                with pc3:
                    p_als = st.number_input("Entry", min_value=0.01, value=120.0)
                if st.button("Add Asset" if en_ui else "Portföye Ekle", width="stretch"):
                    if p_sem.strip():
                        portfoy_ekle_sql(aktif_user, sembol_normalize_et(p_sem), p_adt, p_als)
                        st.rerun()
            b_data = borsa_verisi_cek(takip_sembolu, "1mo")
            if b_data:
                st.caption(f"📈 {b_data['sembol']}: **{b_data['son_fiyat']}** (%{b_data['gunluk_degisim']})")
                st.line_chart(b_data["grafik_df"])

    # ------------------------------------------
    # MODÜL 3: STUDIO, WIDGET & CONTENT
    # ------------------------------------------
    elif secilen_alan_idx == 3:
        t_studyo, t_widget, t_toplanti, t_pazarlama = st.tabs([
            "💻 Code & Docs" if en_ui else "💻 Kod & Doküman",
            "💬 Web Chat Widget" if en_ui else "💬 Site Destek Widget'ı",
            "🎙️ Meeting Minutes" if en_ui else "🎙️ Toplantı Tutanağı",
            "📣 Marketing & Brand" if en_ui else "📣 Pazarlama & Görsel"
        ])

        with t_studyo:
            st1, st2 = st.columns([1.2, 1])
            with st1:
                secili_cikti_format = st.selectbox("Format", ["Python (.py)", "HTML (.html)", "DOCX (.docx)", "PDF (.pdf)", "Metin (.txt)"])
            with st2:
                st.write("")
                st.write("")
                dosya_bytes, dosya_adi, dosya_mime = dokuman_dosya_uret(st.session_state.studyo_icerik, secili_cikti_format)
                st.download_button(f"📥 Download {dosya_adi}", data=dosya_bytes, file_name=dosya_adi, mime=dosya_mime, width="stretch", type="primary")
            duzenlenen_icerik = st.text_area("Editor", value=st.session_state.studyo_icerik, height=220)
            if duzenlenen_icerik != st.session_state.studyo_icerik:
                st.session_state.studyo_icerik = duzenlenen_icerik
            if "<html" in duzenlenen_icerik.lower() or "<div" in duzenlenen_icerik.lower():
                st.components.v1.html(duzenlenen_icerik, height=240, scrolling=True)
            else:
                st.code(duzenlenen_icerik, language="python" if "Python" in secili_cikti_format else "markdown")

        with t_widget:
            st.caption("Generate an embeddable AI chat bubble for any client website." if en_ui else "Müşteri web sitesine tek yapıştırmada eklenen canlı destek sohbet baloncuğu kodu üretin.")
            wc1, wc2 = st.columns([2, 1])
            with wc1:
                w_karsilama = st.text_input("Welcome Greeting" if en_ui else "Karşılama Mesajı", value=f"Hi! Welcome to {sirket_adi}. How can we assist you?")
            with wc2:
                w_renk = st.color_picker("Brand Color" if en_ui else "Marka Rengi", value="#D4AF37")
            widget_html = destek_widget_kodu_uret(sirket_adi, w_renk, w_karsilama)
            st.code(widget_html, language="html")
            st.download_button(
                "📥 Download Embeddable Widget (.html)" if en_ui else "📥 Widget Kodunu İndir (.html)",
                data=widget_html.encode("utf-8"),
                file_name="ai_support_widget.html",
                mime="text/html",
                width="stretch",
                type="primary"
            )

        with t_toplanti:
            st.caption("Paste raw meeting notes or transcript to extract decisions and auto-schedule tasks." if en_ui else "Toplantı notlarını veya ses dökümünü yapıştırın; kararları ve görevleri çıkarıp takvime işlesin.")
            toplanti_metni = st.text_area("Meeting Transcript / Notes" if en_ui else "Toplantı Metni / Notları", height=140, placeholder="John will send the pricing proposal to Apex Corp by tomorrow 10:00 AM...")
            if st.button("📋 Extract Minutes & Schedule Tasks" if en_ui else "📋 Tutanak Çıkar & Görevleri Planla", width="stretch", type="primary"):
                if toplanti_metni.strip():
                    st.session_state.bekleyen_ders_komutu = (
                        "Summarize this meeting into: 1) Executive Summary, 2) Key Decisions, 3) Action Items. "
                        "Also append [ANIMSATICI: TaskTitle | YYYY-MM-DD | HH:MM | Normal] tags for any scheduled deadlines:\n\n"
                        f"{toplanti_metni[:5000]}"
                    )
                    st.rerun()

        with t_pazarlama:
            m_konu = st.text_input("Product Feature / Topic" if en_ui else "Ürün Özelliği / Konu", value="Zero-Leak DLP & PII Shield for Enterprise Teams")
            mc1, mc2 = st.columns(2)
            with mc1:
                if st.button("📝 Generate SEO Launch Post" if en_ui else "📝 SEO Duyuru Yazısı", width="stretch", type="primary"):
                    st.session_state.bekleyen_ders_komutu = f"Write a high-converting SEO product launch blog post for '{sirket_adi}' about: {m_konu}."
                    st.rerun()
            with mc2:
                if st.button("📅 5-Day LinkedIn Calendar" if en_ui else "📅 5 Günlük LinkedIn Takvimi", width="stretch"):
                    st.session_state.bekleyen_ders_komutu = f"Create a 5-day B2B LinkedIn & X content calendar for '{sirket_adi}' focused on: {m_konu}."
                    st.rerun()

            gp = st.text_input("Visual / Logo Prompt" if en_ui else "Logo / Görsel Tarifi", placeholder="Minimalist gold and black tech logo")
            if st.button("✨ Generate Brand Visual" if en_ui else "✨ Görsel Üret", width="stretch"):
                if gp.strip() and not hassas_veri_tara(gp)[0]:
                    try:
                        g_res = genai.Client(api_key=ETKIN_API_KEY).models.generate_images(model="imagen-3.0-generate-002", prompt=gp.strip(), config=types.GenerateImagesConfig(number_of_images=1))
                        if g_res.generated_images:
                            st.session_state.uretilen_gorsel_bytes = g_res.generated_images[0].image.image_bytes
                    except Exception as ge:
                        st.warning(str(ge))
            if st.session_state.uretilen_gorsel_bytes:
                st.image(st.session_state.uretilen_gorsel_bytes, width="stretch")

    # ------------------------------------------
    # MODÜL 4: SECURITY, SOP, COMPETITORS & DATA
    # ------------------------------------------
    else:
        t_dlp, t_sop, t_rakip, t_veri = st.tabs([
            "🛡️ DLP & Compliance" if en_ui else "🛡️ DLP & Uyumluluk",
            "📚 Company SOPs" if en_ui else "📚 Şirket Bilgi Bankası",
            "🔭 Competitor Radar" if en_ui else "🔭 Rakip Radarı",
            "🗺️ Maps & CSV" if en_ui else "🗺️ Harita & CSV"
        ])

        with t_dlp:
            with st.expander("🧹 One-Click Text PII Redactor" if en_ui else "🧹 Tek Tıkla Metin Sansürleyici", expanded=False):
                ham_red_metin = st.text_area("Paste text containing SSN, IBAN, Card, Email, or Phone" if en_ui else "SSN, IBAN, Kart, E-posta veya Telefon içeren metni yapıştırın", height=85)
                if st.button("🔒 Redact Sensitive Data" if en_ui else "🔒 Hassas Verileri Temizle", width="stretch"):
                    st.code(metin_hassas_veri_sansurle(ham_red_metin), language="text")

            cc_b1, cc_b2 = st.columns(2)
            with cc_b1:
                if st.button("📜 Generate Employee AI Policy" if en_ui else "📜 Çalışan AI Politikası Üret", width="stretch"):
                    st.session_state.bekleyen_ders_komutu = (
                        f"Draft a formal US Corporate Employee Acceptable AI Usage & Data Privacy Policy for '{sirket_adi}' ready to be signed by staff."
                    )
                    st.rerun()
            with cc_b2:
                if st.button("✅ SOC2 / HIPAA Readiness List" if en_ui else "✅ SOC2 / HIPAA Kontrol Listesi", width="stretch"):
                    st.session_state.bekleyen_ders_komutu = (
                        f"Generate a practical SOC2 & HIPAA AI Data Security Readiness Checklist for '{sirket_adi}'."
                    )
                    st.rerun()

            if not df_dlp.empty:
                st.download_button(
                    "📥 Export Compliance Audit Log (CSV)" if en_ui else "📥 Denetim Günlüğünü İndir (CSV)",
                    data=df_csv_bytes(df_dlp),
                    file_name="DLP_Compliance_Audit_Log.csv",
                    mime="text/csv",
                    width="stretch",
                    type="primary"
                )
                st.dataframe(df_dlp, width="stretch", hide_index=True)
            else:
                st.success("Zero PII leaks detected. Test by typing `123-45-6789` in chat." if en_ui else "Henüz veri sızıntısı girişimi yok. Test için sohbete `123-45-6789` yazabilirsiniz.")

        with t_sop:
            if kullanici_rol == "Admin":
                with st.form("sop_form", clear_on_submit=True):
                    s_bas = st.text_input("Policy / SOP Title" if en_ui else "Kural / Politika Başlığı", placeholder="Refund & Enterprise SLA Policy")
                    s_kat = st.selectbox("Department" if en_ui else "Departman", ["Sales & Pricing", "Legal & SLA", "HR & Operations", "Support"])
                    s_ic = st.text_area("Policy Content" if en_ui else "Kural İçeriği", height=85, placeholder="Enterprise annual plans include 99.9% uptime SLA and 30-day money-back guarantee.")
                    if st.form_submit_button("💾 Publish SOP" if en_ui else "💾 Bilgi Bankasına Ekle", width="stretch", type="primary"):
                        if s_bas.strip() and s_ic.strip() and sop_ekle_sql(aktif_user, s_bas, s_kat, s_ic):
                            st.rerun()
            if not df_sop.empty:
                st.dataframe(df_sop, width="stretch", hide_index=True)
                sc_s1, sc_s2 = st.columns(2)
                with sc_s1:
                    if st.button("💬 Generate Top-10 Support Macros" if en_ui else "💬 10 Hazır Destek Yanıtı Üret", width="stretch"):
                        st.session_state.bekleyen_ders_komutu = (
                            f"Based strictly on '{sirket_adi}' Company SOPs above, generate 10 ready-to-copy customer support reply macros."
                        )
                        st.rerun()
                with sc_s2:
                    if kullanici_rol == "Admin":
                        sil_sid = st.selectbox("Remove SOP ID" if en_ui else "Silinecek Kural ID", df_sop["ID"].tolist(), label_visibility="collapsed")
                        if st.button("🗑️ Delete SOP" if en_ui else "🗑️ Kuralı Sil", width="stretch"):
                            sop_sil_sql(sil_sid, aktif_user)
                            st.rerun()

        with t_rakip:
            with st.form("rakip_form", clear_on_submit=True):
                rc1, rc2 = st.columns(2)
                with rc1:
                    r_ad = st.text_input("Competitor Name" if en_ui else "Rakip Firma Adı", placeholder="Gong / Jasper / Notion AI")
                with rc2:
                    r_web = st.text_input("Website" if en_ui else "Web Sitesi", placeholder="https://...")
                r_not = st.text_input("Pricing / Focus Notes" if en_ui else "Fiyat / Odak Notu", placeholder="$99/user/mo, lacks local DLP redaction")
                if st.form_submit_button("➕ Add Competitor" if en_ui else "➕ Rakip Ekle", width="stretch"):
                    if r_ad.strip():
                        rakip_ekle_sql(aktif_user, r_ad, r_web, r_not)
                        st.rerun()
            if not df_rakipler.empty:
                st.dataframe(df_rakipler, width="stretch", hide_index=True)
                if st.button("🔭 Run Live Competitor Battlecard Analysis" if en_ui else "🔭 Canlı Rekabet Analizi Çalıştır", width="stretch", type="primary"):
                    rakip_listesi = ", ".join(df_rakipler.iloc[:, 1].tolist())
                    st.session_state.bekleyen_ders_komutu = (
                        f"Compare '{sirket_adi}' against these competitors: {rakip_listesi}. "
                        "Build a concise Competitive Battlecard table comparing pricing, strengths, weaknesses, and how we win."
                    )
                    st.rerun()

        with t_veri:
            konum_girdi = st.text_input("Location / Address" if en_ui else "Konum / Adres", value=st.session_state.son_harita_sorgusu)
            if st.button("📍 Search Map" if en_ui else "📍 Haritada Ara", width="stretch"):
                st.session_state.son_harita_sorgusu = konum_girdi.strip()
                st.rerun()
            arama_link, yol_link, embed_link = google_maps_linkleri_olustur(st.session_state.son_harita_sorgusu)
            st.markdown(f"[🗺️ Open Google Maps]({arama_link}) | [🧭 Directions]({yol_link})")
            st.components.v1.iframe(embed_link, height=220, scrolling=False)

            yuklenen_tablo = st.file_uploader("📂 Upload CSV or Excel" if en_ui else "📂 CSV veya Excel Yükle", type=["csv", "xlsx", "xls"])
            if yuklenen_tablo is not None:
                try:
                    st.session_state.aktif_analiz_df = tablo_dosyasi_oku(yuklenen_tablo)
                except Exception as e:
                    st.error(str(e))
            if st.session_state.get("aktif_analiz_df") is not None:
                st.dataframe(st.session_state.aktif_analiz_df.head(25), width="stretch", hide_index=True)

# ==========================================
# 💬 SOL SÜTUN: KURUMSAL SOHBET ALANI
# ==========================================
with col1:
    st.subheader(f"💬 {aktif_oda_baslik}")

    if st.session_state.get("son_ses_verisi"):
        st.audio(st.session_state.son_ses_verisi, format="audio/mp3", autoplay=True)
        st.session_state.son_ses_verisi = None

    expander_baslik = "📎 Attach PDF / Image & ⚡ Executive Templates" if en_ui else "📎 PDF / Görsel Ekle & ⚡ Hazır Şablonlar"
    with st.expander(expander_baslik, expanded=False):
        c_up1, c_up2 = st.columns(2)
        with c_up1:
            yuklenen_resim = st.file_uploader("📸 Image" if en_ui else "📸 Görsel", type=["png", "jpg", "jpeg"])
        with c_up2:
            yuklenen_pdf = st.file_uploader("📄 PDF Document" if en_ui else "📄 PDF Belge", type=["pdf"])

        sablon_secenekleri = (
            [
                "Select Executive Template...",
                "📋 Summarize the attached PDF into a 3-bullet TL;DR action brief:",
                "⚖️ Scan the attached PDF contract for legal red flags:",
                "🤝 Add 'Apex Corp' ($15,000 deal, contact: Sarah Jenkins) to CRM pipeline.",
                "📄 Create a $3,500 consulting invoice for 'Global Tech Inc'.",
                "✉️ Draft a formal US B2B follow-up email based on our company SOPs:",
                "🌐 Build a clean HTML executive dashboard and open in Studio:"
            ]
            if en_ui else
            [
                "Hazır Şablon Seçiniz...",
                "📋 Yüklediğim PDF belgesini 3 maddelik yönetici özeti (TL;DR) haline getir:",
                "⚖️ Yüklediğim PDF sözleşmedeki hukuki riskleri ve gizli maddeleri tara:",
                "🤝 'Apex Corp' (15.000$ anlaşma, yetkili: Sarah Jenkins) kaydını CRM'e ekle.",
                "📄 'Global Tech Inc' firması için 3.500$ tutarında danışmanlık faturası oluştur.",
                "✉️ Şirket bilgi bankamızdaki kurallara uygun kurumsal takip e-postası yaz:",
                "🌐 Modern bir HTML yönetici paneli tasarla ve Stüdyo'ya aktar:"
            ]
        )
        sablon_secim = st.selectbox("⚡ Template" if en_ui else "⚡ Şablon", sablon_secenekleri)
        if sablon_secim != sablon_secenekleri[0]:
            if st.button("🚀 Run Template" if en_ui else "🚀 Şablonu Çalıştır", width="stretch"):
                st.session_state.bekleyen_ders_komutu = sablon_secim
                st.rerun()

    oda_mesajlari = oda_mesajlarini_getir(aktif_oda_id, aktif_user)
    if not oda_mesajlari:
        with st.chat_message("assistant"):
            if en_ui:
                st.markdown(f"Welcome to **{sirket_adi}**, **{aktif_user.upper()}**. Your DLP & PII Shield is active. Manage CRM deals, generate branded PDF invoices, scan contracts, or build website widgets.")
            else:
                st.markdown(f"**{sirket_adi}** çalışma alanına hoş geldiniz **{aktif_user.upper()}**. DLP Veri Kalkanı aktif; CRM anlaşması ekleyebilir, antetli PDF fatura kesebilir, sözleşme tarayabilir veya canlı destek widget'ı üretebilirsiniz.")
    else:
        for mesaj in oda_mesajlari:
            with st.chat_message(mesaj["rol"]):
                st.markdown(mesaj["icerik"], unsafe_allow_html=True)

    ses_kaydi = st.audio_input("🎙️ Voice Command" if en_ui else "🎙️ Sesli Komut")
    yeni_ses_geldi = False
    ses_bytes = None
    if ses_kaydi is not None:
        ses_bytes = ses_kaydi.getvalue()
        ses_imza = hashlib.md5(ses_bytes).hexdigest()
        if st.session_state.get("islenen_ses_imza") != ses_imza:
            st.session_state.islenen_ses_imza = ses_imza
            yeni_ses_geldi = True

    soru = st.chat_input(
        "✨ Ask anything — manage CRM, scan contracts, generate invoices, or write code..."
        if en_ui else
        "✨ Yazın — CRM anlaşması ekleyin, sözleşme tarayın, fatura kesin veya kod yazdırın..."
    )

    bekleyen_ders = st.session_state.pop("bekleyen_ders_komutu", None)
    if bekleyen_ders and not soru and not yeni_ses_geldi:
        soru = bekleyen_ders

    if soru or yeni_ses_geldi:
        if soru and kvkk_kalkan_aktif:
            veri_var_mi, bulunan_turler = hassas_veri_tara(soru)
            if veri_var_mi:
                dlp_log_ekle(aktif_user, bulunan_turler, kaynak="Chat Input")
                st.error(
                    f"🛡️ **DLP & PII Shield:** Sensitive data detected ({', '.join(bulunan_turler)}), logged to Audit Trail, and blocked."
                    if en_ui else
                    f"🛡️ **DLP Veri Kalkanı:** Hassas veri tespit edildi ({', '.join(bulunan_turler)}), denetim günlüğüne işlendi ve engellendi."
                )
                st.stop()

        if yeni_ses_geldi:
            kullanici_gosterim = "🎙️ *[Voice Command]*" if en_ui else "🎙️ *[Sesli Komut]*"
            mesaj_kaydet_sql(aktif_oda_id, aktif_user, "user", kullanici_gosterim)
            with st.chat_message("user"):
                st.markdown(kullanici_gosterim)
        else:
            mesaj_kaydet_sql(aktif_oda_id, aktif_user, "user", soru)
            with st.chat_message("user"):
                st.markdown(soru)

        guncel_mesajlar = oda_mesajlarini_getir(aktif_oda_id, aktif_user)
        gecmis_metni = "\n".join([f"{'User' if m['rol']=='user' else 'Assistant'}: {m['icerik']}" for m in guncel_mesajlar[-9:-1]])

        konum_istegi = bool(soru and harita_sorusu_mu(soru))
        if konum_istegi and soru:
            st.session_state.son_harita_sorgusu = soru.strip()
            st.session_state.bekleyen_alan_idx = 4

        web_verisi, kaynak_linkleri = ("Off", [])
        if (canli_arama_aktif or konum_istegi) and soru and web_aramasi_gerekli_mi(soru):
            web_verisi, kaynak_linkleri = internette_ara(soru, "google maps" if konum_istegi else "", max_sonuc=5)

        sop_ozeti = df_sop.to_string(index=False) if not df_sop.empty else "None"
        crm_ozeti = df_crm[["Company", "Contact", "Deal_Value", "Stage"]].head(12).to_string(index=False) if not df_crm.empty else "Empty"
        okr_ozeti = df_okr[["Objective", "Current", "Target", "Unit"]].to_string(index=False) if not df_okr.empty else "Empty"
        hafiza_ozeti = df_hafiza.to_string(index=False) if not df_hafiza.empty else "Empty"
        takvim_ozeti = df_animsaticilar.to_string(index=False) if not df_animsaticilar.empty else "Empty"
        butce_ozeti = f"Income: {toplam_gelir:,.0f} | Expenses: {toplam_gider:,.0f} | Net: {butce_bakiye:+,.0f}"
        pdf_icerigi = pdf_metin_cikar(yuklenen_pdf) if yuklenen_pdf is not None else "None"
        excel_ozeti = st.session_state.get("aktif_analiz_df").head(20).to_string(index=False) if st.session_state.get("aktif_analiz_df") is not None else "None"
        hava_str = f"{hava_veri['sehir']} {hava_veri['f']}F / {hava_veri['c']}C" if hava_veri else "N/A"

        sistem_talimati = f"""
        You are Smile AI, an ultra-sharp, empathetic, and witty executive AI collaborator built for '{sirket_adi}', assisting '{aktif_user}' (Role: {kullanici_rol}).

        CORE PERSONALITY & INTELLIGENCE RULES:
        - Respond naturally in the user's exact language and tone (if they speak casual Turkish, respond in natural, smart, peer-like Turkish; if formal English, respond in sharp executive English).
        - Never use robotic filler openings like "Merhaba, size nasıl yardımcı olabilirim?" or "İşte istediğiniz liste:". Jump straight into the insight or answer.
        - Match depth to the question: keep casual greetings ("selam nasılsın") warm, witty, and brief; give thorough, structured, step-by-step analysis for business, strategy, legal, or coding tasks.
        - Strictly respect Company SOPs below when answering business questions.

        LIVE CONTEXT:
        DATE/TIME: {datetime.now().strftime('%Y-%m-%d %H:%M')} | WEATHER: {hava_str} | USD/TRY: {usd_try}
        COMPANY SOPs & POLICIES: {sop_ozeti}
        CRM PIPELINE: {crm_ozeti}
        QUARTERLY OKRs: {okr_ozeti}
        CALENDAR: {takvim_ozeti}
        BUDGET: {butce_ozeti}
        MEMORY: {hafiza_ozeti}
        EXCEL/CSV: {excel_ozeti}
        PDF DOCUMENT: {pdf_icerigi}
        WEB SEARCH: {web_verisi}
        RECENT CHAT: {gecmis_metni}

        AUTOMATED ACTION TAGS (Append at the VERY LAST LINE only when triggered):
        - Add CRM Deal: [CRM: Company | ContactName | Email | NumericDealValue | Stage]
        - Issue Invoice: [FATURA: ClientCompany | ServiceDescription | NumericAmount | TaxPct]
        - Budget Entry: [BUTCE: GelirVeyaGider | Category | Description | NumericAmount]
        - Calendar Reminder: [ANIMSATICI: Title | YYYY-MM-DD | HH:MM | Normal]
        - Map Search: [HARITA: Query]
        - Save Memory: [HAFIZA: Category | Fact]
        - Code/HTML: Wrap code in ```python ... ``` or ```html ... ``` blocks.
        """

        talep_metni = soru if soru else "Listen to the attached voice command and respond."
        icerik_paketi = [f"{sistem_talimati}\n\nUser Request: {talep_metni}"]
        if yeni_ses_geldi and ses_bytes:
            icerik_paketi.append(types.Part.from_bytes(data=ses_bytes, mime_type="audio/wav"))
        if yuklenen_resim is not None:
            icerik_paketi.append(Image.open(yuklenen_resim))

        with st.chat_message("assistant"):
            cevap_alani = st.empty()
            tam_cevap = ""
            client = genai.Client(api_key=ETKIN_API_KEY)
            basarili = False
            hata_detayi = ""
            aday_modeller = ["gemini-3.1-pro-preview", "gemini-3-flash-preview", "gemini-3.1-flash-lite"]
            for model_adi in aday_modeller:
                try:
                    stream = client.models.generate_content_stream(
                        model=model_adi,
                        contents=icerik_paketi,
                        config=types.GenerateContentConfig(
                            temperature=0.65,
                            safety_settings=smile_guvenlik_ayarlari()
                        )
                    )
                    for parca in stream:
                        if parca.text:
                            tam_cevap += parca.text
                            temiz_gosterim = re.sub(r"\[(CRM|FATURA|HAFIZA|PORTFOY|ANIMSATICI|KELIME|HARITA|NOT|BUTCE):.*?\]", "", tam_cevap)
                            cevap_alani.markdown(temiz_gosterim + " ▌")
                    basarili = True
                    break
                except Exception as e:
                    hata_detayi = str(e)
                    tam_cevap = ""
                    continue
            if not basarili:
                tam_cevap = f"⚠️ API / Model Hatası: `{hata_detayi}`"

            kod_bloklari = re.findall(r"```(?:python|html|javascript|js|text|markdown)?\n(.*?)```", tam_cevap, flags=re.DOTALL)
            if kod_bloklari:
                en_uzun_blok = max(kod_bloklari, key=len).strip()
                if len(en_uzun_blok) > 20:
                    st.session_state.studyo_icerik = en_uzun_blok
                    st.session_state.bekleyen_alan_idx = 3

            crm_eslesmeleri = re.findall(r"\[CRM:\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(\d+(?:\.\d+)?)\s*\|\s*(.*?)\s*\]", tam_cevap)
            fatura_eslesmeleri = re.findall(r"\[FATURA:\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(\d+(?:\.\d+)?)(?:\s*\|\s*(\d+(?:\.\d+)?))?\s*\]", tam_cevap)
            butce_eslesmeleri = re.findall(r"\[BUTCE:\s*(Gelir|Gider)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(\d+(?:\.\d+)?)\s*\]", tam_cevap, flags=re.IGNORECASE)
            animsatici_eslesmeleri = re.findall(r"\[ANIMSATICI:\s*(.*?)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*(\d{2}:\d{2})(?:\s*\|\s*(.*?))?\s*\]", tam_cevap)
            harita_eslesme = re.search(r"\[HARITA:\s*(.*?)\s*\]", tam_cevap)
            hafiza_eslesmeleri = re.findall(r"\[HAFIZA:\s*(.*?)\s*\|\s*(.*?)\s*\]", tam_cevap)

            son_metin = re.sub(r"\[(CRM|FATURA|HAFIZA|PORTFOY|ANIMSATICI|KELIME|HARITA|NOT|BUTCE):.*?\]", "", tam_cevap).strip()
            if not son_metin:
                son_metin = "🛡️ İçerik güvenlik politikası gereği filtrelendi."

            if kod_bloklari and len(max(kod_bloklari, key=len).strip()) > 20:
                son_metin += "\n\n💻 **Stüdyoya Aktarıldı / Loaded into Studio.**"

            for c_sirk, c_yet, c_em, c_tut, c_as in crm_eslesmeleri:
                crm_ekle_sql(aktif_user, c_sirk, c_yet, c_em, float(c_tut), c_as.strip() or "Lead")
                st.session_state.bekleyen_alan_idx = 1
                son_metin += f"\n\n🤝 **CRM:** **{c_sirk}** — `${float(c_tut):,.0f}` *({c_as})*"

            for f_mus, f_acik, f_tut, f_vrg in fatura_eslesmeleri:
                inv_no = f"INV-{random.randint(1000,9999)}"
                vrg_f = float(f_vrg) if f_vrg else 0.0
                fatura_kaydet_sql(aktif_user, inv_no, f_mus, f_acik, float(f_tut), vrg_f)
                pdf_b, pdf_n, pdf_m = fatura_pdf_uret(sirket_adi, f_mus, "", inv_no, f_acik, float(f_tut), vrg_f, "$", "INVOICE", footer_text)
                st.session_state.son_fatura_pdf = (pdf_b, pdf_n, pdf_m)
                st.session_state.bekleyen_alan_idx = 2
                son_metin += f"\n\n📄 **Invoice ({inv_no}):** **{f_mus}** — `${float(f_tut):,.2f}`"

            for b_t, b_k, b_a, b_tut in butce_eslesmeleri:
                tur_norm = "Gelir" if b_t.lower() == "gelir" else "Gider"
                if butce_ekle_sql(aktif_user, tur_norm, b_k, b_a, float(b_tut)):
                    son_metin += f"\n\n💰 **Budget ({tur_norm}):** {b_a} — **{float(b_tut):,.0f}**"

            for a_bas, a_tar, a_saat, a_onc in animsatici_eslesmeleri:
                if animsatici_ekle_sql(aktif_user, a_bas, a_tar, a_saat, a_onc or "Normal"):
                    son_metin += f"\n\n📅 **Calendar:** **{a_bas}** (`{a_tar}` {a_saat})"

            if harita_eslesme or konum_istegi:
                h_sorgu = harita_eslesme.group(1).strip() if harita_eslesme else (soru.strip() if soru else "Austin")
                st.session_state.son_harita_sorgusu = h_sorgu
                m_ar, m_yl, _ = google_maps_linkleri_olustur(h_sorgu)
                son_metin += f"\n\n🗺️ **Maps ({html.escape(h_sorgu)}):** [📍 Open]({m_ar}) | [🧭 Directions]({m_yl})"

            for h_kat, h_bilgi in hafiza_eslesmeleri:
                if hafiza_ekle_sql(aktif_user, h_kat, h_bilgi):
                    son_metin += f"\n\n🧠 **Saved:** {h_bilgi}"

            if basarili and (canli_arama_aktif or konum_istegi) and kaynak_linkleri and soru and not kod_bloklari:
                son_metin += f"\n\n**🌐 Sources:**<ul>{''.join(kaynak_linkleri)}</ul>"

            cevap_alani.markdown(son_metin, unsafe_allow_html=True)

            if basarili and sesli_yanit_aktif:
                ses_mp3 = metni_sese_cevir(son_metin, dil="en" if en_ui else "tr")
                if ses_mp3:
                    st.session_state.son_ses_verisi = ses_mp3

        mesaj_kaydet_sql(aktif_oda_id, aktif_user, "assistant", son_metin)
        st.rerun()