import streamlit as st
import math
import random
import statistics
import time
import streamlit.components.v1 as components
from datetime import datetime, date, timedelta

import tools_extra as tx
import storage as db
import upgrade_pages as up
from fx import (
    inject_fx, page_title, section_title, render_hero, render_marquee,
    render_tools, render_footer, set_descriptions,
)

# ==========================================================
# FAIRUS ULTIMATE SUITE
# Created by Fairus | Educational multifunction toolkit
# ==========================================================

st.set_page_config(
    page_title="FAIRUS ULTIMATE SUITE",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------- STYLE & ANIMASI (lihat fx.py) ----------
inject_fx()

# ---------- SESSION STATE & SQLITE ----------
db.init_db()
saved_state = db.load_state()
defaults = {
    "points": 0,
    "quiz_done": 0,
    "history": [],
    "notes": [],
    "tasks": [],
    "quiz_questions": None,
    "quiz_index": 0,
    "quiz_score": 0,
    "quiz_active": False,
    "quiz_answered": False,
    "quiz_question_started": 0.0, "quiz_time_limit": 30,
    "quiz_combo": 0, "quiz_best_combo": 0,
    "favorites": [], "recent": [], "flashcards": [], "achievements": [],
    "settings": {"theme": "Terang", "sound": "Soft", "volume": 35},
    "daily_streak": 0, "last_study_date": "", "quiz_best": 0,
    "chat_history": [],
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = saved_state.get(key, value)

def persist_state():
    db.save_state({key: st.session_state.get(key, defaults[key]) for key in defaults})

def log_activity(message):
    st.session_state.history.insert(
        0, f"{datetime.now().strftime('%d-%m-%Y %H:%M')} — {message}"
    )
    st.session_state.history = st.session_state.history[:100]
    persist_state()

def show_result(label, value):
    st.metric(label, value)

def safe_float(label, key, min_value=None, value=0.0):
    return st.number_input(label, min_value=min_value, value=float(value), key=key)

def fmt(value, decimals=4):
    if isinstance(value, (int, float)):
        return f"{value:,.{decimals}f}".rstrip("0").rstrip(".")
    return str(value)

# ---------- QUIZ DATA: 20 QUESTIONS ----------
QUIZ = [
    ("Berapakah 12 × 12?", ["124", "144", "132", "154"], 1),
    ("Ibu kota Indonesia adalah ...", ["Bandung", "Jakarta", "Surabaya", "Medan"], 1),
    ("Planet terdekat dari Matahari adalah ...", ["Mars", "Venus", "Merkurius", "Bumi"], 2),
    ("Hasil 100 ÷ 4 adalah ...", ["20", "25", "30", "40"], 1),
    ("Bahasa yang digunakan untuk membuat aplikasi ini adalah ...", ["Java", "Python", "HTML", "CSS"], 1),
    ("Organ yang memompa darah adalah ...", ["Paru-paru", "Jantung", "Hati", "Ginjal"], 1),
    ("Berapakah 15²?", ["200", "215", "225", "250"], 2),
    ("Rumus kimia air adalah ...", ["CO₂", "O₂", "H₂O", "NaCl"], 2),
    ("Benua terbesar di dunia adalah ...", ["Afrika", "Asia", "Eropa", "Australia"], 1),
    ("50% dari 200 adalah ...", ["50", "75", "100", "150"], 2),
    ("Pencipta bahasa Python adalah ...", ["Guido van Rossum", "Bill Gates", "Ada Lovelace", "Dennis Ritchie"], 0),
    ("Segitiga memiliki ... sisi.", ["2", "3", "4", "5"], 1),
    ("Satuan arus listrik adalah ...", ["Volt", "Watt", "Ampere", "Ohm"], 2),
    ("Mata uang Jepang adalah ...", ["Won", "Yuan", "Yen", "Ringgit"], 2),
    ("Hasil 9 × 9 adalah ...", ["72", "81", "91", "99"], 1),
    ("Planet terbesar di tata surya adalah ...", ["Bumi", "Mars", "Jupiter", "Saturnus"], 2),
    ("Alat untuk mengukur suhu adalah ...", ["Barometer", "Termometer", "Penggaris", "Kompas"], 1),
    ("1 kilometer sama dengan ... meter.", ["100", "1.000", "10", "10.000"], 1),
    ("Kepanjangan CPU adalah ...", ["Central Processing Unit", "Computer Power Unit", "Central Program User", "Control Personal Unit"], 0),
    ("Hasil 2⁵ adalah ...", ["16", "24", "32", "64"], 2),
]

# ---------- DAFTAR TOOLS (dipakai kartu di Beranda) ----------
HOME = "🏠 Dashboard"
TOOLS = [
    # (nama halaman, deskripsi singkat, kategori)
    ("🧮 Matematika", "Operasi dasar, pangkat, persen, FPB/KPK, pecahan.", "Matematika"),
    ("🔬 Kalkulator Ilmiah", "Ketik rumus bebas: sin, log, akar, faktorial.", "Matematika"),
    ("🧩 Persamaan & Sistem", "Linear, polinomial, dan sistem 2–3 variabel.", "Matematika"),
    ("🔢 Matriks", "Jumlah, kali, determinan, invers, transpos.", "Matematika"),
    ("📉 Kalkulus & Grafik", "Turunan, integral, limit, dan grafik fungsi.", "Matematika"),
    ("🎲 Peluang", "Permutasi, kombinasi, dan distribusi binomial.", "Matematika"),
    ("🔍 Teori Bilangan", "Prima, faktor, Fibonacci, FPB dan KPK.", "Matematika"),
    ("📐 Geometri 2D", "Luas dan keliling bangun datar.", "Matematika"),
    ("🧊 Geometri 3D", "Volume dan luas permukaan bangun ruang.", "Matematika"),
    ("📊 Aljabar & Statistik", "Persamaan kuadrat, mean, median, modus.", "Matematika"),
    ("📈 Trigonometri", "Sin, cos, tan, dan teorema Pythagoras.", "Matematika"),
    ("💰 Keuangan", "Diskon, pajak, tabungan, bunga, anggaran.", "Keuangan"),
    ("🧾 Bagi Tagihan", "Patungan makan bareng, lengkap pajak dan servis.", "Keuangan"),
    ("🌍 Mata Uang", "Konversi berbagai mata uang.", "Keuangan"),
    ("🧠 Kuis & Poin", "20 soal, sistem poin, dan level.", "Belajar"),
    ("🎓 Hitung IPK", "Hitung IPS dan IPK dari tabel nilai.", "Belajar"),
    ("📏 Konversi Satuan", "Panjang, massa, suhu, dan lainnya.", "Utilitas"),
    ("💻 Sistem Bilangan", "Biner, oktal, desimal, heksadesimal.", "Utilitas"),
    ("🔐 Pembuat Password", "Password acak yang kuat dan aman.", "Utilitas"),
    ("🎡 Pengacak", "Koin, dadu, undi nama, bagi tim, angka acak.", "Utilitas"),
    ("🔤 Alat Teks", "Hitung kata, ubah huruf, rapikan baris.", "Utilitas"),
    ("🍅 Timer Fokus", "Timer Pomodoro dengan cincin dan bunyi.", "Utilitas"),
    ("📝 Produktivitas", "Daftar tugas dan catatan cepat.", "Utilitas"),
    ("📅 Tanggal & Waktu", "Jam, tanggal, dan selisih hari.", "Utilitas"),
    ("📜 Riwayat", "Catatan perhitungan selama sesi.", "Lainnya"),
    ("👤 Tentang", "Info aplikasi dan pembuatnya.", "Lainnya"),
    ("🤖 FAIRUS AI", "Asisten belajar lokal tanpa API key.", "Belajar"),
    ("🗂️ Flashcards", "Buat dan pelajari kartu hafalan sendiri.", "Belajar"),
    ("🏆 Achievement Center", "Badge, pencapaian, dan streak belajar.", "Belajar"),
    ("📊 Analytics", "Pantau poin dan aktivitas aplikasi.", "Lainnya"),
    ("💳 Cicilan & Bunga", "Simulasi cicilan dan grafik bunga majemuk.", "Keuangan"),
    ("⚙️ Pengaturan", "Tema, paket suara, dan volume preferensi.", "Lainnya"),
    ("💾 Backup Center", "Ekspor dan pulihkan data aplikasi.", "Lainnya"),
]
CATEGORIES = ["Semua", "Matematika", "Keuangan", "Belajar", "Utilitas", "Lainnya"]
set_descriptions({name.split(" ", 1)[0]: desc for name, desc, _ in TOOLS})

if "page" not in st.session_state:
    st.session_state.page = HOME
page = st.session_state.page

# Streak bertambah maksimal sekali per hari saat pengguna membuka tool.
if page != HOME:
    today = date.today().isoformat()
    previous = st.session_state.get("last_study_date", "")
    if previous != today:
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        st.session_state.daily_streak = (int(st.session_state.get("daily_streak", 0)) + 1) if previous == yesterday else 1
        st.session_state.last_study_date = today

# Lapisan tema tambahan; stylesheet asli fx.py tetap dipertahankan.
_theme = st.session_state.get("settings", {}).get("theme", "Terang")
if _theme == "Gelap":
    st.markdown("<style>.stApp{background:#101827!important;color:#edf2ff!important}.stApp [data-testid=stMarkdownContainer] :is(p,li,strong,h1,h2,h3),.stApp label{color:#edf2ff!important}.stApp [data-testid=stMetric],.stApp [data-testid=stExpander]{background:#1b2940!important;color:#edf2ff!important}.stApp [data-testid=stMetricValue]{color:#fff!important}</style>",unsafe_allow_html=True)
elif _theme == "Blueprint":
    st.markdown("<style>.stApp{background-color:#102b52!important;background-image:linear-gradient(#ffffff18 1px,transparent 1px),linear-gradient(90deg,#ffffff18 1px,transparent 1px)!important;background-size:24px 24px!important}.stApp [data-testid=stMarkdownContainer] :is(p,li,strong,h1,h2,h3),.stApp label{color:#f2f7ff!important}</style>",unsafe_allow_html=True)
elif _theme == "Dotted":
    st.markdown("<style>.stApp{background-image:radial-gradient(#2447f533 1.2px,transparent 1.2px)!important;background-size:18px 18px!important}</style>",unsafe_allow_html=True)

if page != HOME and st.session_state.get("_last_recent_page") != page:
    recent = st.session_state.get("recent", [])
    st.session_state.recent = ([page] + [x for x in recent if x != page])[:8]
    st.session_state._last_recent_page = page

# ---------- DASHBOARD ----------
if page == HOME:
    render_hero(
        "FAIRUS ULTIMATE SUITE",
        "One platform. Many useful tools. Built by Fairus.",
        ["menghitung", "belajar", "mengubah satuan", "fokus", "berlatih kuis"],
    )
    render_marquee([name for name, _, _ in TOOLS])

    c1, c2, c3 = st.columns(3)
    c1.metric("⭐ Total Poin", st.session_state.points)
    c2.metric("🧠 Kuis Diselesaikan", st.session_state.quiz_done)
    c3.metric("📚 Aktivitas Tercatat", len(st.session_state.history))

    with st.expander("⭐ Favorit & 🕘 Terakhir digunakan", expanded=True):
        favorites = st.session_state.get("favorites", [])
        recent = st.session_state.get("recent", [])
        if favorites:
            st.caption("Favorit")
            fav_cols = st.columns(min(3, len(favorites)))
            for i, item in enumerate(favorites):
                with fav_cols[i % len(fav_cols)]:
                    if st.button(item, key=f"fav_open_{i}", use_container_width=True):
                        st.session_state.page = item; persist_state(); st.rerun()
        else:
            st.caption("Belum ada favorit. Tambahkan melalui pilihan di bawah.")
        if recent: st.caption("Terakhir digunakan: " + " · ".join(recent[:5]))
        tool_names = [x[0] for x in TOOLS]
        selected_fav = st.selectbox("Kelola favorit", tool_names, key="favorite_picker")
        f1, f2 = st.columns(2)
        with f1:
            if st.button("☆ Tambah favorit", use_container_width=True):
                if selected_fav not in favorites: favorites.append(selected_fav)
                st.session_state.favorites = favorites[:12]; persist_state(); st.rerun()
        with f2:
            if st.button("Hapus dari favorit", use_container_width=True):
                st.session_state.favorites = [x for x in favorites if x != selected_fav]
                persist_state(); st.rerun()

    section_title("Pilih tool")
    query = st.text_input(
        "Cari tool", key="tool_q", label_visibility="collapsed",
        placeholder="Cari tool: matriks, password, IPK, kuis...",
    )
    cat = "Semua"
    if hasattr(st, "pills"):
        cat = st.pills("Kategori", CATEGORIES, default="Semua", key="tool_cat",
                       label_visibility="collapsed") or "Semua"
    q = query.strip().lower()
    shown = [
        (i, name, desc) for i, (name, desc, c) in enumerate(TOOLS)
        if (cat == "Semua" or c == cat) and (not q or q in f"{name} {desc}".lower())
    ]
    if shown:
        render_tools(shown)
    else:
        st.info("Tidak ada tool yang cocok. Coba kata kunci lain.")
    render_footer()

# ---------- MATHEMATICS ----------
elif page == "🧮 Matematika":
    page_title("🧮 Kalkulator Matematika")
    mode = st.selectbox("Pilih jenis perhitungan", [
        "Operasi dasar", "Pangkat dan akar", "Persentase",
        "FPB dan KPK", "Faktorial", "Pecahan sederhana"
    ])

    if mode == "Operasi dasar":
        a = st.number_input("Angka pertama", value=12.0, key="math_a")
        b = st.number_input("Angka kedua", value=4.0, key="math_b")
        op = st.selectbox("Operasi", ["Penjumlahan (+)", "Pengurangan (-)", "Perkalian (×)", "Pembagian (÷)", "Modulus (%)"])
        if st.button("Hitung", key="basic_calc"):
            if op.startswith("Penjumlahan"):
                result = a + b
            elif op.startswith("Pengurangan"):
                result = a - b
            elif op.startswith("Perkalian"):
                result = a * b
            elif op.startswith("Pembagian"):
                result = None if b == 0 else a / b
            else:
                result = None if b == 0 else a % b
            if result is None:
                st.error("Bilangan kedua tidak boleh nol untuk operasi ini.")
            else:
                st.success(f"Hasil: **{fmt(result)}**")
                log_activity(f"Matematika: {fmt(a)} {op} {fmt(b)} = {fmt(result)}")

    elif mode == "Pangkat dan akar":
        x = st.number_input("Bilangan", value=9.0, key="power_x")
        n = st.number_input("Pangkat", value=2, step=1, key="power_n")
        if st.button("Hitung pangkat dan akar"):
            st.write(f"**Pangkat:** {fmt(x)}^{int(n)} = {fmt(x ** int(n))}")
            if x >= 0:
                st.write(f"**Akar kuadrat:** √{fmt(x)} = {fmt(math.sqrt(x))}")
            else:
                st.info("Akar kuadrat real tidak tersedia untuk bilangan negatif.")

    elif mode == "Persentase":
        x = st.number_input("Nilai awal", value=250.0, key="pct_x")
        p = st.number_input("Persentase (%)", value=15.0, key="pct_p")
        st.success(f"{p}% dari {fmt(x)} = **{fmt(x*p/100)}**")

    elif mode == "FPB dan KPK":
        a = st.number_input("Bilangan bulat pertama", min_value=1, value=24, step=1, key="fpb_a")
        b = st.number_input("Bilangan bulat kedua", min_value=1, value=36, step=1, key="fpb_b")
        st.write("**FPB:**", math.gcd(int(a), int(b)))
        st.write("**KPK:**", math.lcm(int(a), int(b)))

    elif mode == "Faktorial":
        n = st.number_input("Bilangan bulat (0–170)", min_value=0, max_value=170, value=5, step=1)
        st.success(f"{int(n)}! = {math.factorial(int(n))}")

    else:
        col1, col2 = st.columns(2)
        with col1:
            n1 = st.number_input("Pembilang pecahan 1", value=1, step=1)
            d1 = st.number_input("Penyebut pecahan 1", min_value=1, value=2, step=1)
        with col2:
            n2 = st.number_input("Pembilang pecahan 2", value=1, step=1)
            d2 = st.number_input("Penyebut pecahan 2", min_value=1, value=3, step=1)
        operation = st.selectbox("Operasi pecahan", ["+", "-", "×", "÷"])
        if operation == "+":
            num, den = int(n1)*int(d2)+int(n2)*int(d1), int(d1)*int(d2)
        elif operation == "-":
            num, den = int(n1)*int(d2)-int(n2)*int(d1), int(d1)*int(d2)
        elif operation == "×":
            num, den = int(n1)*int(n2), int(d1)*int(d2)
        else:
            num, den = int(n1)*int(d2), int(d1)*int(n2)
        if den == 0:
            st.error("Tidak bisa membagi dengan pecahan bernilai nol.")
        else:
            g = math.gcd(abs(num), abs(den))
            st.success(f"Hasil: **{num//g}/{den//g}**")

# ---------- GEOMETRY 2D ----------
elif page == "📐 Geometri 2D":
    page_title("📐 Kalkulator Geometri 2D")
    shape = st.selectbox("Pilih bangun datar", [
        "Persegi", "Persegi panjang", "Segitiga",
        "Lingkaran", "Jajar genjang", "Trapesium",
        "Belah ketupat", "Layang-layang"
    ])
    if shape == "Persegi":
        s = st.number_input("Panjang sisi", min_value=0.0, value=5.0)
        st.success(f"Luas = {fmt(s*s)} | Keliling = {fmt(4*s)}")
    elif shape == "Persegi panjang":
        p = st.number_input("Panjang", min_value=0.0, value=8.0)
        l = st.number_input("Lebar", min_value=0.0, value=4.0)
        st.success(f"Luas = {fmt(p*l)} | Keliling = {fmt(2*(p+l))}")
    elif shape == "Segitiga":
        a = st.number_input("Alas", min_value=0.0, value=8.0)
        t = st.number_input("Tinggi", min_value=0.0, value=5.0)
        st.success(f"Luas = {fmt(0.5*a*t)}")
        st.caption("Keliling membutuhkan panjang ketiga sisi.")
        x = st.number_input("Sisi 1", min_value=0.0, value=5.0)
        y = st.number_input("Sisi 2", min_value=0.0, value=6.0)
        z = st.number_input("Sisi 3", min_value=0.0, value=7.0)
        st.write("Keliling =", fmt(x+y+z))
    elif shape == "Lingkaran":
        r = st.number_input("Jari-jari", min_value=0.0, value=7.0)
        st.success(f"Luas = {fmt(math.pi*r*r)} | Keliling = {fmt(2*math.pi*r)}")
    elif shape == "Jajar genjang":
        a = st.number_input("Alas", min_value=0.0, value=8.0)
        t = st.number_input("Tinggi", min_value=0.0, value=4.0)
        sisi = st.number_input("Panjang sisi miring", min_value=0.0, value=5.0)
        st.success(f"Luas = {fmt(a*t)} | Keliling = {fmt(2*(a+sisi))}")
    elif shape == "Trapesium":
        a = st.number_input("Sisi sejajar atas", min_value=0.0, value=8.0)
        b = st.number_input("Sisi sejajar bawah", min_value=0.0, value=12.0)
        t = st.number_input("Tinggi", min_value=0.0, value=5.0)
        st.success(f"Luas = {fmt((a+b)*t/2)}")
    elif shape == "Belah ketupat":
        d1 = st.number_input("Diagonal 1", min_value=0.0, value=8.0)
        d2 = st.number_input("Diagonal 2", min_value=0.0, value=6.0)
        s = st.number_input("Panjang sisi", min_value=0.0, value=5.0)
        st.success(f"Luas = {fmt(d1*d2/2)} | Keliling = {fmt(4*s)}")
    else:
        d1 = st.number_input("Diagonal 1", min_value=0.0, value=8.0)
        d2 = st.number_input("Diagonal 2", min_value=0.0, value=6.0)
        a = st.number_input("Sisi pendek", min_value=0.0, value=5.0)
        b = st.number_input("Sisi panjang", min_value=0.0, value=7.0)
        st.success(f"Luas = {fmt(d1*d2/2)} | Keliling = {fmt(2*(a+b))}")

# ---------- GEOMETRY 3D ----------
elif page == "🧊 Geometri 3D":
    page_title("🧊 Kalkulator Bangun Ruang")
    shape = st.selectbox("Pilih bangun ruang", [
        "Kubus", "Balok", "Tabung", "Kerucut", "Bola",
        "Prisma segitiga", "Limas segiempat"
    ])
    if shape == "Kubus":
        s = st.number_input("Sisi", min_value=0.0, value=4.0)
        st.success(f"Volume = {fmt(s**3)} | Luas permukaan = {fmt(6*s*s)}")
    elif shape == "Balok":
        p = st.number_input("Panjang", min_value=0.0, value=6.0)
        l = st.number_input("Lebar", min_value=0.0, value=4.0)
        t = st.number_input("Tinggi", min_value=0.0, value=3.0)
        st.success(f"Volume = {fmt(p*l*t)} | Luas permukaan = {fmt(2*(p*l+p*t+l*t))}")
    elif shape == "Tabung":
        r = st.number_input("Jari-jari", min_value=0.0, value=3.0)
        t = st.number_input("Tinggi", min_value=0.0, value=8.0)
        st.success(f"Volume = {fmt(math.pi*r*r*t)} | Luas permukaan = {fmt(2*math.pi*r*(r+t))}")
    elif shape == "Kerucut":
        r = st.number_input("Jari-jari", min_value=0.0, value=3.0)
        t = st.number_input("Tinggi", min_value=0.0, value=4.0)
        s = math.sqrt(r*r+t*t)
        st.success(f"Volume = {fmt(math.pi*r*r*t/3)} | Luas permukaan = {fmt(math.pi*r*(r+s))}")
        st.caption(f"Garis pelukis = {fmt(s)}")
    elif shape == "Bola":
        r = st.number_input("Jari-jari", min_value=0.0, value=5.0)
        st.success(f"Volume = {fmt(4*math.pi*r**3/3)} | Luas permukaan = {fmt(4*math.pi*r*r)}")
    elif shape == "Prisma segitiga":
        a = st.number_input("Alas segitiga", min_value=0.0, value=4.0)
        h = st.number_input("Tinggi segitiga", min_value=0.0, value=3.0)
        panjang = st.number_input("Panjang prisma", min_value=0.0, value=8.0)
        st.success(f"Volume = {fmt(0.5*a*h*panjang)}")
        st.caption("Luas permukaan memerlukan keliling alas segitiga.")
    else:
        luas_alas = st.number_input("Luas alas", min_value=0.0, value=25.0)
        tinggi = st.number_input("Tinggi limas", min_value=0.0, value=6.0)
        st.success(f"Volume = {fmt(luas_alas*tinggi/3)}")
        st.caption("Luas permukaan memerlukan luas seluruh sisi tegak.")

# ---------- ALGEBRA & STATISTICS ----------
elif page == "📊 Aljabar & Statistik":
    page_title("📊 Aljabar dan Statistik")
    tab1, tab2 = st.tabs(["Persamaan Kuadrat", "Statistik Data"])
    with tab1:
        st.write("Bentuk persamaan: **ax² + bx + c = 0**")
        a = st.number_input("Koefisien a", value=1.0, key="qa")
        b = st.number_input("Koefisien b", value=-5.0, key="qb")
        c = st.number_input("Koefisien c", value=6.0, key="qc")
        if st.button("Cari akar persamaan"):
            if a == 0:
                st.error("Koefisien a tidak boleh nol.")
            else:
                d = b*b - 4*a*c
                st.write("Diskriminan (D) =", fmt(d))
                if d > 0:
                    x1 = (-b + math.sqrt(d))/(2*a)
                    x2 = (-b - math.sqrt(d))/(2*a)
                    st.success(f"x₁ = {fmt(x1)} dan x₂ = {fmt(x2)}")
                elif d == 0:
                    st.success(f"Akar kembar x = {fmt(-b/(2*a))}")
                else:
                    real = -b/(2*a)
                    imag = math.sqrt(-d)/(2*a)
                    st.info(f"Akar kompleks: {fmt(real)} ± {fmt(abs(imag))}i")
    with tab2:
        raw = st.text_input("Masukkan data dipisahkan koma", "70, 80, 80, 90, 100")
        try:
            data = [float(v.strip()) for v in raw.split(",") if v.strip()]
            if not data:
                raise ValueError
            st.metric("Mean (rata-rata)", fmt(statistics.mean(data)))
            st.metric("Median", fmt(statistics.median(data)))
            modes = statistics.multimode(data)
            st.metric("Modus", ", ".join(fmt(m) for m in modes))
            st.metric("Rentang", fmt(max(data)-min(data)))
            st.caption(f"Jumlah data: {len(data)}")
        except (ValueError, statistics.StatisticsError):
            st.error("Data tidak valid. Contoh: 70, 80, 90")

# ---------- TRIGONOMETRY ----------
elif page == "📈 Trigonometri":
    page_title("📈 Trigonometri")
    mode = st.radio("Pilih fitur", ["Sin, Cos, Tan", "Teorema Pythagoras"], horizontal=True)
    if mode == "Sin, Cos, Tan":
        angle = st.number_input("Sudut (derajat)", value=30.0)
        rad = math.radians(angle)
        st.write(f"**sin({fmt(angle)}°)** = {fmt(math.sin(rad))}")
        st.write(f"**cos({fmt(angle)}°)** = {fmt(math.cos(rad))}")
        if abs(math.cos(rad)) < 1e-12:
            st.warning("Tan tidak terdefinisi pada sudut ini.")
        else:
            st.write(f"**tan({fmt(angle)}°)** = {fmt(math.tan(rad))}")
    else:
        a = st.number_input("Sisi siku-siku a", min_value=0.0, value=3.0)
        b = st.number_input("Sisi siku-siku b", min_value=0.0, value=4.0)
        st.success(f"Sisi miring c = √(a²+b²) = **{fmt(math.hypot(a,b))}**")

# ---------- FINANCE ----------
elif page == "💰 Keuangan":
    page_title("💰 Kalkulator Keuangan")
    st.warning("Gunakan untuk simulasi dan pembelajaran. Hasil bukan nasihat keuangan.")
    mode = st.selectbox("Pilih kalkulator", [
        "Diskon", "Pajak", "Bunga sederhana", "Bunga majemuk",
        "Target tabungan", "Pembagian tagihan", "Anggaran bulanan",
        "Untung dan rugi"
    ])
    if mode == "Diskon":
        price = st.number_input("Harga awal (Rp)", min_value=0.0, value=150000.0)
        disc = st.number_input("Diskon (%)", min_value=0.0, max_value=100.0, value=20.0)
        st.success(f"Harga setelah diskon: **Rp {fmt(price*(1-disc/100))}**")
        st.write(f"Potongan: Rp {fmt(price*disc/100)}")
    elif mode == "Pajak":
        price = st.number_input("Harga sebelum pajak (Rp)", min_value=0.0, value=100000.0)
        tax = st.number_input("Pajak (%)", min_value=0.0, value=11.0)
        st.success(f"Total: **Rp {fmt(price*(1+tax/100))}**")
    elif mode == "Bunga sederhana":
        p = st.number_input("Modal awal", min_value=0.0, value=1000000.0)
        r = st.number_input("Bunga per tahun (%)", min_value=0.0, value=5.0)
        t = st.number_input("Waktu (tahun)", min_value=0.0, value=2.0)
        interest = p*r/100*t
        st.success(f"Bunga: Rp {fmt(interest)} | Total: Rp {fmt(p+interest)}")
    elif mode == "Bunga majemuk":
        p = st.number_input("Modal awal", min_value=0.0, value=1000000.0, key="cp")
        r = st.number_input("Bunga tahunan (%)", min_value=0.0, value=5.0, key="cr")
        t = st.number_input("Waktu (tahun)", min_value=0.0, value=3.0, key="ct")
        n = st.number_input("Penggandaan per tahun", min_value=1, value=12, step=1)
        total = p*(1+r/(100*n))**(n*t)
        st.success(f"Nilai simulasi akhir: Rp {fmt(total)}")
        st.write(f"Selisih dari modal: Rp {fmt(total-p)}")
    elif mode == "Target tabungan":
        target = st.number_input("Target tabungan (Rp)", min_value=0.0, value=5000000.0)
        current = st.number_input("Tabungan sekarang (Rp)", min_value=0.0, value=500000.0)
        monthly = st.number_input("Setoran per bulan (Rp)", min_value=0.0, value=300000.0)
        remaining = max(0, target-current)
        st.write(f"Kekurangan: **Rp {fmt(remaining)}**")
        if monthly > 0:
            st.success(f"Estimasi waktu: {math.ceil(remaining/monthly)} bulan")
        else:
            st.info("Isi setoran bulanan lebih dari nol untuk menghitung estimasi.")
    elif mode == "Pembagian tagihan":
        total = st.number_input("Total tagihan (Rp)", min_value=0.0, value=240000.0)
        people = st.number_input("Jumlah orang", min_value=1, value=4, step=1)
        st.success(f"Per orang: **Rp {fmt(total/people)}**")
    elif mode == "Anggaran bulanan":
        income = st.number_input("Pemasukan (Rp)", min_value=0.0, value=2000000.0)
        needs = st.number_input("Kebutuhan (Rp)", min_value=0.0, value=1000000.0)
        wants = st.number_input("Keinginan (Rp)", min_value=0.0, value=400000.0)
        savings = st.number_input("Tabungan (Rp)", min_value=0.0, value=400000.0)
        balance = income-needs-wants-savings
        st.metric("Sisa anggaran", f"Rp {fmt(balance)}")
        if balance < 0:
            st.error("Alokasi melebihi pemasukan.")
        else:
            st.success("Anggaran masih dalam batas pemasukan.")
    else:
        cost = st.number_input("Harga modal", min_value=0.0, value=50000.0)
        sell = st.number_input("Harga jual", min_value=0.0, value=65000.0)
        diff = sell-cost
        st.success(("Keuntungan" if diff >= 0 else "Kerugian") + f": Rp {fmt(abs(diff))}")

# ---------- CURRENCY ----------
elif page == "🌍 Mata Uang":
    page_title("🌍 Konverter Mata Uang")
    st.info("Kurs di bawah adalah angka contoh untuk latihan, bukan kurs real-time. Periksa kurs resmi sebelum transaksi.")
    # Approximate reference values: units per 1 USD. Editable in the app.
    rates = {
        "USD": 1.0, "IDR": 16600, "EUR": 0.92, "GBP": 0.77,
        "JPY": 156, "SGD": 1.30, "MYR": 4.20, "CNY": 7.20,
        "KRW": 1390, "SAR": 3.75, "AUD": 1.53, "CAD": 1.40,
        "INR": 84, "THB": 34, "PHP": 58, "CHF": 0.88
    }
    amount = st.number_input("Jumlah", min_value=0.0, value=100.0)
    col1, col2 = st.columns(2)
    with col1:
        source = st.selectbox("Dari", list(rates.keys()), index=0)
    with col2:
        target = st.selectbox("Ke", list(rates.keys()), index=1)
    converted = amount/rates[source]*rates[target]
    st.success(f"{fmt(amount)} {source} ≈ **{fmt(converted)} {target}**")
    with st.expander("Lihat angka referensi yang digunakan"):
        st.json(rates)

# ---------- UNIT CONVERTER ----------
elif page == "📏 Konversi Satuan":
    page_title("📏 Konversi Satuan")
    category = st.selectbox("Kategori", ["Panjang", "Massa", "Suhu", "Waktu", "Volume", "Luas"])
    units = {
        "Panjang": {"mm":0.001, "cm":0.01, "m":1, "km":1000, "inch":0.0254, "feet":0.3048, "mile":1609.344},
        "Massa": {"mg":0.000001, "g":0.001, "kg":1, "ton":1000, "lb":0.45359237},
        "Waktu": {"detik":1, "menit":60, "jam":3600, "hari":86400},
        "Volume": {"mL":0.001, "liter":1, "m³":1000, "galon AS":3.78541},
        "Luas": {"cm²":0.0001, "m²":1, "hektare":10000, "km²":1000000}
    }
    if category == "Suhu":
        val = st.number_input("Nilai suhu", value=25.0)
        from_u = st.selectbox("Dari", ["Celsius", "Fahrenheit", "Kelvin"])
        to_u = st.selectbox("Ke", ["Celsius", "Fahrenheit", "Kelvin"])
        if from_u == "Celsius":
            celsius = val
        elif from_u == "Fahrenheit":
            celsius = (val-32)*5/9
        else:
            celsius = val-273.15
        if to_u == "Celsius":
            result = celsius
        elif to_u == "Fahrenheit":
            result = celsius*9/5+32
        else:
            result = celsius+273.15
        st.success(f"Hasil: **{fmt(result)} {to_u}**")
    else:
        choices = list(units[category].keys())
        val = st.number_input("Nilai", min_value=0.0, value=1.0)
        c1, c2 = st.columns(2)
        with c1:
            from_u = st.selectbox("Dari", choices)
        with c2:
            to_u = st.selectbox("Ke", choices, index=min(1, len(choices)-1))
        result = val*units[category][from_u]/units[category][to_u]
        st.success(f"Hasil: **{fmt(result)} {to_u}**")

# ---------- NUMBER SYSTEM ----------
elif page == "💻 Sistem Bilangan":
    page_title("💻 Konverter Sistem Bilangan")
    mode = st.radio("Jenis input", ["Desimal", "Biner", "Oktal", "Heksadesimal"], horizontal=True)
    raw = st.text_input("Masukkan bilangan", "42")
    base_map = {"Desimal":10, "Biner":2, "Oktal":8, "Heksadesimal":16}
    try:
        number = int(raw.strip(), base_map[mode])
        st.success(f"Desimal: {number}")
        st.write(f"Biner: `{bin(number)[2:]}`")
        st.write(f"Oktal: `{oct(number)[2:]}`")
        st.write(f"Heksadesimal: `{hex(number)[2:].upper()}`")
    except ValueError:
        st.error("Bilangan tidak sesuai dengan basis yang dipilih.")

# ---------- QUIZ ----------
elif page == "🧠 Kuis & Poin":
    page_title("🧠 Knowledge Quiz")
    st.write("20 pertanyaan acak. Jawaban benar mendapatkan 10 poin.")
    st.metric("Total poin terkumpul", st.session_state.points)

    if not st.session_state.quiz_active:
        if st.button("🚀 Mulai kuis baru", type="primary"):
            st.session_state.quiz_questions = random.sample(QUIZ, len(QUIZ))
            st.session_state.quiz_index = 0
            st.session_state.quiz_score = 0
            st.session_state.quiz_active = True
            st.session_state.quiz_answered = False
            st.session_state.quiz_question_started = time.time()
            st.session_state.quiz_combo = 0
            st.rerun()
    else:
        idx = st.session_state.quiz_index
        questions = st.session_state.quiz_questions
        if idx < len(questions):
            question, options, correct = questions[idx]
            st.progress(idx/len(questions))
            st.subheader(f"Pertanyaan {idx+1} dari {len(questions)}")
            st.write(question)
            # Countdown visual di browser; server tetap memvalidasi batas waktu saat jawaban dikirim.
            started = float(st.session_state.get("quiz_question_started", 0) or time.time())
            remaining = max(0, int(st.session_state.quiz_time_limit - (time.time() - started)))
            components.html(f"""<div style='font:700 16px system-ui;padding:8px 12px;border-radius:12px;background:#e8edff;color:#15234b'>⏱️ Sisa waktu: <span id='fairus-count'>{remaining}</span> detik</div><script>(function(){{var n={remaining},e=document.getElementById('fairus-count');var t=setInterval(function(){{n=Math.max(0,n-1);if(e)e.textContent=n;if(n<=0)clearInterval(t);}},1000);}})();</script>""",height=48)
            st.caption(f"Combo jawaban benar: {st.session_state.quiz_combo} · Bonus combo maksimal +10 poin")
            choice = st.radio("Pilih jawaban", options, index=None, key=f"quiz_choice_{idx}")
            if st.button("Periksa jawaban", disabled=(choice is None), key=f"check_{idx}"):
                elapsed = time.time() - float(st.session_state.get("quiz_question_started", time.time()))
                if elapsed > st.session_state.quiz_time_limit:
                    st.session_state.quiz_combo = 0
                    st.error(f"Waktu habis! Jawaban yang benar: {options[correct]}")
                elif options.index(choice) == correct:
                    st.session_state.quiz_combo += 1
                    st.session_state.quiz_best_combo = max(st.session_state.quiz_best_combo, st.session_state.quiz_combo)
                    bonus = min(10, max(0, (st.session_state.quiz_combo - 1) * 2))
                    earned = 10 + bonus
                    st.session_state.quiz_score += earned
                    st.session_state.points += earned
                    st.success(f"Benar! +{earned} poin (bonus combo +{bonus}).")
                else:
                    st.session_state.quiz_combo = 0
                    st.error(f"Belum tepat. Jawaban: {options[correct]}")
                st.session_state.quiz_answered = True
                persist_state()
            if st.session_state.quiz_answered:
                if st.button("Pertanyaan berikutnya", key=f"next_{idx}"):
                    st.session_state.quiz_index += 1
                    st.session_state.quiz_answered = False
                    st.session_state.quiz_question_started = time.time()
                    st.rerun()
        else:
            st.balloons()
            st.success(f"Kuis selesai! Skor kamu: {st.session_state.quiz_score} poin")
            st.session_state.quiz_done += 1
            log_activity(f"Menyelesaikan kuis dengan skor {st.session_state.quiz_score}/200")
            st.session_state.quiz_active = False
            st.session_state.quiz_questions = None
            if st.button("Kembali ke awal kuis"):
                st.rerun()

    pts = st.session_state.points
    if pts >= 500:
        rank = "LEGEND 🏆"
    elif pts >= 300:
        rank = "MASTER 🥇"
    elif pts >= 150:
        rank = "EXPERT 🥈"
    elif pts >= 50:
        rank = "ADVANCED 🥉"
    else:
        rank = "BEGINNER 🌱"
    st.info(f"Level saat ini: **{rank}**")

# ---------- PRODUCTIVITY ----------
elif page == "📝 Produktivitas":
    page_title("📝 Produktivitas")
    tab1, tab2 = st.tabs(["Daftar Tugas", "Catatan"])
    with tab1:
        task = st.text_input("Tulis tugas baru", placeholder="Contoh: Belajar matematika")
        if st.button("Tambah tugas") and task.strip():
            st.session_state.tasks.append({"text": task.strip(), "done": False})
            persist_state()
            st.rerun()
        for i, item in enumerate(st.session_state.tasks):
            col1, col2 = st.columns([5,1])
            with col1:
                st.session_state.tasks[i]["done"] = st.checkbox(
                    item["text"], value=item["done"], key=f"task_{i}"
                )
            with col2:
                if st.button("Hapus", key=f"delete_task_{i}"):
                    st.session_state.tasks.pop(i)
                    persist_state()
                    st.rerun()
        st.caption("Daftar tugas disimpan dalam database lokal SQLite.")
    with tab2:
        note = st.text_area("Tulis catatan", placeholder="Ide, rumus, atau pengingat...")
        if st.button("Simpan catatan") and note.strip():
            st.session_state.notes.append({
                "time": datetime.now().strftime("%d-%m-%Y %H:%M"),
                "text": note.strip()
            })
            st.success("Catatan ditambahkan.")
        for item in reversed(st.session_state.notes):
            with st.expander(item["time"]):
                st.write(item["text"])

# ---------- DATE & TIME ----------
elif page == "📅 Tanggal & Waktu":
    page_title("📅 Tanggal & Waktu")
    now = datetime.now()
    st.metric("Waktu saat ini", now.strftime("%H:%M:%S"))
    st.metric("Tanggal", now.strftime("%d-%m-%Y"))
    st.write("Hari:", now.strftime("%A"))
    st.divider()
    st.subheader("Penghitung selisih tanggal")
    first = st.date_input("Tanggal awal", value=date.today())
    second = st.date_input("Tanggal akhir", value=date.today()+timedelta(days=30))
    st.success(f"Selisih: **{abs((second-first).days)} hari**")

# ---------- HISTORY ----------
elif page == "📜 Riwayat":
    page_title("📜 Riwayat Aktivitas")
    if not st.session_state.history:
        st.info("Belum ada aktivitas tercatat.")
    else:
        for item in st.session_state.history:
            st.write("•", item)
    if st.button("Hapus riwayat"):
        st.session_state.history = []
        persist_state()
        st.rerun()

# ---------- NEW LEARNING / DATA PAGES ----------
elif page == "🤖 FAIRUS AI":
    up.page_chatbot()
elif page == "🗂️ Flashcards":
    up.page_flashcards()
elif page == "🏆 Achievement Center":
    up.page_achievements()
elif page == "📊 Analytics":
    up.page_analytics()
elif page == "💳 Cicilan & Bunga":
    up.page_finance_plus()
elif page == "⚙️ Pengaturan":
    up.page_settings()
elif page == "💾 Backup Center":
    up.page_backup()

# ---------- ABOUT ----------
elif page == "👤 Tentang":
    page_title("👤 Tentang Aplikasi")
    st.markdown("""
    ## ⚡ FAIRUS ULTIMATE SUITE
    **Versi:** 4.0  
    **Pembuat:** Fairus  
    **Teknologi:** Python + Streamlit  
    **Tujuan:** Alat bantu belajar, perhitungan, dan produktivitas.

    Aplikasi ini dibuat sebagai proyek pembelajaran. Hasil perhitungan
    sebaiknya diperiksa kembali untuk kebutuhan penting.
    """)
    st.info("Privasi: aplikasi publik dapat dibuka orang lain. Jangan masukkan kata sandi, alamat, nomor identitas, atau informasi pribadi.")
    st.caption("© Fairus — Personal learning project")

# ---------- TOOLS TAMBAHAN (lihat tools_extra.py) ----------
elif page == "🔬 Kalkulator Ilmiah":
    tx.page_ilmiah()
elif page == "🧩 Persamaan & Sistem":
    tx.page_persamaan()
elif page == "🔢 Matriks":
    tx.page_matriks()
elif page == "📉 Kalkulus & Grafik":
    tx.page_kalkulus()
elif page == "🎲 Peluang":
    tx.page_peluang()
elif page == "🔍 Teori Bilangan":
    tx.page_bilangan()
elif page == "🎓 Hitung IPK":
    tx.page_ipk()
elif page == "🧾 Bagi Tagihan":
    tx.page_tagihan()
elif page == "🔐 Pembuat Password":
    tx.page_password()
elif page == "🎡 Pengacak":
    tx.page_acak()
elif page == "🔤 Alat Teks":
    tx.page_teks()
elif page == "🍅 Timer Fokus":
    tx.page_fokus()


# Simpan state setiap render agar perubahan lama ikut tersimpan.
persist_state()
