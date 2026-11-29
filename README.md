FAIRUS ULTIMATE SUITE 4.0 — Upgrade Pack
Aplikasi multifungsi Python + Streamlit. Halaman inti versi sebelumnya dipertahankan dan modul tambahan dipisahkan.

Fitur tambahan
SQLite untuk poin, riwayat, catatan, tugas, favorit, pengaturan, flashcard, dan chat lokal.
Dashboard favorit dan tool terakhir digunakan.
Kuis dengan countdown 30 detik per soal dan bonus combo jawaban benar.
FAIRUS AI lokal berbasis aturan (tanpa API key; kemampuannya terbatas).
Flashcards, Achievement Center, Analytics.
Simulasi cicilan tetap, grafik bunga majemuk, ekspor CSV.
Backup dan pemulihan JSON.
Tema Terang, Gelap, Blueprint, dan Dotted.

Menjalankan

Gunakan Python 3.10 atau lebih baru.
pip install -r requirements.txt
streamlit run app.py

Deploy

Upload seluruh isi folder ke GitHub, lalu pilih app.py sebagai Main file path di Streamlit Community Cloud.

Struktur

app.py: dashboard dan halaman utama.
fx.py: stylesheet dan animasi asli (dipertahankan).
tools_extra.py: tool tambahan asli (dipertahankan).
storage.py: SQLite dan backup.
chatbot_local.py: mesin jawaban lokal berbasis aturan.
upgrade_pages.py: halaman baru versi 4.0.
.streamlit/config.toml: konfigurasi tema.
Catatan penting
SQLite disimpan di data/fairus.db. Hosting yang menghapus filesystem saat restart/redeploy dapat menghilangkan database; unduh backup berkala. Untuk data cloud jangka panjang atau multi-pengguna, gunakan database eksternal persisten. Chatbot bukan model generatif. Preferensi suara disimpan, tetapi semua paket audio/haptics belum dihubungkan. Maskot reaktif penuh dan onboarding interaktif belum termasuk. Countdown kuis berjalan di browser dan validasi waktunya dilakukan saat jawaban dikirim. Kurs mata uang di fitur lama tetap angka contoh, bukan kurs live.

Jangan masukkan password, token, atau informasi pribadi. Backup JSON berisi data aplikasi; simpan secara pribadi.
