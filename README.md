# DevMate AI

Asisten coding berbasis AI untuk membantu developer melakukan debugging, review kode, memahami kode, dan menulis dokumentasi.

**Demo:** https://devmate-ai-chatbot.streamlit.app/

Proyek ini dibuat sebagai Final Project program **Maju Bareng AI**.

![Tampilan DevMate AI](screenshot.png)

## Fitur

- **5 mode kerja:** Chat umum, Debug error, Review kode, Jelaskan kode, dan Buat dokumentasi.
- **Pilihan model:** Cepat (`gemini-3.5-flash-lite`) atau Pintar (`gemini-3.8-flash`).
- **Lampiran file kode** hingga 1 MB (20.000 karakter pertama dibaca).
- **Jawaban streaming** dan tombol buat ulang jawaban.
- **Riwayat percakapan** selama sesi browser, bisa diunduh sebagai Markdown.
- **Batas pemakaian:** 5 pertanyaan per menit, 30 per sesi, dan 200 per hari untuk semua pengguna.

## Teknologi

Python, Streamlit, LangChain, dan Google Gemini API.

## Menjalankan secara lokal

Butuh Python 3.12 (3.13 dan 3.14 juga dipilih oleh `jalankan.bat`) dan API key dari [Google AI Studio](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/putraharapantafonao/devmate-ai-chatbot.git
cd devmate-ai-chatbot
```

Buat file `.env` di folder proyek:

```env
GOOGLE_API_KEY=isi_api_key_kamu
```

**Windows:** klik dua kali `jalankan.bat`.

**Mac/Linux:**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud

1. Buat app baru dari repo ini dengan file utama `app.py` dan Python 3.12.
2. Isi **Secrets**:
   ```toml
   GOOGLE_API_KEY = "isi_api_key_kamu"
   ```

## Struktur proyek

```
app.py                   Aplikasi utama
.streamlit/config.toml   Tema dan batas ukuran unggahan
requirements.txt         Dependensi
jalankan.bat             Menjalankan aplikasi di Windows
```

## Catatan privasi

Pertanyaan dan file yang dikirim diteruskan ke Google Gemini. Jangan memasukkan password, API key, atau data rahasia.
