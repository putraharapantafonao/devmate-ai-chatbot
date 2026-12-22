import os
import time
from datetime import date

import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
st.set_page_config(page_title="DevMate AI", page_icon=":material/terminal:", initial_sidebar_state="expanded")

MODEL = {"Cepat": "gemini-3.5-flash-lite", "Pintar": "gemini-3.8-flash"}

# nama mode: (ikon, instruksi untuk AI, judul, contoh pertanyaan)
MODE = {
    "Chat umum": (":material/chat:", "Jawab pertanyaan pemrograman secara praktis.", "Mau bangun apa hari ini?",
                  ["Desain REST API yang baik itu seperti apa?", "Struktur folder Flutter untuk proyek menengah?"]),
    "Debug error": (":material/bug_report:", "Cari akar masalah, jelaskan penyebabnya, beri kode perbaikan.", "Tempel error-nya di sini.",
                    ["Cara melacak error 500 di Laravel?", "Kenapa muncul 'null check operator' di Flutter?"]),
    "Review kode": (":material/rule:", "Review kode: bug, keamanan, performa, keterbacaan. Urutkan dari yang paling penting.", "Kirim kodenya, saya review.",
                    ["Apa checklist review untuk controller Laravel?", "Celah keamanan umum di PHP?"]),
    "Jelaskan kode": (":material/school:", "Jelaskan kode atau konsep dengan bahasa sederhana dan contoh kecil.", "Bagian mana yang membingungkan?",
                      ["Jelaskan async/await di JavaScript", "Apa itu dependency injection?"]),
    "Buat dokumentasi": (":material/description:", "Tulis dokumentasi Markdown yang siap dipakai.", "Dokumentasi tanpa pusing.",
                         ["Buatkan template README proyek", "Format dokumentasi endpoint API?"]),
}

st.markdown("""
<style>
.block-container { max-width: 800px; padding-top: 3.5rem; }
.st-key-contoh button { min-height: 4.5rem; background: #182438; }
.st-key-contoh button:hover { border-color: #F5B547; }
[data-testid="stChatMessage"] { padding: 1rem 1.1rem; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) { background: #182438; }
</style>
""", unsafe_allow_html=True)

# Batas pemakaian supaya kuota API tidak habis
PER_MENIT, PER_SESI, PER_HARI, MAKS_KARAKTER = 5, 30, 200, 20000


@st.cache_resource
def pemakaian_harian():  # dipakai bersama oleh semua pengunjung
    return {"tanggal": date.today(), "jumlah": 0}


def cek_batas():
    harian = pemakaian_harian()
    if harian["tanggal"] != date.today():
        harian.update(tanggal=date.today(), jumlah=0)
    if harian["jumlah"] >= PER_HARI:
        return "Kuota harian aplikasi sudah habis. Coba lagi besok."
    waktu = st.session_state.get("waktu", [])
    if len(waktu) >= PER_SESI:
        return "Batas pertanyaan untuk sesi ini sudah tercapai."
    if sum(time.time() - t < 60 for t in waktu) >= PER_MENIT:
        return "Terlalu cepat. Tunggu sekitar satu menit."


def ulang_jawaban():
    if not cek_batas():
        chat = state.chats[state.aktif]
        chat.pop()
        state.contoh = chat.pop()["content"]


state = st.session_state
state.setdefault("waktu", [])
state.setdefault("chats", [[]])
state.setdefault("aktif", 0)


def chat_baru():
    if state.chats[-1]:
        state.chats.append([])
    state.aktif = len(state.chats) - 1


def buka_chat(i):
    state.aktif = i


def pilih_contoh(teks):
    state.contoh = teks


with st.sidebar:
    st.header("DevMate AI")
    st.button("Percakapan baru", icon=":material/add:", type="primary", width="stretch", on_click=chat_baru)
    mode = st.radio("Mode", list(MODE), format_func=lambda m: f"{MODE[m][0]} {m}")
    model = MODEL[st.selectbox("Model", list(MODEL))]
    st.caption(model)

    st.subheader("Riwayat")
    for i in reversed(range(len(state.chats))):
        if state.chats[i]:
            judul = state.chats[i][0]["content"].split("\n")[0][:32]
            st.button(judul, key=f"chat{i}", width="stretch", on_click=buka_chat, args=(i,),
                      type="secondary" if i == state.aktif else "tertiary")

    wadah_unduh = st.empty()

if not (os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")):
    st.error("GOOGLE_API_KEY belum diisi. Tambahkan di file .env (lokal) atau Secrets (Streamlit Cloud).", icon=":material/key:")
    st.stop()

pesan = state.chats[state.aktif]
kiriman = st.chat_input("Tulis pertanyaan atau lampirkan file kode", accept_file=True,
                        file_type=["py", "php", "js", "ts", "dart", "kt", "java", "html", "css", "json", "sql", "txt", "md", "log"])
teks = state.pop("contoh", None)
if kiriman:
    teks = kiriman.text or "Tolong periksa file ini."
    for f in kiriman.files:
        isi = f.getvalue().decode("utf-8", errors="replace")[:20000]
        teks += f"\n\n**{f.name}**\n~~~~\n{isi}\n~~~~"

ikon, instruksi, judul, contoh = MODE[mode]
if not pesan and not teks:
    st.title(judul)
    st.caption(f"Mode {mode.lower()}. Pilih contoh atau tulis pertanyaanmu sendiri.")
    with st.container(key="contoh"):
        for kolom, c in zip(st.columns(2), contoh):
            kolom.button(c, width="stretch", on_click=pilih_contoh, args=(c,))

AVATAR = {"user": ":material/person:", "assistant": ":material/terminal:"}
for m in pesan:
    with st.chat_message(m["role"], avatar=AVATAR[m["role"]]):
        st.markdown(m["content"])

if teks and (alasan := cek_batas() or (len(teks) > MAKS_KARAKTER and "Pesan terlalu panjang. Kirim bagian yang penting saja.")):
    st.warning(alasan, icon=":material/hourglass_top:")
elif teks:
    state.waktu.append(time.time())
    pemakaian_harian()["jumlah"] += 1
    riwayat = "".join(f"{m['role']}: {m['content']}\n" for m in pesan[-10:])
    pesan.append({"role": "user", "content": teks})
    with st.chat_message("user", avatar=AVATAR["user"]):
        st.markdown(teks)

    prompt = (
        "Kamu DevMate AI, developer senior full-stack dan mobile. Gaya profesional, santai, langsung ke inti, "
        f"pakai Markdown dan contoh kode modern.\nTugas saat ini: {instruksi}\n\n"
        f"Riwayat:\n{riwayat}\nPertanyaan: {teks}\nJawaban:"
    )
    with st.chat_message("assistant", avatar=AVATAR["assistant"]):
        try:
            llm = ChatGoogleGenerativeAI(model=model, max_output_tokens=4096)
            jawaban = st.write_stream(potongan.text for potongan in llm.stream(prompt))
            pesan.append({"role": "assistant", "content": jawaban})
            st.rerun()
        except Exception as e:
            print(f"Gemini error: {e}")  # detail hanya di log server
            sibuk = "429" in str(e) or "503" in str(e)
            st.error("Server AI sedang sibuk. Coba lagi sebentar." if sibuk else "Gagal mendapat jawaban. Coba lagi.",
                     icon=":material/error:")

if pesan and pesan[-1]["role"] == "assistant":
    st.button("Buat ulang jawaban", icon=":material/refresh:", type="tertiary", on_click=ulang_jawaban)

if pesan:
    wadah_unduh.download_button("Unduh chat ini", "\n\n".join(f"## {m['role']}\n{m['content']}" for m in pesan),
                                file_name="devmate-chat.md", icon=":material/download:", width="stretch")
