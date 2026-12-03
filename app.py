"""
app.py  --  Aplikasi web segmentasi profil karyawan IBM HR (Kelompok 4 - Tahap 3)
---------------------------------------------------------------------------------
Menjalankan di komputer sendiri:
    pip install -r requirements.txt
    streamlit run app.py

Tiga aturan aplikasi yang dipatuhi berkas ini:
  1. Satu kasus, bukan satu berkas. Pengguna mengisi nilai untuk satu profil
     karyawan, lalu menerima satu jawaban. Tidak ada unggahan CSV.
  2. Memberi informasi yang belum diketahui pengguna: segmen mana yang paling
     mirip dengan polanya, ciri khas segmen itu, dan saran tindakan HR.
  3. Memakai scaler yang disimpan, dengan transform. Model tidak dilatih
     ulang di dalam aplikasi.
"""
from __future__ import annotations

import json

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title='Segmentasi Profil Karyawan K-Means (IBM HR)',
    layout='wide',
)


@st.cache_resource
def muat():
    model = joblib.load('model/model.pkl')
    scaler = joblib.load('model/scaler.pkl')
    fitur = joblib.load('model/fitur.pkl')
    with open('model/segmen.json', encoding='utf-8') as f:
        info = json.load(f)
    return model, scaler, fitur, info


try:
    model, scaler, fitur, info = muat()
except FileNotFoundError:
    st.error('Berkas model belum ada di folder model/. '
             'Jalankan Bagian 6 lebih dulu dan pastikan folder model/ terunggah.')
    st.stop()

NAMA = info['nama_segmen']
TINDAKAN = info.get('tindakan_disarankan', {})
PROFIL = pd.DataFrame(info['profil_relatif'])      # baris fitur, kolom klaster
MASUKAN = {m['kolom']: m for m in info['masukan']}

# ---------------------------------------------------------------- sidebar
st.sidebar.header('Tentang model ini')
st.sidebar.metric('Jumlah segmen', info['k'])
st.sidebar.metric('Silhouette Score', f"{info['silhouette']:.4f}")
st.sidebar.metric('Davies-Bouldin', f"{info['davies_bouldin']:.4f}")
st.sidebar.metric('Jumlah fitur', len(fitur))
st.sidebar.caption(
    f"Kelompok 4 · Dataset IBM HR ({info['jumlah_baris']:,} baris data). "
    f"Jumlah segmen dan himpunan fitur ({info.get('himpunan_fitur', '-')}) "
    f"ditetapkan lewat {info.get('asal_keputusan', 'keputusan kelompok')}; "
    f"scikit-learn {info.get('versi_sklearn', '-')}."
)

st.title('Segmentasi Profil Karyawan (IBM HR — K-Means)')
st.write(
    'Isi profil untuk **satu** karyawan pada formulir di bawah. Aplikasi akan '
    'menunjukkan segmen mana yang paling mirip dengan pola tersebut, ciri khas '
    'segmen, posisi nilai yang Anda isi dibanding rata-rata seluruh karyawan, '
    'serta saran tindakan.'
)

# ------------------------------------------------------------------- form
with st.form('satu_kasus'):
    st.subheader('Data satu karyawan')
    kolom = st.columns(3)
    nilai = {}
    for i, f in enumerate(fitur):
        m = MASUKAN[f]
        judul = f"{m['label']} ({m['satuan']})" if m['satuan'] else m['label']
        widget_col = kolom[i % 3]

        # Fitur biner (0 = Tidak, 1 = Ya) memakai pilihan agar tidak membingungkan pengguna
        if f == 'OverTime_Yes' or (m['min'] == 0.0 and m['maks'] == 1.0):
            pilihan = widget_col.selectbox(
                judul,
                options=[0, 1],
                index=int(round(m['awal'])),
                format_func=lambda v: 'Tidak (0)' if v == 0 else 'Ya (1)',
                help='Pilih Ya (1) bila karyawan bekerja lembur, atau Tidak (0) bila tidak lembur.',
            )
            nilai[f] = float(pilihan)
        else:
            if f == 'MonthlyIncome':
                langkah, fmt = 100.0, '%.2f'
            elif f == 'Age':
                langkah, fmt = 1.0, '%.0f'
            else:
                langkah, fmt = 0.5, '%.1f'

            nilai[f] = widget_col.number_input(
                judul,
                min_value=float(m['min']),
                max_value=float(m['maks']),
                value=float(m['awal']),
                step=float(langkah),
                format=fmt,
                help=f"Rentang pada data pelatihan: {m['min']:,.1f} "
                     f"sampai {m['maks']:,.1f} {m['satuan']}",
            )
    kirim = st.form_submit_button('Tentukan segmen')

# ------------------------------------------------------------------ hasil
if kirim:
    X = pd.DataFrame([nilai])[fitur]      # urutan kolom diambil dari fitur.pkl
    X_skala = scaler.transform(X)         # transform, BUKAN fit_transform
    klaster = int(model.predict(X_skala)[0])

    st.success(f'Segmen {klaster} — {NAMA[str(klaster)]}')

    saran = TINDAKAN.get(str(klaster), '')
    if saran:
        st.markdown(f'**Saran tindakan:** {saran}')

    kiri, kanan = st.columns(2)

    with kiri:
        st.subheader('Ciri khas segmen ini')
        st.caption('Simpangan rata-rata segmen terhadap rata-rata seluruh '
                   'karyawan, dalam satuan simpangan baku.')
        ciri = PROFIL[str(klaster)].sort_values(key=abs, ascending=False).head(6)
        st.dataframe(pd.DataFrame({
            'Ciri': [MASUKAN[f]['label'] for f in ciri.index],
            'Simpangan': ciri.to_numpy().round(2),
            'Arah': ['di atas rata-rata' if v > 0 else 'di bawah rata-rata'
                     for v in ciri],
        }), hide_index=True, use_container_width=True)

    with kanan:
        st.subheader('Posisi nilai yang Anda isi')
        st.caption('Berapa simpangan baku nilai Anda dari rata-rata '
                   'seluruh karyawan.')
        posisi = []
        for f in fitur:
            m = MASUKAN[f]
            z = (nilai[f] - m['rata']) / m['sd'] if m['sd'] else 0.0
            tampil_val = ('Ya (1)' if nilai[f] == 1.0 else 'Tidak (0)') if f == 'OverTime_Yes' else round(nilai[f], 2)
            posisi.append({'Ciri': m['label'], 'Nilai': str(tampil_val),
                           'Simpangan': round(z, 2)})
        pos = pd.DataFrame(posisi)
        pos = pos.reindex(pos['Simpangan'].abs().sort_values(
            ascending=False).index).head(6)
        st.dataframe(pos, hide_index=True, use_container_width=True)

    st.subheader('Perbandingan seluruh segmen')
    st.caption('Nilai dalam satuan simpangan baku. Kolom yang sedang terpilih ditandai pada judulnya.')
    tampil = PROFIL.copy()
    tampil.index = [MASUKAN[f]['label'] for f in tampil.index]
    tampil.columns = [f'Segmen {c}' + (' (terpilih)' if int(c) == klaster else '')
                      for c in tampil.columns]
    st.dataframe(tampil, use_container_width=True)

    for nomor, nm in NAMA.items():
        jml = info['jumlah_anggota'][nomor]
        baris = (f"**Segmen {nomor} — {nm}**  \n"
                 f"{jml:,} karyawan "
                 f"({jml / info['jumlah_baris'] * 100:.1f}% dari data pelatihan)")
        if TINDAKAN.get(nomor):
            baris += f"  \nSaran tindakan: {TINDAKAN[nomor]}"
        st.markdown(baris)

    st.info(info['keterbatasan'])
else:
    st.caption('Isi profil karyawan di atas, lalu tekan tombol "Tentukan segmen" untuk melihat hasilnya.')
