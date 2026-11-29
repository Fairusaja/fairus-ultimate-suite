FAIRUS ULTIMATE SUITE 4.0 — Upgrade Pack
Aplikasi multifungsi berbasis Python + Streamlit. Versi ini mempertahankan halaman inti sebelumnya dan menambahkan modul baru secara terpisah.

Buka Streamlit Community Cloud

✨ Fitur versi 4.0
Penyimpanan SQLite untuk poin, riwayat, catatan, tugas, favorit, pengaturan, flashcard, dan riwayat chat lokal.
Dashboard dengan favorit dan tool terakhir digunakan.
Kuis dengan countdown 30 detik per soal dan bonus combo jawaban benar.
FAIRUS AI lokal, berbasis aturan dan tidak memerlukan API key.
Flashcards, Achievement Center, dan Analytics.
Kalkulator cicilan dengan simulasi jadwal serta bunga majemuk dengan grafik.
Ekspor CSV serta backup dan pemulihan data JSON.
Pilihan tema Terang, Gelap, Blueprint, dan Dotted.
🚀 Menjalankan aplikasi
Di komputer
Install Python 3.10 atau lebih baru.

Ekstrak ZIP proyek ini.

Buka terminal pada folder proyek.

Jalankan perintah berikut:

pip install -r requirements.txt
streamlit run app.py
Aplikasi akan terbuka di browser melalui alamat lokal yang ditampilkan Streamlit.

☁️ Deploy ke Streamlit Community Cloud
Tautan langsung: https://share.streamlit.io/

Pastikan seluruh isi folder proyek sudah diunggah ke repository GitHub. Jangan hanya mengunggah app.py; file modul lainnya juga diperlukan.
Buka Streamlit Community Cloud lalu masuk menggunakan akun GitHub.
Pilih Create app atau New app.
Pilih repository proyek, branch yang digunakan (misalnya main), dan isi Main file path dengan app.py.
Tekan Deploy dan tunggu proses instalasi serta peluncuran selesai.
Setelah aplikasi aktif, Streamlit akan memberikan alamat berakhiran streamlit.app yang dapat dibagikan.
Penting: Letakkan app.py, fx.py, tools_extra.py, storage.py, chatbot_local.py, upgrade_pages.py, dan requirements.txt pada folder utama repository. Folder .streamlit beserta config.toml juga harus ikut diunggah.

📁 Struktur proyek
File/folder	Kegunaan
app.py	Dashboard, navigasi, dan halaman utama aplikasi.
fx.py	Stylesheet dan animasi asli yang dipertahankan.
tools_extra.py	Kumpulan tool tambahan dari versi sebelumnya.
storage.py	Penyimpanan SQLite dan fungsi backup/pemulihan.
chatbot_local.py	Mesin jawaban lokal berbasis aturan.
upgrade_pages.py	Halaman tambahan versi 4.0.
requirements.txt	Daftar library Python yang diperlukan.
.streamlit/config.toml	Konfigurasi tema bawaan Streamlit.
data/	Lokasi database aplikasi yang dibuat saat pertama dijalankan.
backups/	Folder untuk menyimpan backup lokal.
⚠️ Catatan dan batasan
Database SQLite berada di data/fairus.db. Pada hosting yang menghapus filesystem ketika restart atau redeploy, data lokal dapat hilang. Unduh dan simpan backup secara berkala. Untuk penyimpanan cloud jangka panjang atau banyak pengguna, gunakan database eksternal yang persisten.
Chatbot lokal bukan model AI generatif; jawabannya terbatas pada aturan dan topik yang tersedia.
Preferensi suara dapat disimpan, tetapi paket audio lengkap dan haptics Android belum dihubungkan.
Maskot reaktif dan onboarding interaktif penuh belum termasuk dalam versi ini.
Countdown kuis ditampilkan di browser; validasi waktu dilakukan ketika jawaban dikirim.
Kurs mata uang pada fitur lama merupakan angka contoh, bukan kurs real-time.
Jangan masukkan password, token, atau informasi pribadi. File backup JSON dapat berisi data aplikasi; simpan secara pribadi.
🛠️ Bantuan
Jika aplikasi gagal dijalankan, periksa pesan error pada terminal atau log Streamlit. Pastikan semua file proyek diunggah dan dependensi berhasil dipasang dari requirements.txt.
