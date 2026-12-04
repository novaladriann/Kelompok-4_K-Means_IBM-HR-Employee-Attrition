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

import base64
import html
import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title='Segmentasi Profil Karyawan K-Means (IBM HR)',
    layout='wide',
)

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / 'assets'

IDENTITAS_SEGMEN = {
    '0': {
        'kelas': 'seg-0',
        'pill': 'nb-pill--turquoise',
        'bar': 'nb-zbar--seg0',
        'gambar': 'segmen_0.webp',
    },
    '1': {
        'kelas': 'seg-1',
        'pill': 'nb-pill--lavender',
        'bar': 'nb-zbar--seg1',
        'gambar': 'segmen_1.webp',
    },
    '2': {
        'kelas': 'seg-2',
        'pill': 'nb-pill--orange',
        'bar': 'nb-zbar--seg2',
        'gambar': 'segmen_2.webp',
    },
}


@st.cache_data
def _muat_aset_teks(jalur_relatif: str) -> str:
    berkas = ASSETS_DIR / jalur_relatif
    if not berkas.exists():
        return ''
    return berkas.read_text(encoding='utf-8')


@st.cache_data
def _muat_ilustrasi_img(nama_berkas: str, teks_alt: str) -> str:
    """Membaca aset ilustrasi lokal (WebP/PNG/SVG) dan merendernya sebagai <img> base64."""
    berkas = ASSETS_DIR / 'illustrations' / nama_berkas
    if not berkas.exists():
        return ''
    mime_map = {
        '.webp': 'image/webp',
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.svg': 'image/svg+xml',
    }
    mime = mime_map.get(berkas.suffix.lower(), 'image/png')
    b64 = base64.b64encode(berkas.read_bytes()).decode('ascii')
    return (
        f'<img src="data:{mime};base64,{b64}" '
        f'alt="{html.escape(teks_alt)}" loading="lazy" />'
    )


def _identitas_segmen(nomor: str) -> dict[str, str]:
    kunci = str(nomor)
    if kunci in IDENTITAS_SEGMEN:
        return IDENTITAS_SEGMEN[kunci]
    urutan = list(IDENTITAS_SEGMEN.values())
    indeks = int(kunci) % len(urutan) if kunci.isdigit() else 0
    return urutan[indeks]


def _render_batang_simpangan(
    pasangan: list[tuple[str, float]],
    kelas_positif: str = 'nb-zbar--pos',
) -> str:
    """Visualisasi diverging bar ringan (HTML/CSS) dari nilai simpangan baku aktual."""
    maks_abs = max([2.0] + [abs(v) for _, v in pasangan])
    baris_html = []
    for label, nilai_z in pasangan:
        lebar = min(abs(nilai_z) / maks_abs * 50.0, 50.0)
        arah_kelas = f'nb-zbar--pos {kelas_positif}' if nilai_z >= 0 else 'nb-zbar--neg'
        teks_z = f'{nilai_z:+.2f} sd'
        baris_html.append(
            '<div class="nb-zrow">'
            f'  <span class="nb-zname">{html.escape(label)}</span>'
            '  <div class="nb-ztrack">'
            '    <div class="nb-zaxis"></div>'
            f'    <div class="nb-zbar {arah_kelas}" style="width:{lebar:.1f}%;"></div>'
            '  </div>'
            f'  <span class="nb-zval">{teks_z}</span>'
            '</div>'
        )
    return (
        '<div class="nb-zlist">'
        + ''.join(baris_html)
        + '</div>'
        '<div class="nb-zlegend">'
        '  <span>&larr; Di bawah rata-rata</span>'
        '  <span>0.00 sd</span>'
        '  <span>Di atas rata-rata &rarr;</span>'
        '</div>'
    )


def _pasang_gaya() -> None:
    css = _muat_aset_teks('style.css')
    if css:
        css_bersih = '\n'.join(baris for baris in css.splitlines() if baris.strip())
        st.markdown(f'<style>{css_bersih}</style>', unsafe_allow_html=True)


_pasang_gaya()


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
st.sidebar.markdown(
    '<div class="nb-sidebar-brand">'
    '  <span class="nb-sidebar-kicker">Kelompok 4 · INF62325</span>'
    '  <p class="nb-sidebar-title">Tentang model ini</p>'
    '  <p class="nb-sidebar-sub">Ringkasan konfigurasi dan validasi model klastering K-Means pada dataset IBM HR.</p>'
    '</div>',
    unsafe_allow_html=True,
)
st.sidebar.metric('Jumlah segmen', info['k'])
st.sidebar.metric('Silhouette Score', f"{info['silhouette']:.4f}")
st.sidebar.metric('Davies-Bouldin', f"{info['davies_bouldin']:.4f}")
st.sidebar.metric('Jumlah fitur', len(fitur))
st.sidebar.markdown(
    '<div class="nb-sidebar-note">'
    f"Kelompok 4 · Dataset IBM HR ({info['jumlah_baris']:,} baris data). "
    f"Jumlah segmen dan himpunan fitur ({html.escape(str(info.get('himpunan_fitur', '-')))}) "
    f"ditetapkan lewat {html.escape(str(info.get('asal_keputusan', 'keputusan kelompok')))}; "
    f"scikit-learn {html.escape(str(info.get('versi_sklearn', '-')))}."
    '</div>',
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------- hero
img_hero = _muat_ilustrasi_img(
    'hero_segmentation.svg',
    'Ilustrasi editorial tiga klaster segmentasi karyawan K-Means',
)
st.markdown(
    '<section class="nb-hero">'
    '  <div class="nb-hero-copy">'
    '    <div class="nb-hero-badges">'
    '      <span class="nb-pill nb-pill--yellow">K-Means Clustering</span>'
    '      <span class="nb-pill nb-pill--turquoise">IBM HR Analytics</span>'
    '      <span class="nb-pill nb-pill--soft">Proyek Akhir ML · Kelompok 4</span>'
    '    </div>'
    '    <h1 class="nb-hero-title">Segmentasi Profil Karyawan (IBM HR — K-Means)</h1>'
    '    <p class="nb-hero-desc">'
    '      Isi profil untuk <strong>satu</strong> karyawan pada formulir di bawah. '
    '      Aplikasi akan menunjukkan segmen mana yang paling mirip dengan pola tersebut, '
    '      ciri khas segmen, posisi nilai yang Anda isi dibanding rata-rata seluruh karyawan, '
    '      serta saran tindakan.'
    '    </p>'
    '    <div class="nb-hero-meta">'
    f'      <span class="nb-stat-chip"><strong>k = {info["k"]}</strong> Segmen Profil</span>'
    f'      <span class="nb-stat-chip"><strong>{len(fitur)}</strong> Fitur Himpunan {html.escape(str(info.get("himpunan_fitur", "-")))}</span>'
    f'      <span class="nb-stat-chip"><strong>{info["jumlah_baris"]:,}</strong> Populasi Latih</span>'
    '    </div>'
    '  </div>'
    f'  <div class="nb-hero-art">{img_hero}</div>'
    '</section>',
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------- form
with st.form('satu_kasus'):
    st.markdown(
        '<div class="nb-form-header">'
        '  <div>'
        '    <h2 class="nb-form-title">Data satu karyawan</h2>'
        '    <p class="nb-form-sub">Masukkan nilai 6 fitur sesuai rentang data pelatihan, lalu tekan tombol penentuan segmen.</p>'
        '  </div>'
        '  <span class="nb-pill nb-pill--yellow">Input 1 Kasus</span>'
        '</div>',
        unsafe_allow_html=True,
    )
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

    kunci_klaster = str(klaster)
    nama_terpilih = NAMA[kunci_klaster]
    saran = TINDAKAN.get(kunci_klaster, '')
    jml_terpilih = info['jumlah_anggota'][kunci_klaster]
    persen_terpilih = jml_terpilih / info['jumlah_baris'] * 100
    gaya_seg = _identitas_segmen(kunci_klaster)
    img_terpilih = _muat_ilustrasi_img(
        gaya_seg['gambar'],
        f'Ilustrasi karakter Segmen {klaster}: {nama_terpilih}',
    )

    saran_html = ''
    if saran:
        saran_html = (
            '<div class="nb-action-box">'
            '  <p class="nb-action-label">Saran tindakan HR</p>'
            f'  <p class="nb-action-text">{html.escape(saran)}</p>'
            '</div>'
        )

    st.markdown(
        f'<section class="nb-result-hero {gaya_seg["kelas"]}">'
        '  <div class="nb-result-main">'
        '    <div class="nb-result-top">'
        f'      <span class="nb-pill {gaya_seg["pill"]}">Segmen {klaster}</span>'
        f'      <span class="nb-pill nb-pill--soft">{jml_terpilih:,} karyawan ({persen_terpilih:.1f}% data latih)</span>'
        '      <span class="nb-pill nb-pill--dark">Hasil Segmentasi</span>'
        '    </div>'
        f'    <h2 class="nb-result-title">Segmen {klaster} — {html.escape(nama_terpilih)}</h2>'
        f'    {saran_html}'
        '  </div>'
        f'  <div class="nb-result-art">{img_terpilih}</div>'
        '</section>',
        unsafe_allow_html=True,
    )

    kiri, kanan = st.columns(2, gap='medium')

    with kiri:
        ciri = PROFIL[str(klaster)].sort_values(key=abs, ascending=False).head(6)
        pasangan_ciri = [(MASUKAN[f]['label'], float(v)) for f, v in ciri.items()]
        st.markdown(
            '<div class="nb-panel-card">'
            '  <span class="nb-panel-kicker">Profil Klaster Terpilih</span>'
            '  <h3 class="nb-panel-title">Ciri khas segmen ini</h3>'
            '  <p class="nb-panel-caption">'
            '    Simpangan rata-rata segmen terhadap rata-rata seluruh karyawan, dalam satuan simpangan baku.'
            '  </p>'
            f'  {_render_batang_simpangan(pasangan_ciri, gaya_seg["bar"])}'
            '</div>',
            unsafe_allow_html=True,
        )
        st.dataframe(pd.DataFrame({
            'Ciri': [MASUKAN[f]['label'] for f in ciri.index],
            'Simpangan': ciri.to_numpy().round(2),
            'Arah': ['di atas rata-rata' if v > 0 else 'di bawah rata-rata'
                     for v in ciri],
        }), hide_index=True, width='stretch')

    with kanan:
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
        pasangan_pos = [(row['Ciri'], float(row['Simpangan'])) for _, row in pos.iterrows()]
        st.markdown(
            '<div class="nb-panel-card">'
            '  <span class="nb-panel-kicker">Profil Masukan Anda</span>'
            '  <h3 class="nb-panel-title">Posisi nilai yang Anda isi</h3>'
            '  <p class="nb-panel-caption">'
            '    Berapa simpangan baku nilai Anda dari rata-rata seluruh karyawan.'
            '  </p>'
            f'  {_render_batang_simpangan(pasangan_pos, gaya_seg["bar"])}'
            '</div>',
            unsafe_allow_html=True,
        )
        st.dataframe(pos, hide_index=True, width='stretch')

    st.markdown(
        '<div class="nb-section-bar">'
        '  <div>'
        '    <h3 class="nb-section-title">Perbandingan seluruh segmen</h3>'
        '    <p class="nb-section-sub">Nilai dalam satuan simpangan baku. Kolom yang sedang terpilih ditandai pada judulnya.</p>'
        '  </div>'
        '  <span class="nb-pill">Tabel Profil Relatif (sd)</span>'
        '</div>',
        unsafe_allow_html=True,
    )
    tampil = PROFIL.copy()
    tampil.index = [MASUKAN[f]['label'] for f in tampil.index]
    tampil.columns = [f'Segmen {c}' + (' (terpilih)' if int(c) == klaster else '')
                      for c in tampil.columns]
    st.dataframe(tampil, width='stretch')

    st.markdown(
        '<div class="nb-section-bar">'
        '  <div>'
        '    <h3 class="nb-section-title">Ringkasan seluruh segmen karyawan</h3>'
        '    <p class="nb-section-sub">Identitas, proporsi populasi latih, dan rekomendasi tindakan operasional untuk setiap segmen.</p>'
        '  </div>'
        f'  <span class="nb-pill nb-pill--yellow">{info["k"]} Segmen Aktif</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    kartu_html = []
    for nomor, nm in NAMA.items():
        jml = info['jumlah_anggota'][nomor]
        persen = jml / info['jumlah_baris'] * 100
        gaya_kartu = _identitas_segmen(nomor)
        img_kartu = _muat_ilustrasi_img(
            gaya_kartu['gambar'],
            f'Ilustrasi karakter Segmen {nomor}: {nm}',
        )
        terpilih = int(nomor) == klaster
        kelas_terpilih = ' is-selected' if terpilih else ''
        lencana_status = (
            f'<span class="nb-pill nb-pill--yellow">Terpilih · {persen:.1f}%</span>'
            if terpilih
            else f'<span class="nb-pill nb-pill--soft">{persen:.1f}%</span>'
        )
        ciri_kartu = PROFIL[str(nomor)].sort_values(key=abs, ascending=False).head(3)
        daftar_ciri = ''.join(
            '<li class="nb-trait-item">'
            f'<span>{html.escape(MASUKAN[fk]["label"])}</span>'
            f'<span class="nb-trait-val">{float(vk):+.2f} sd</span>'
            '</li>'
            for fk, vk in ciri_kartu.items()
        )
        tindakan_seg = TINDAKAN.get(nomor, '')
        blok_tindakan = ''
        if tindakan_seg:
            blok_tindakan = (
                '<div class="nb-cluster-action-wrap">'
                '  <p class="nb-cluster-sublabel">Saran tindakan</p>'
                f'  <p class="nb-cluster-action">{html.escape(tindakan_seg)}</p>'
                '</div>'
            )
        kartu_html.append(
            f'<article class="nb-cluster-card {gaya_kartu["kelas"]}{kelas_terpilih}">'
            '  <div class="nb-cluster-head">'
            f'    <span class="nb-pill {gaya_kartu["pill"]}">Segmen {html.escape(str(nomor))}</span>'
            f'    {lencana_status}'
            '  </div>'
            f'  <div class="nb-cluster-art">{img_kartu}</div>'
            '  <div class="nb-cluster-body">'
            f'    <h4 class="nb-cluster-name">Segmen {html.escape(str(nomor))} — {html.escape(nm)}</h4>'
            '    <div class="nb-cluster-pop">'
            '      <span>Jumlah anggota</span>'
            f'      <strong>{jml:,} karyawan ({persen:.1f}%)</strong>'
            '    </div>'
            '    <div class="nb-cluster-traits">'
            '      <p class="nb-cluster-sublabel">Ciri dominan (profil relatif)</p>'
            f'      <ul class="nb-trait-list">{daftar_ciri}</ul>'
            '    </div>'
            f'    {blok_tindakan}'
            '  </div>'
            '</article>'
        )
    st.markdown(
        '<div class="nb-cluster-grid">' + ''.join(kartu_html) + '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<aside class="nb-limitation">'
        '  <span class="nb-limitation-tag">Catatan Metodologi &amp; Keterbatasan</span>'
        f'  <p class="nb-limitation-text">{html.escape(info["keterbatasan"])}</p>'
        '</aside>',
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        '<div class="nb-empty-card">'
        '  <div>'
        '    <h3 class="nb-empty-title">Siap menentukan segmen karyawan</h3>'
        '    <p class="nb-empty-text">Isi profil karyawan di atas, lalu tekan tombol "Tentukan segmen" untuk melihat hasilnya.</p>'
        '  </div>'
        '  <div class="nb-steps-row">'
        '    <div class="nb-step-item">'
        '      <span class="nb-step-num">01</span>'
        '      <p class="nb-step-label">Isi 6 atribut profil pada formulir</p>'
        '    </div>'
        '    <div class="nb-step-item">'
        '      <span class="nb-step-num">02</span>'
        '      <p class="nb-step-label">Penskalaan &amp; inferensi K-Means</p>'
        '    </div>'
        '    <div class="nb-step-item">'
        '      <span class="nb-step-num">03</span>'
        '      <p class="nb-step-label">Lihat profil segmen &amp; saran HR</p>'
        '    </div>'
        '  </div>'
        '</div>',
        unsafe_allow_html=True,
    )
