"""Halaman tambahan FAIRUS ULTIMATE SUITE 4.0."""
import json
from datetime import datetime
import streamlit as st
import pandas as pd
import storage
from chatbot_local import reply
from fx import page_title

def page_chatbot():
    page_title("🤖 FAIRUS AI — Asisten Lokal")
    st.caption("Berjalan di dalam aplikasi. Pesan tidak dikirim ke API eksternal.")
    if "chat_history" not in st.session_state: st.session_state.chat_history=[]
    for item in st.session_state.chat_history[-30:]:
        with st.chat_message(item["role"]): st.markdown(item["content"])
    prompt=st.chat_input("Tanyakan rumus, matematika, atau Python dasar...")
    if prompt:
        st.session_state.chat_history.extend([{"role":"user","content":prompt},{"role":"assistant","content":reply(prompt)}])
        st.session_state.chat_history=st.session_state.chat_history[-60:]
        storage.save_state({"chat_history":st.session_state.chat_history}); st.rerun()
    if st.button("Hapus percakapan",key="clear_local_chat"):
        st.session_state.chat_history=[]; storage.save_state({"chat_history":[]}); st.rerun()
    st.info("Versi lokal berbasis aturan, bukan model AI generatif. Jangan masukkan informasi pribadi atau rahasia.")

def page_flashcards():
    page_title("🗂️ Flashcards")
    cards=st.session_state.get("flashcards",[])
    with st.form("new_flashcard",clear_on_submit=True):
        front=st.text_input("Sisi depan — pertanyaan/istilah")
        back=st.text_area("Sisi belakang — jawaban/penjelasan")
        submitted=st.form_submit_button("Tambah kartu")
    if submitted:
        if front.strip() and back.strip():
            cards.append({"front":front.strip(),"back":back.strip(),"created":datetime.now().isoformat(timespec="minutes")})
            st.session_state.flashcards=cards; storage.save_state({"flashcards":cards}); st.rerun()
        else: st.warning("Isi kedua sisi kartu.")
    if not cards: st.info("Belum ada kartu. Buat kartu pertamamu di atas."); return
    idx=st.selectbox("Pilih kartu",range(len(cards)),format_func=lambda i:f"Kartu {i+1}: {cards[i]['front'][:35]}")
    card=cards[idx]; key=f"flash_flip_{idx}"
    if key not in st.session_state: st.session_state[key]=False
    flipped=st.session_state[key]
    # Escape user content before inserting it into HTML.
    from html import escape
    face=escape(card['back'] if flipped else card['front'])
    st.markdown(f'<div style="padding:28px;border:2px solid #2447F5;border-radius:18px;background:linear-gradient(135deg,#eef2ff,#fff);min-height:150px;display:grid;place-items:center;text-align:center"><div><small>{"JAWABAN" if flipped else "PERTANYAAN"}</small><h2>{face}</h2></div></div>',unsafe_allow_html=True)
    c1,c2=st.columns(2)
    with c1:
        if st.button("🔄 Balik kartu",use_container_width=True): st.session_state[key]=not flipped; st.rerun()
    with c2:
        if st.button("🗑️ Hapus kartu",use_container_width=True):
            cards.pop(idx); st.session_state.flashcards=cards; storage.save_state({"flashcards":cards}); st.rerun()

def page_achievements():
    page_title("🏆 Achievement Center")
    pts=int(st.session_state.get("points",0)); done=int(st.session_state.get("quiz_done",0)); streak=int(st.session_state.get("daily_streak",0))
    items=[("🌱 Pemula","Kumpulkan 10 poin",pts>=10),("⚡ Konsisten","Kumpulkan 100 poin",pts>=100),("🥇 Master","Kumpulkan 500 poin",pts>=500),("🧠 Peserta","Selesaikan satu kuis",done>=1),("📚 Pembelajar","Selesaikan lima kuis",done>=5),("🔥 Tiga Hari","Belajar selama 3 hari berturut-turut",streak>=3)]
    a,b,c=st.columns(3); a.metric("Total poin",pts); b.metric("Kuis selesai",done); c.metric("Streak",f"{streak} hari")
    for title,desc,earned in items: st.write(("✅ " if earned else "🔒 ")+f"**{title}** — {desc}")

def page_analytics():
    page_title("📊 Personal Analytics")
    a,b,c,d=st.columns(4)
    a.metric("Poin",st.session_state.get("points",0)); b.metric("Kuis",st.session_state.get("quiz_done",0)); c.metric("Catatan",len(st.session_state.get("notes",[]))); d.metric("Tugas",len(st.session_state.get("tasks",[])))
    st.subheader("Aktivitas terbaru")
    hist=st.session_state.get("history",[])
    if hist: st.write("\n".join("- "+str(x) for x in hist[:15]))
    else: st.info("Aktivitas akan muncul setelah kamu menggunakan tool.")

def page_finance_plus():
    page_title("💳 Simulasi Cicilan & Bunga")
    st.warning("Simulasi edukasi, bukan penawaran pinjaman atau rekomendasi keuangan.")
    tab1,tab2=st.tabs(["Cicilan tetap","Bunga majemuk + grafik"])
    with tab1:
        principal=st.number_input("Pokok pinjaman (Rp)",min_value=0.0,value=5000000.0,step=100000.0,key="loan_p")
        annual=st.number_input("Bunga tahunan (%)",min_value=0.0,value=8.0,step=0.5,key="loan_r")
        months=st.number_input("Tenor (bulan)",min_value=1,max_value=600,value=12,step=1,key="loan_n")
        r=annual/1200; payment=principal/months if r==0 else principal*r/(1-(1+r)**(-months))
        total=payment*months; interest=total-principal
        st.metric("Estimasi cicilan per bulan",f"Rp {payment:,.0f}"); st.write(f"Total pembayaran: **Rp {total:,.0f}**"); st.write(f"Total bunga: **Rp {interest:,.0f}**")
        rows=[]; balance=principal
        for m in range(1,int(months)+1):
            charge=balance*r; paid=min(balance,payment-charge); balance=max(0,balance-paid)
            rows.append({"Bulan":m,"Cicilan":round(payment,2),"Pokok":round(paid,2),"Bunga":round(charge,2),"Sisa pokok":round(balance,2)})
        df=pd.DataFrame(rows); st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button("⬇️ Unduh jadwal cicilan CSV",df.to_csv(index=False).encode("utf-8-sig"),"jadwal_cicilan.csv","text/csv")
    with tab2:
        p=st.number_input("Modal awal (Rp)",min_value=0.0,value=1000000.0,key="compound_p")
        rate=st.number_input("Bunga per tahun (%)",min_value=0.0,value=5.0,key="compound_r")
        years=st.number_input("Lama (tahun)",min_value=1,max_value=50,value=10,key="compound_y")
        freq=st.selectbox("Frekuensi penggandaan",[1,2,4,12,365],index=3,format_func=lambda x:{1:"Tahunan",2:"Semesteran",4:"Kuartalan",12:"Bulanan",365:"Harian"}[x])
        data=[{"Tahun":y,"Nilai":p*(1+rate/(100*freq))**(freq*y)} for y in range(int(years)+1)]
        st.line_chart(pd.DataFrame(data).set_index("Tahun")); st.metric("Nilai akhir",f"Rp {data[-1]['Nilai']:,.0f}")
        st.download_button("⬇️ Unduh proyeksi CSV",pd.DataFrame(data).to_csv(index=False).encode("utf-8-sig"),"proyeksi_bunga.csv","text/csv")

def page_settings():
    page_title("⚙️ Pengaturan Tampilan")
    current=st.session_state.get("settings",{})
    themes=["Terang","Gelap","Blueprint","Dotted"]; sounds=["Soft","Retro 8-bit","Marimba","Nonaktif"]
    theme=st.selectbox("Tema",themes,index=themes.index(current.get("theme","Terang")) if current.get("theme","Terang") in themes else 0)
    sound=st.selectbox("Paket suara",sounds,index=sounds.index(current.get("sound","Soft")) if current.get("sound","Soft") in sounds else 0)
    volume=st.slider("Volume efek (preferensi)",0,100,int(current.get("volume",35)))
    if st.button("Simpan pengaturan",type="primary"):
        st.session_state.settings={"theme":theme,"sound":sound,"volume":volume}; storage.save_state({"settings":st.session_state.settings}); st.success("Pengaturan disimpan. Muat ulang halaman untuk menerapkan tema.")
    st.caption("Tema diterapkan melalui lapisan CSS. Pilihan paket suara dan volume disimpan sebagai preferensi; belum semua efek audio dihubungkan.")

def page_backup():
    page_title("💾 Backup & Pemulihan")
    st.write("Unduh salinan data sebelum mengganti file atau memperbarui aplikasi.")
    payload=storage.export_state()
    st.download_button("⬇️ Unduh backup JSON",json.dumps(payload,ensure_ascii=False,indent=2).encode("utf-8"),"fairus_backup.json","application/json")
    uploaded=st.file_uploader("Pilih backup FAIRUS (.json)",type=["json"])
    if uploaded and st.button("Pulihkan backup",type="primary"):
        try:
            count=storage.import_state(json.loads(uploaded.getvalue().decode("utf-8")))
            st.success(f"Berhasil memulihkan {count} kelompok data. Muat ulang aplikasi untuk melihat hasilnya.")
        except Exception as exc: st.error(f"Backup tidak dapat dipulihkan: {exc}")
    st.warning("Pemulihan akan menimpa nilai untuk kelompok data yang ada di dalam file backup. Simpan backup terbaru sebelum melanjutkan.")
