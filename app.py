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

Tampilan: gaya "kertas krem, garis tebal, bayangan keras" yang mengacu pada
proyek Nota Flask, dan responsif dari ponsel sampai layar lebar.
Isi tampilan mengikuti Panduan Pertemuan 14 serta templat presentasi dan
laporan (rancangan masukan dan keluaran, label dan satuan, nama segmen
bermakna, saran tindakan, keterbatasan model).
"""
from __future__ import annotations

import html
import json

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title='Segmentasi Profil Karyawan · K-Means IBM HR',
    page_icon='📊',
    layout='wide',
    initial_sidebar_state='auto',
)

# =============================================================== gaya (CSS)
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo+Black&family=Inter:wght@400;500;600;700;800&display=swap');
:root{--ink:#211e22;--muted:#545057;--paper:#f5f2e9;--surface:#fffdf7;--yellow:#ffdb59;
--purple:#c8b8fc;--mint:#b8e3c5;--coral:#ffa88d;--blue:#b3d5ff;--accent:#5138ad;
--rule:2px solid #211e22;--shadow:4px 4px 0 #211e22;
--display:"Archivo Black","Arial Black",Arial,sans-serif;
--mono:ui-monospace,"Courier New",monospace;color-scheme:light}

/* ---- kerangka Streamlit ---- */
html{scroll-behavior:smooth}
html,body,.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{
  background:var(--paper)!important;color:var(--ink);
  font-family:Inter,"Segoe UI",Arial,sans-serif;font-variant-numeric:tabular-nums}
[data-testid="stHeader"]{background:transparent!important}
[data-testid="stDecoration"],footer{display:none!important}
.block-container,[data-testid="stMainBlockContainer"]{
  max-width:1240px!important;
  padding:3.4rem clamp(14px,3vw,40px) 3rem!important}
[data-testid="stVerticalBlock"]{gap:.9rem}
:focus-visible{outline:3px solid #264fca!important;outline-offset:2px}

/* ---- sidebar ---- */
[data-testid="stSidebar"]{background:var(--surface)!important;border-right:var(--rule)}
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{padding:0}
[data-testid="stSidebarUserContent"]{padding:1.2rem 1rem 1.5rem!important}

/* ---- komponen buatan sendiri ---- */
.nt,.nt *{box-sizing:border-box}
.nt{color:var(--ink);font-size:16px;line-height:1.45}
.nt :is(div,span,b,strong,small,td,th,li,ol,ul,a,i){color:inherit}
.nt-top{display:flex;align-items:center;justify-content:space-between;gap:10px 16px;flex-wrap:wrap;
  background:var(--surface);border:var(--rule);padding:8px 14px;font:600 .8rem var(--mono)}
.nt-brand{display:flex;align-items:center;gap:10px;font:1.7rem/1 var(--display);letter-spacing:-.07em}
.nt-brand svg{width:34px;height:34px;transform:rotate(-5deg);flex-shrink:0}
.nt-brand span{color:var(--accent)}
.nt-crumb{color:var(--muted)}
.nt-crumb em{padding:0 6px;font-style:normal;color:#888}
.nt-chip{display:inline-flex;align-items:center;gap:7px;border:1px solid var(--ink);padding:3px 9px;
  background:var(--mint);font:600 .78rem var(--mono)}
.nt-chip i{display:block;height:7px;width:7px;background:var(--ink)}
h1.nt-title{font-family:var(--display)!important;font-size:clamp(1.9rem,4.4vw,3.3rem)!important;
  line-height:1.08!important;letter-spacing:-.06em!important;margin:22px 0 6px!important;padding:0!important;
  color:var(--ink)!important}
.nt-lead{color:var(--muted);max-width:70ch;margin:0 0 18px;font-size:1rem}
.nt-metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:15px;margin:0 0 6px}
.nt-metric{border:var(--rule);border-radius:4px;box-shadow:var(--shadow);padding:14px 17px;min-width:0;overflow:hidden}
.nt-metric.m0{background:var(--yellow)}.nt-metric.m1{background:var(--purple)}
.nt-metric.m2{background:var(--mint)}.nt-metric.m3{background:var(--coral)}
.nt-mlabel{font-weight:750;font-size:.88rem}
.nt-metric strong{display:block;font:clamp(1.5rem,2.4vw,2.4rem)/1.08 var(--display);letter-spacing:-.05em;margin:10px 0 7px;
  overflow-wrap:anywhere}
.nt-msub{font-size:.79rem}
.nt-panel{border:var(--rule);border-radius:4px;background:var(--surface);box-shadow:var(--shadow);
  padding:clamp(13px,2vw,20px);min-width:0}
.nt-h2{font:1.18rem/1.22 var(--display);letter-spacing:-.04em;margin:0}
.nt-sub{color:var(--muted);font-size:.87rem;margin:5px 0 0}
.nt-phead{margin-bottom:14px}
.nt-grid2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin-top:20px}
.nt-range{color:var(--muted);font:600 .74rem var(--mono);margin:-4px 0 6px}
.nt-hint{border:var(--rule);background:#ffedb2;padding:9px 13px;font-weight:650;font-size:.89rem}

/* hasil */
.nt-result{border:var(--rule);border-radius:4px;box-shadow:6px 6px 0 var(--ink);padding:clamp(14px,2.4vw,24px);margin-top:6px}
.nt-resrow{display:flex;gap:8px;flex-wrap:wrap}
.nt-tag{display:inline-block;border:var(--rule);background:var(--surface);padding:3px 10px;font:700 .8rem var(--mono)}
.nt-tag.dark{background:var(--ink);color:#fff!important}
.nt-name{font:clamp(1.35rem,3.2vw,2.3rem)/1.12 var(--display);letter-spacing:-.05em;margin:14px 0 14px;overflow-wrap:anywhere}
.nt-action{border:var(--rule);background:var(--surface);padding:12px 15px;font-size:.95rem}
.nt-action b{display:block;font:700 .78rem var(--mono);text-transform:uppercase;letter-spacing:.04em;margin-bottom:4px}

/* batang simpangan */
.nt-zrow{display:grid;grid-template-columns:minmax(0,1fr) 54px;gap:3px 10px;align-items:center;margin:0 0 13px}
.nt-zlab{grid-column:1/-1;display:flex;justify-content:space-between;gap:10px;font-size:.9rem}
.nt-zlab span{font:700 .8rem var(--mono);color:var(--muted);text-align:right}
.nt-ztrack{position:relative;height:13px;border:1px solid var(--ink);background:var(--surface)}
.nt-zmid{position:absolute;left:50%;top:-4px;bottom:-4px;width:2px;background:var(--ink)}
.nt-zbar{position:absolute;top:0;bottom:0;border:0 solid var(--ink)}
.nt-zbar.pos{background:#8772d8;border-right-width:1px}
.nt-zbar.neg{background:var(--coral);border-left-width:1px}
.nt-zval{font:800 .84rem var(--mono);text-align:right}
.nt-scale{display:flex;justify-content:space-between;font:600 .7rem var(--mono);color:var(--muted);margin:-2px 0 0}

/* kedekatan */
.nt-near{display:grid;grid-template-columns:34px minmax(0,1fr);gap:11px;align-items:center;margin-bottom:15px}
.nt-ico{display:grid;place-items:center;width:34px;height:34px;border:var(--rule);border-radius:3px;font:800 .95rem var(--mono)}
.nt-near .row{display:flex;justify-content:space-between;gap:10px;font-size:.9rem}
.nt-near .row span{font:700 .82rem var(--mono)}
.nt-track{height:10px;border:1px solid var(--ink);margin-top:4px;background:var(--surface)}
.nt-track i{display:block;height:100%;background:#8772d8;border-right:1px solid var(--ink)}
.nt-near.on .row b::after{content:" · terpilih";font:700 .74rem var(--mono)}

/* daftar segmen */
.nt-segs{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:18px}
.nt-seg{border:var(--rule);border-radius:4px;box-shadow:var(--shadow);background:var(--surface);min-width:0;display:flex;flex-direction:column}
.nt-seg.on{box-shadow:7px 7px 0 var(--ink)}
.nt-seg-h{padding:11px 14px;border-bottom:var(--rule);display:flex;justify-content:space-between;align-items:center;gap:8px;
  font:700 .8rem var(--mono)}
.nt-seg-b{padding:13px 14px 15px;display:flex;flex-direction:column;gap:11px;flex:1}
.nt-seg-n{font:1.08rem/1.2 var(--display);letter-spacing:-.03em;overflow-wrap:anywhere}
.nt-seg-c{font:700 .82rem var(--mono)}
.nt-seg-a{font-size:.9rem;border-top:1px dashed #aaa099;padding-top:10px}
.nt-seg-a b{font:700 .74rem var(--mono);text-transform:uppercase;display:block;margin-bottom:2px}
.nt-dist{display:flex;height:26px;border:var(--rule);margin:14px 0 6px;overflow:hidden}
.nt-dist i{display:block;height:100%;border-right:var(--rule);font:800 .72rem/22px var(--mono);text-align:center;overflow:hidden}
.nt-dist i:last-child{border-right:0}
.nt-legend{display:flex;flex-wrap:wrap;gap:6px 16px;font:600 .78rem var(--mono)}
.nt-legend span::before{content:"";display:inline-block;width:11px;height:11px;border:1px solid var(--ink);
  background:var(--c);margin-right:6px;vertical-align:-1px}

/* tabel */
.nt-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
.nt-table{border-collapse:collapse;width:100%;font-size:.9rem;text-align:left}
.nt-table th,.nt-table td{padding:10px 11px;border-bottom:1px solid #ccc5bd;vertical-align:top}
.nt-table th{background:#eeeae0;border-block:1px solid var(--ink);font-size:.8rem;white-space:nowrap}
.nt-table td.n,.nt-table th.n{text-align:right;white-space:nowrap}
.nt-table td.k{font-weight:700}
.nt-table th.sel{background:var(--yellow)}
.nt-wide td.keterangan{min-width:230px}
.nt-list{margin:6px 0 0;padding-left:1.15rem}
.nt-list li{margin-bottom:6px}
.nt-mono{font-family:var(--mono);font-size:.85em;background:#eeeae0;padding:1px 5px;border:1px solid #cfc8bd}
.nt-steps{counter-reset:s;list-style:none;margin:10px 0 0;padding:0;display:grid;gap:10px}
.nt-steps li{counter-increment:s;display:grid;grid-template-columns:30px minmax(0,1fr);gap:10px;align-items:start;font-size:.9rem}
.nt-steps li::before{content:counter(s);display:grid;place-items:center;width:28px;height:28px;border:var(--rule);
  background:var(--yellow);font:800 .85rem var(--mono)}
.nt-foot{margin-top:26px;padding-top:14px;border-top:var(--rule);color:var(--muted);font:600 .78rem var(--mono)}
.nt-side-h{font:1.05rem/1.2 var(--display);letter-spacing:-.03em;margin:18px 0 6px}
.nt-side-h:first-child{margin-top:0}
.nt-side-t{font-size:.86rem;color:var(--muted)}

/* ---- widget Streamlit ---- */
[data-testid="stForm"]{border:var(--rule)!important;border-radius:4px!important;background:var(--surface)!important;
  box-shadow:var(--shadow);padding:clamp(13px,2.2vw,22px)!important}
[data-testid="stWidgetLabel"] p,[data-testid="stWidgetLabel"] label,label[data-testid="stWidgetLabel"]{
  font-weight:700!important;font-size:.88rem!important;color:var(--ink)!important}
div[data-baseweb="input"],div[data-baseweb="base-input"],div[data-baseweb="select"]>div{
  background:var(--surface)!important;border:var(--rule)!important;border-radius:3px!important;min-height:44px}
div[data-baseweb="input"] input,div[data-baseweb="base-input"] input,div[data-baseweb="select"] *{
  color:var(--ink)!important;-webkit-text-fill-color:var(--ink)!important;background-color:transparent!important;font-size:.95rem}
div[data-baseweb="select"] svg{fill:var(--ink)!important}
div[data-baseweb="input"]:focus-within,div[data-baseweb="select"]:focus-within>div{outline:3px solid #264fca;outline-offset:2px}
[data-testid="stNumberInput"] button{background:var(--surface)!important;color:var(--ink)!important;border-left:var(--rule)!important}
[data-testid="stNumberInput"] button:hover{background:var(--yellow)!important}
[data-testid="stNumberInput"] button svg{fill:var(--ink)!important}
ul[role="listbox"]{background:var(--surface)!important;border:var(--rule)!important}
ul[role="listbox"] li{color:var(--ink)!important;background:var(--surface)!important}
ul[role="listbox"] li:hover,ul[role="listbox"] li[aria-selected="true"]{background:var(--yellow)!important}

.stButton,[data-testid="stFormSubmitButton"]{width:100%}
.stButton button,[data-testid="stFormSubmitButton"] button,
button[data-testid^="stBaseButton-secondary"],button[data-testid^="stBaseButton-primary"]{
  width:100%;min-height:46px;border:var(--rule)!important;border-radius:3px!important;
  background:var(--surface)!important;color:var(--ink)!important;font-weight:700;box-shadow:3px 3px 0 var(--ink);
  transition:transform .08s,box-shadow .08s,background .08s;padding:6px 12px}
.stButton button p,[data-testid="stFormSubmitButton"] button p{color:var(--ink)!important;font-weight:750!important;font-size:.9rem}
.stButton button:hover{background:var(--yellow)!important;transform:translate(1px,1px);box-shadow:2px 2px 0 var(--ink)}
[data-testid="stFormSubmitButton"] button,button[data-testid^="stBaseButton-primary"]{
  background:var(--yellow)!important;min-height:50px;font-size:1rem}
[data-testid="stFormSubmitButton"] button:hover,button[data-testid^="stBaseButton-primary"]:hover{
  background:#ffcf3b!important;transform:translate(1px,1px);box-shadow:2px 2px 0 var(--ink)}

[data-baseweb="tab-list"]{gap:0!important;border:var(--rule);border-radius:3px;background:var(--surface);
  overflow-x:auto;scrollbar-width:none;padding:0!important;width:100%}
[data-baseweb="tab-list"]::-webkit-scrollbar{display:none}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none!important}
button[role="tab"]{flex:1 0 auto;min-height:44px;padding:4px 16px!important;border-radius:0!important;
  color:var(--ink)!important;background:transparent!important;white-space:nowrap}
button[role="tab"]+button[role="tab"]{border-left:var(--rule)!important}
button[role="tab"] p{color:inherit!important;font-weight:750!important;font-size:.92rem!important}
button[role="tab"][aria-selected="true"]{background:var(--ink)!important;color:#fff!important}
button[role="tab"][aria-selected="true"] p{color:#fff!important}
button[role="tab"]:hover{background:var(--yellow)!important;color:var(--ink)!important}
button[role="tab"][aria-selected="true"]:hover{background:#403745!important;color:#fff!important}
[data-baseweb="tab-panel"]{padding-top:18px!important}

[data-testid="stAlert"]{border:var(--rule);border-radius:3px;background:#ffdfd6!important;color:var(--ink)!important}
[data-testid="stAlert"] *{color:var(--ink)!important}

/* ---- responsif ---- */
@media(max-width:1000px){
  .nt-metrics{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
  .nt-grid2{grid-template-columns:minmax(0,1fr)}
}
@media(max-width:640px){
  .block-container,[data-testid="stMainBlockContainer"]{padding:3.2rem 13px 2.5rem!important}
  .nt-brand{font-size:1.45rem}.nt-brand svg{width:30px;height:30px}
  .nt-top{padding:8px 11px}
  .nt-metric{padding:11px 12px}.nt-mlabel{font-size:.79rem}.nt-msub{font-size:.73rem}
  .nt-panel{padding:12px}.nt-h2{font-size:1.08rem}
  .nt-grid2{gap:16px}
  .nt-lead{font-size:.95rem}
  button[role="tab"]{padding:4px 12px!important}
  .nt-result{box-shadow:4px 4px 0 var(--ink)}
}
@media(max-width:380px){
  .nt-metrics{gap:9px}.nt-metric strong{font-size:1.3rem}
  .nt-crumb{display:none}
}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

LOGO = ('<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<path fill="#ffdb59" stroke="#211e22" stroke-width="3" d="M3 3h42v42H3z"/>'
        '<circle cx="16" cy="17" r="5.5" fill="#c8b8fc" stroke="#211e22" stroke-width="2.3"/>'
        '<circle cx="32" cy="20" r="5.5" fill="#b8e3c5" stroke="#211e22" stroke-width="2.3"/>'
        '<circle cx="22" cy="33" r="5.5" fill="#ffa88d" stroke="#211e22" stroke-width="2.3"/></svg>')

WARNA = ['yellow', 'purple', 'mint', 'coral', 'blue']


# ============================================================ muat model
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
SEG = sorted(NAMA, key=int)                        # nomor segmen sebagai teks
JUMLAH = info['jumlah_anggota']
TOTAL = info['jumlah_baris']

KETERANGAN = {
    'Age': 'Usia karyawan dalam tahun.',
    'MonthlyIncome': 'Pendapatan bulanan. Mata uangnya tidak terverifikasi pada dataset, '
                     'jadi dibaca sebagai angka relatif.',
    'TotalWorkingYears': 'Total pengalaman kerja di seluruh perusahaan.',
    'YearsAtCompany': 'Lama bekerja di perusahaan saat ini.',
    'YearsSinceLastPromotion': 'Jeda sejak kenaikan jabatan terakhir; 0 berarti baru dipromosikan.',
    'OverTime_Yes': 'Apakah karyawan bekerja lembur: Ya (1) atau Tidak (0).',
}


# ============================================================== pembantu
def esc(teks) -> str:
    """Aman untuk HTML dan tidak terbaca sebagai rumus oleh markdown."""
    return html.escape(str(teks)).replace('$', '&#36;')


def angka(v, desimal=None) -> str:
    """Format Indonesia: titik untuk ribuan, koma untuk desimal."""
    v = float(v)
    if desimal is None:
        desimal = 0 if abs(v - round(v)) < 1e-9 else 1
    s = f'{v:,.{desimal}f}'
    return s.replace(',', '#').replace('.', ',').replace('#', '.')


def bertanda(z: float) -> str:
    return ('+' if z > 0 else '−' if z < 0 else '') + angka(abs(z), 2)


def warna(c) -> str:
    return f'var(--{WARNA[int(c) % len(WARNA)]})'


def biner(m: dict) -> bool:
    return float(m['min']) == 0.0 and float(m['maks']) == 1.0


def bersih(label: str) -> str:
    """Buang keterangan dalam kurung agar judul isian ringkas."""
    return label.split(' (')[0]


def bulat(m: dict) -> bool:
    return all(abs(float(m[k]) - round(float(m[k]))) < 1e-9 for k in ('min', 'maks', 'awal'))


def pengaturan(m: dict):
    """(langkah, format) untuk isian angka."""
    if float(m['maks']) - float(m['min']) > 1000:
        return 100.0, '%.0f'
    if bulat(m):
        return 1.0, '%.0f'
    return 0.5, '%.1f'


def tampil_nilai(m: dict, v: float) -> str:
    if biner(m):
        return 'Ya (1)' if v == 1.0 else 'Tidak (0)'
    satuan = m['satuan'] if len(m['satuan']) <= 12 else ''
    return f'{angka(v)} {satuan}'.strip()


def kunci(f: str) -> str:
    return f'isian_{f}'


def rentang_teks(m: dict) -> str:
    if biner(m):
        return 'Pilihan: Tidak (0) atau Ya (1)'
    return f"Rentang wajar: {angka(m['min'])} – {angka(m['maks'])} {m['satuan']}"


def profil_tipikal(c: str) -> dict:
    """Nilai isian yang mewakili ciri rata-rata satu segmen (untuk contoh cepat)."""
    nilai = {}
    for f in fitur:
        m = MASUKAN[f]
        v = m['rata'] + PROFIL.loc[f, c] * m['sd']
        v = min(max(v, float(m['min'])), float(m['maks']))
        if biner(m):
            nilai[f] = int(round(v))
        else:
            langkah, _ = pengaturan(m)
            v = round(v / langkah) * langkah
            nilai[f] = float(min(max(v, float(m['min'])), float(m['maks'])))
    return nilai


def nilai_tengah() -> dict:
    return {f: (int(round(MASUKAN[f]['awal'])) if biner(MASUKAN[f]) else float(MASUKAN[f]['awal']))
            for f in fitur}


def terapkan(nilai: dict) -> None:
    for f, v in nilai.items():
        st.session_state[kunci(f)] = v


def batang_z(label: str, z: float, teks: str = '') -> str:
    zc = max(-3.0, min(3.0, z))
    lebar = abs(zc) / 3 * 50
    kiri = 50 if zc >= 0 else 50 - lebar
    sisi = 'pos' if zc >= 0 else 'neg'
    return (f'<div class="nt-zrow"><div class="nt-zlab"><b>{esc(label)}</b><span>{esc(teks)}</span></div>'
            f'<div class="nt-ztrack"><i class="nt-zmid"></i>'
            f'<i class="nt-zbar {sisi}" style="left:{kiri:.1f}%;width:{lebar:.1f}%"></i></div>'
            f'<div class="nt-zval">{bertanda(z)}</div></div>')


SKALA = ('<div class="nt-scale"><span>−3 SD</span><span>rata-rata</span><span>+3 SD</span></div>')


def kepala_panel(judul: str, sub: str = '') -> str:
    return (f'<div class="nt nt-phead"><div class="nt-h2">{esc(judul)}</div>'
            + (f'<div class="nt-sub">{esc(sub)}</div>' if sub else '') + '</div>')


# ============================================================== sidebar
st.sidebar.markdown(
    '<div class="nt">'
    '<div class="nt-side-h">Tentang aplikasi</div>'
    '<div class="nt-side-t">Alat bantu untuk mengenali segmen satu profil karyawan memakai model '
    'K-Means yang sudah dilatih. Hasilnya adalah kemiripan pola, bukan penilaian karyawan.</div>'
    '<div class="nt-side-h">Cara memakai</div>'
    '<ol class="nt-steps"><li><span>Isi profil satu karyawan, atau pilih contoh cepat.</span></li>'
    '<li><span>Tekan <b>Tentukan segmen</b>.</span></li>'
    '<li><span>Baca nama segmen, ciri khas, dan saran tindakannya.</span></li></ol>'
    '<div class="nt-side-h">Berkas model</div>'
    '<div class="nt-side-t"><span class="nt-mono">model/model.pkl</span><br>'
    '<span class="nt-mono">model/scaler.pkl</span><br>'
    '<span class="nt-mono">model/fitur.pkl</span><br>'
    '<span class="nt-mono">model/segmen.json</span></div>'
    '<div class="nt-side-h">Kelompok 4</div>'
    f'<div class="nt-side-t">Dataset IBM HR ({angka(TOTAL)} baris). '
    + f"Himpunan fitur {esc(info.get('himpunan_fitur', '-'))}, "
      f"scikit-learn {esc(info.get('versi_sklearn', '-'))}.</div></div>",
    unsafe_allow_html=True,
)

# ============================================================ kepala halaman
st.markdown(
    '<div class="nt"><div class="nt-top"><div class="nt-brand">' + LOGO + '<div>Segmen<span>.</span></div></div>'
    '<div class="nt-crumb">Pembelajaran Mesin<em>/</em><b>Klastering K-Means</b></div>'
    '<div class="nt-chip"><i></i>Dataset IBM HR</div></div>'
    '<h1 class="nt-title">Segmentasi profil karyawan</h1>'
    '<div class="nt-lead">Isi profil <b>satu</b> karyawan. Aplikasi menunjukkan segmen yang paling mirip, '
    'ciri khas segmen itu, posisi nilai Anda dibanding rata-rata seluruh karyawan, dan saran tindakan.</div>'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="nt"><div class="nt-metrics">'
    f'<div class="nt-metric m0"><div class="nt-mlabel">Jumlah segmen</div><strong>{info["k"]}</strong>'
    f'<div class="nt-msub">ditetapkan lewat {esc(info.get("asal_keputusan", "keputusan kelompok"))}</div></div>'
    f'<div class="nt-metric m1"><div class="nt-mlabel">Silhouette Score</div>'
    f'<strong>{angka(info["silhouette"], 4)}</strong><div class="nt-msub">makin tinggi makin baik</div></div>'
    f'<div class="nt-metric m2"><div class="nt-mlabel">Davies-Bouldin</div>'
    f'<strong>{angka(info["davies_bouldin"], 4)}</strong><div class="nt-msub">makin kecil makin baik</div></div>'
    f'<div class="nt-metric m3"><div class="nt-mlabel">Data pelatihan</div>'
    f'<strong>{angka(TOTAL)}</strong><div class="nt-msub">karyawan · {len(fitur)} fitur</div></div>'
    '</div></div>',
    unsafe_allow_html=True,
)

for f in fitur:                                   # nilai awal isian (sekali saja)
    m = MASUKAN[f]
    st.session_state.setdefault(
        kunci(f), int(round(m['awal'])) if biner(m) else float(m['awal']))

tab_cek, tab_semua, tab_model = st.tabs(['Tentukan segmen', 'Semua segmen', 'Tentang model'])

klaster = None

# ======================================================= tab 1: tentukan segmen
with tab_cek:
    st.markdown(
        kepala_panel('Contoh cepat',
                     'Isi formulir dengan profil khas tiap segmen, lalu tekan Tentukan segmen. '
                     'Berguna untuk mencoba aplikasi.'),
        unsafe_allow_html=True)
    pilihan_cepat = [(f'Contoh Segmen {c}', profil_tipikal(c), f'contoh_{c}') for c in SEG]
    pilihan_cepat.append(('Nilai tengah data', nilai_tengah(), 'contoh_tengah'))
    for awal in range(0, len(pilihan_cepat), 4):
        potong = pilihan_cepat[awal:awal + 4]
        baris = st.columns(len(potong))
        for kol, (teks, isi, kc) in zip(baris, potong):
            kol.button(teks, key=kc, on_click=terapkan, args=(isi,))

    with st.form('satu_kasus'):
        st.markdown(
            kepala_panel('Data satu karyawan',
                         'Isi semua kolom. Satuan dan rentang wajar tertulis di bawah tiap isian.'),
            unsafe_allow_html=True)
        kolom = st.columns(3)
        nilai = {}
        for i, f in enumerate(fitur):
            m = MASUKAN[f]
            with kolom[i % 3]:
                if biner(m):
                    pilih = st.selectbox(
                        bersih(m['label']),
                        options=[0, 1],
                        key=kunci(f),
                        format_func=lambda v: 'Tidak (0)' if v == 0 else 'Ya (1)',
                        help=KETERANGAN.get(f, m['label']),
                    )
                    nilai[f] = float(pilih)
                else:
                    langkah, fmt = pengaturan(m)
                    nilai[f] = st.number_input(
                        f"{m['label']} ({m['satuan']})",
                        min_value=float(m['min']),
                        max_value=float(m['maks']),
                        step=float(langkah),
                        format=fmt,
                        key=kunci(f),
                        help=KETERANGAN.get(f, m['label']),
                    )
                st.markdown(f'<div class="nt"><div class="nt-range">{esc(rentang_teks(m))}</div></div>',
                            unsafe_allow_html=True)
        kirim = st.form_submit_button('Tentukan segmen', type='primary')

    # ---------------------------------------------------------------- hasil
    if kirim:
        X = pd.DataFrame([nilai])[fitur]      # urutan kolom diambil dari fitur.pkl
        X_skala = scaler.transform(X)         # transform, BUKAN fit_transform
        klaster = int(model.predict(X_skala)[0])
        jarak = model.transform(X_skala)[0]   # jarak ke pusat tiap segmen

        c = str(klaster)
        jml = JUMLAH[c]
        saran = TINDAKAN.get(c, '')
        st.markdown(
            '<div class="nt"><div class="nt-result" style="background:' + warna(klaster) + '">'
            f'<div class="nt-resrow"><span class="nt-tag dark">Segmen {klaster}</span>'
            f'<span class="nt-tag">{angka(jml)} karyawan · {angka(jml / TOTAL * 100, 1)}% data pelatihan</span></div>'
            f'<div class="nt-name">{esc(NAMA[c])}</div>'
            + (f'<div class="nt-action"><b>Saran tindakan</b>{esc(saran)}</div>' if saran else '')
            + '</div></div>',
            unsafe_allow_html=True)

        # ciri khas segmen
        ciri = PROFIL[c].sort_values(key=abs, ascending=False).head(6)
        kiri_html = ''.join(
            batang_z(bersih(MASUKAN[f]['label']), float(v),
                     'di atas rata-rata' if v > 0 else 'di bawah rata-rata')
            for f, v in ciri.items())

        # posisi nilai pengguna
        posisi = []
        for f in fitur:
            m = MASUKAN[f]
            z = (nilai[f] - m['rata']) / m['sd'] if m['sd'] else 0.0
            posisi.append((bersih(m['label']), z, tampil_nilai(m, nilai[f])))
        posisi.sort(key=lambda t: abs(t[1]), reverse=True)
        kanan_html = ''.join(batang_z(lb, z, tx) for lb, z, tx in posisi[:6])

        st.markdown(
            '<div class="nt"><div class="nt-grid2">'
            '<div class="nt-panel"><div class="nt-phead"><div class="nt-h2">Ciri khas segmen ini</div>'
            '<div class="nt-sub">Simpangan rata-rata segmen terhadap rata-rata seluruh karyawan, '
            'dalam satuan simpangan baku (SD).</div></div>' + kiri_html + SKALA + '</div>'
            '<div class="nt-panel"><div class="nt-phead"><div class="nt-h2">Posisi nilai yang Anda isi</div>'
            '<div class="nt-sub">Berapa SD nilai Anda dari rata-rata seluruh karyawan. '
            'Positif berarti di atas rata-rata.</div></div>' + kanan_html + SKALA + '</div>'
            '</div></div>',
            unsafe_allow_html=True)

        # kedekatan ke tiap segmen
        invers = [1.0 / max(float(d), 1e-6) for d in jarak]
        jumlah_inv = sum(invers)
        baris_dekat = ''
        for n, (d, iv) in enumerate(zip(jarak, invers)):
            bagian = iv / jumlah_inv * 100
            baris_dekat += (
                f'<div class="nt-near{" on" if n == klaster else ""}">'
                f'<span class="nt-ico" style="background:{warna(n)}">{n}</span>'
                f'<div><div class="row"><b>{esc(NAMA[str(n)])}</b><span>{angka(bagian, 0)}%</span></div>'
                f'<div class="nt-track" role="img" aria-label="Kedekatan {angka(bagian, 0)} persen">'
                f'<i style="width:{bagian:.1f}%"></i></div>'
                f'<div class="nt-sub">jarak ke pusat segmen: {angka(d, 2)} SD</div></div></div>')
        st.markdown(
            '<div class="nt"><div class="nt-panel" style="margin-top:20px">'
            '<div class="nt-phead"><div class="nt-h2">Kedekatan ke tiap segmen</div>'
            '<div class="nt-sub">Makin kecil jarak, makin mirip. Persentase adalah kedekatan relatif '
            '(kebalikan jarak) di antara semua segmen, bukan peluang statistik.</div></div>'
            + baris_dekat + '</div>'
            f'<div class="nt-hint" style="margin-top:20px">{esc(info["keterbatasan"])}</div></div>',
            unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="nt"><div class="nt-hint">Isi profil karyawan di atas, lalu tekan tombol '
            '<b>Tentukan segmen</b> untuk melihat hasilnya.</div></div>',
            unsafe_allow_html=True)

# ======================================================== tab 2: semua segmen
with tab_semua:
    kartu = ''
    for c in SEG:
        jml = JUMLAH[c]
        saran = TINDAKAN.get(c, '')
        pilih = klaster is not None and int(c) == klaster
        kartu += (
            f'<div class="nt-seg{" on" if pilih else ""}">'
            f'<div class="nt-seg-h" style="background:{warna(c)}"><span>SEGMEN {c}</span>'
            + ('<span>← hasil Anda</span>' if pilih else '') + '</div>'
            '<div class="nt-seg-b">'
            f'<div class="nt-seg-n">{esc(NAMA[c])}</div>'
            f'<div><div class="nt-seg-c">{angka(jml)} karyawan · {angka(jml / TOTAL * 100, 1)}%</div>'
            f'<div class="nt-track"><i style="width:{jml / TOTAL * 100:.1f}%"></i></div></div>'
            + (f'<div class="nt-seg-a"><b>Saran tindakan</b>{esc(saran)}</div>' if saran else '')
            + '</div></div>')

    pita = ''.join(
        f'<i style="width:{JUMLAH[c] / TOTAL * 100:.2f}%;background:{warna(c)}">'
        f'{angka(JUMLAH[c] / TOTAL * 100, 0)}%</i>' for c in SEG)
    legenda = ''.join(
        f'<span style="--c:{warna(c)}">Segmen {c}</span>' for c in SEG)

    st.markdown(
        kepala_panel('Seluruh segmen',
                     'Nama segmen hasil interpretasi kelompok, bukan nomor otomatis. '
                     'Segmen yang cocok dengan isian Anda ditandai setelah Anda menekan Tentukan segmen.')
        + '<div class="nt"><div class="nt-panel" style="margin-bottom:20px">'
        '<div class="nt-h2">Sebaran karyawan</div>'
        f'<div class="nt-dist" role="img" aria-label="Sebaran karyawan per segmen">{pita}</div>'
        f'<div class="nt-legend">{legenda}</div></div>'
        f'<div class="nt-segs">{kartu}</div></div>',
        unsafe_allow_html=True)

    # tabel perbandingan profil (baris fitur, kolom segmen)
    kepala = ''.join(
        f'<th class="n{" sel" if klaster is not None and int(c) == klaster else ""}">Segmen {c}</th>'
        for c in SEG)
    isi = ''
    for f in fitur:
        sel = ''
        for c in SEG:
            z = float(PROFIL.loc[f, c])
            a = min(abs(z) / 1.6, 1.0) * 0.85
            lat = f'rgba(135,114,216,{a:.2f})' if z >= 0 else f'rgba(255,168,141,{a:.2f})'
            sel += f'<td class="n" style="background:{lat}">{bertanda(z)}</td>'
        isi += f'<tr><td class="k">{esc(bersih(MASUKAN[f]["label"]))}</td>{sel}</tr>'
    st.markdown(
        '<div class="nt"><div class="nt-panel" style="margin-top:20px">'
        '<div class="nt-phead"><div class="nt-h2">Perbandingan profil antarsegmen</div>'
        '<div class="nt-sub">Nilai dalam satuan simpangan baku terhadap rata-rata seluruh karyawan. '
        'Ungu pekat berarti jauh di atas rata-rata, oranye pekat berarti jauh di bawahnya.</div></div>'
        f'<div class="nt-scroll"><table class="nt-table"><thead><tr><th>Ciri</th>{kepala}</tr></thead>'
        f'<tbody>{isi}</tbody></table></div></div></div>',
        unsafe_allow_html=True)

# ======================================================== tab 3: tentang model
with tab_model:
    baris_masukan = ''
    for f in fitur:
        m = MASUKAN[f]
        baris_masukan += (
            f'<tr><td class="k">{esc(bersih(m["label"]))}<br><span class="nt-mono">{esc(f)}</span></td>'
            f'<td>{esc(m["satuan"])}</td>'
            f'<td class="n">{"0 atau 1" if biner(m) else esc(angka(m["min"]) + " – " + angka(m["maks"]))}</td>'
            f'<td class="keterangan">{esc(KETERANGAN.get(f, m["label"]))}</td></tr>')

    st.markdown(
        '<div class="nt"><div class="nt-panel">'
        '<div class="nt-phead"><div class="nt-h2">Masukan yang diminta aplikasi</div>'
        f'<div class="nt-sub">{len(fitur)} masukan, sama dengan jumlah dan urutan fitur model '
        f'(dibaca dari <span class="nt-mono">fitur.pkl</span>). Tidak ada nilai yang diisi otomatis '
        'di belakang layar.</div></div>'
        '<div class="nt-scroll"><table class="nt-table nt-wide"><thead><tr><th>Nama masukan</th><th>Satuan</th>'
        f'<th class="n">Rentang wajar</th><th>Keterangan</th></tr></thead><tbody>{baris_masukan}</tbody></table></div>'
        '<div class="nt-sub" style="margin-top:10px">Rentang wajar diambil dari data pelatihan setelah '
        'pembatasan pencilan. Nilai di luar rentang ditolak formulir.</div></div>'

        '<div class="nt-grid2">'
        '<div class="nt-panel"><div class="nt-phead"><div class="nt-h2">Cara membaca keluaran</div></div>'
        '<ul class="nt-list">'
        '<li><b>Nama segmen</b>: kelompok karyawan yang polanya paling dekat dengan isian Anda.</li>'
        '<li><b>Saran tindakan</b>: langkah HR yang cocok untuk segmen itu.</li>'
        '<li><b>Ciri khas</b>: seberapa jauh rata-rata segmen dari rata-rata seluruh karyawan, dalam SD.</li>'
        '<li><b>Posisi nilai Anda</b>: seberapa jauh isian Anda dari rata-rata seluruh karyawan, dalam SD.</li>'
        '<li><b>Kedekatan</b>: jarak isian Anda ke pusat tiap segmen.</li></ul></div>'

        '<div class="nt-panel"><div class="nt-phead"><div class="nt-h2">Model yang dibaca aplikasi</div></div>'
        '<div class="nt-scroll"><table class="nt-table"><tbody>'
        '<tr><td class="k">model/model.pkl</td><td>K-Means terlatih (pusat tiap segmen)</td></tr>'
        '<tr><td class="k">model/scaler.pkl</td><td>StandardScaler, dipakai dengan <span class="nt-mono">transform</span></td></tr>'
        '<tr><td class="k">model/fitur.pkl</td><td>Nama dan urutan fitur</td></tr>'
        '<tr><td class="k">model/segmen.json</td><td>Nama, profil, saran tindakan, label dan satuan</td></tr>'
        f'<tr><td class="k">Jumlah segmen</td><td>k = {info["k"]}, ditetapkan lewat '
        f'{esc(info.get("asal_keputusan", "keputusan kelompok"))}</td></tr>'
        f'<tr><td class="k">Himpunan fitur</td><td>{esc(info.get("himpunan_fitur", "-"))} ({len(fitur)} fitur)</td></tr>'
        f'<tr><td class="k">Stabilitas (ARI)</td><td>{angka(info.get("ari_rata_rata", 0), 3)} pada pergantian seed</td></tr>'
        f'<tr><td class="k">scikit-learn</td><td>{esc(info.get("versi_sklearn", "-"))} (sama dengan saat pelatihan)</td></tr>'
        '</tbody></table></div></div></div>'

        '<div class="nt-hint" style="margin-top:20px"><b>Keterbatasan.</b> '
        f'{esc(info["keterbatasan"])}</div></div>',
        unsafe_allow_html=True)

st.markdown(
    '<div class="nt"><div class="nt-foot">Kelompok 4 · Pembelajaran Mesin (INF62325) · '
    'S1 Informatika, UIN Siber Syekh Nurjati Cirebon</div></div>',
    unsafe_allow_html=True)