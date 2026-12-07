# Proyek Akhir Pembelajaran Mesin — Kelompok 4

**Mata Kuliah:** Pembelajaran Mesin (INF62325)  
**Program Studi:** S1 Informatika, FITK, UIN Siber Syekh Nurjati Cirebon  
**Kelas:** 5B  
**Paket Dataset:** 5B-4 — IBM HR Employee Attrition  
**Metode:** Klastering (K-Means)  
**Tautan Aplikasi Web:** [https://kmeans-ibmhr-kelompok4.streamlit.app](https://kmeans-ibmhr-kelompok4.streamlit.app)

---

## 1. Deskripsi Proyek

Repositori ini mendokumentasikan pengerjaan proyek akhir mata kuliah Pembelajaran Mesin (Cabang C — Klastering K-Means) untuk melakukan **segmentasi profil karyawan** berdasarkan karakteristik individu, pengalaman kerja, kompensasi, kepuasan kerja, dan status lembur pada dataset *IBM HR Analytics Employee Attrition & Performance*.

**Rumusan pertanyaan analitik:** *Berapa kelompok alami karyawan yang dapat dibentuk berdasarkan karakteristik pekerjaan dan pengalaman kerja, serta bagaimana profil dan rekomendasi tindakan untuk masing-masing kelompok?*

---

## 2. Anggota Kelompok dan Pembagian Varian

Seluruh anggota mengerjakan tahap penyiapan data (Pertemuan 12), perbandingan kriteria & pemilihan fitur (Bagian 5), penyimpanan model, pengembangan aplikasi web, serta pelaporan secara bersama. Tahap eksperimen tiga varian dikerjakan masing-masing anggota secara mandiri di atas `Pertemuan_12_Penyiapan_Data/data/data_bersih.csv`, penskalaan (`StandardScaler`), dan nilai acak (`SEED = 42`) yang sama.

| Anggota | NIM | Varian | Kriteria & Fokus Pengerjaan | Notebook |
| :--- | :--- | :--- | :--- | :--- |
| Noval Adrian | 2488010018 | Varian 1 — Penentuan k | **Metode Elbow (Inertia)** untuk k = 2 sampai 10 dan penentuan titik siku (jarak tegak lurus terjauh) | `Pertemuan_13_Varian_Opsi_B/P13_Anggota_1_Varian_Elbow.ipynb` |
| Faqih Huddin SM. | 2488010061 | Varian 2 — Validasi k | **Silhouette Score** untuk k = 2 sampai 10 beserta diagram silhouette per sampel | `Pertemuan_13_Varian_Opsi_B/P13_Anggota_2_Varian_Silhouette.ipynb` |
| Irfan Mubarok | 2488010075 | Varian 3 — Validasi k | **Davies-Bouldin Index** untuk k = 2 sampai 10 dengan pemeriksa silang Calinski-Harabasz | `Pertemuan_13_Varian_Opsi_B/P13_Anggota_3_Varian_Davies_Bouldin.ipynb` |
| Kelompok 4 | - | Bagian 5 — Evaluasi & Fitur | Perbandingan tiga kriteria penentuan k dan pemilihan himpunan fitur final | `Pertemuan_13_Varian_Opsi_B/P13_Kelompok_Perbandingan_dan_Fitur.ipynb` |
| Kelompok 4 | - | Bagian 6–7 — Model Final & Aplikasi Web | Penyimpanan model (`joblib`), penamaan segmen, aplikasi Streamlit, dan publikasi | `Pertemuan_14_Aplikasi_Web/Pertemuan_14_Aplikasi_Web_Kelompok4.ipynb` |

---

## 3. Dataset

Dataset yang digunakan adalah **IBM HR Analytics Employee Attrition & Performance**, yaitu dataset sintetis sumber terbuka mengenai atribut demografi dan pekerjaan karyawan.

* **Sumber Kaggle:** [IBM HR Analytics Employee Attrition](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)
* **Slug `kagglehub`:** `pavansubhasht/ibm-hr-analytics-attrition-dataset`
* **Ukuran data mentah (`Pertemuan_12_Penyiapan_Data/data/raw.csv`):** 1.470 baris dan 35 kolom
* **Unit analisis:** Satu baris mewakili **satu orang karyawan unik** (terverifikasi dari 1.470 nilai unik pada `EmployeeNumber` dan 0 baris duplikat).
* **Ukuran data bersih (`Pertemuan_12_Penyiapan_Data/data/data_bersih.csv`):** 1.470 baris dan 13 kolom (1 kolom identitas teks `EmployeeNumber` berformat `EMP_*` + 12 fitur numerik/ordinal/biner kandidat klastering).

**12 Fitur Kandidat Segmentasi:**
`Age`, `MonthlyIncome`, `TotalWorkingYears`, `YearsAtCompany`, `YearsSinceLastPromotion`, `NumCompaniesWorked`, `DistanceFromHome`, `JobSatisfaction`, `EnvironmentSatisfaction`, `WorkLifeBalance`, `JobInvolvement`, dan `OverTime_Yes`.

> **Catatan:** Variabel `Attrition` tidak disertakan sebagai fitur pembentuk klaster karena merupakan label status keluar/bertahannya karyawan; atribut tersebut bersama kolom kategori lain (`Department`, `JobRole`, `JobLevel`, dll.) hanya dipakai sebagai konteks deskriptif setelah segmen terbentuk.

---

## 4. Pernyataan Urutan Kerja (Progres 1 — Penyiapan Data)

> Pada cabang klastering tidak ada pemisahan data latih dan data uji, karena tidak ada label target yang diuji. Pembersihan dilakukan satu kali atas seluruh 1.470 baris data: pemeriksaan duplikat (0 baris dibuang), pemisahan kolom identitas `EmployeeNumber` (diformat sebagai teks `EMP_*` agar tidak terbaca sebagai fitur numerik), pembuangan tiga kolom konstan (`EmployeeCount`, `StandardHours`, `Over18`), konversi biner `OverTime` menjadi `OverTime_Yes` (0/1), pemilihan 12 fitur kandidat sesuai proposal (dengan menyisihkan label `Attrition`, atribut kategori interpretasi, tiga kolom tarif tak terverifikasi, serta `JobLevel` yang berkorelasi 0,950 dengan `MonthlyIncome`), pemeriksaan nilai hilang (0 nilai diimputasi), lalu pembatasan pencilan (*clipping*) dengan IQR 1,5 pada 440 nilai ekstrem di 5 fitur numerik tanpa menghapus baris observasi. Hasilnya disimpan sebagai `Pertemuan_12_Penyiapan_Data/data/data_bersih.csv` (1.470 baris, 12 fitur numerik + 1 kolom identitas teks) dan dipakai ketiga varian apa adanya. Penskalaan tidak dilakukan pada tahap pembersihan, melainkan di dalam tiap varian dan sekali lagi saat model final dilatih: `StandardScaler` di-*fit* satu kali pada data bersih, lalu disimpan sebagai `scaler.pkl` dan dipakai aplikasi web dengan `transform`, bukan `fit_transform`.

**Mengapa urutan kerja berbeda dari cabang klasifikasi?**  
Pada klasifikasi (k-NN, Naive Bayes), urutan wajibnya adalah bersihkan data, pisahkan data latih dan uji, lalu skalakan agar statistik data uji tidak bocor ke pelatihan. Pada klastering tanpa label tidak ada pemisahan latih-uji; pembersihan dilakukan sekali atas seluruh data, dan yang dijaga adalah **kesamaan perlakuan serta skala antara notebook dan aplikasi web**.

### Ringkasan Hasil Eksplorasi & Pembersihan

Sumber: [Notebook Pertemuan 12](Pertemuan_12_Penyiapan_Data/Pertemuan_12_Penyiapan_Data.ipynb).

* **Nilai hilang & duplikat:** 0 sel kosong (0 nilai diimputasi) dan 0 baris duplikat identik (0 pengulangan `EmployeeNumber`).
* **Perbedaan skala antarfitur:** Terjauh antara `MonthlyIncome` (min 1.009, max 19.999, std 4.707,96) dan `OverTime_Yes` (min 0, max 1, std 0,45), dengan rasio nilai maksimum **19.999 kali** (rasio standar deviasi **10.448 kali**) sehingga penskalaan wajib diterapkan saat pemodelan.
* **Korelasi tinggi (di atas 0,90):** Ditemukan 1 pasangan pada data mentah, yaitu `JobLevel` dan `MonthlyIncome` (korelasi 0,950); `JobLevel` telah disisihkan ke bahan interpretasi sehingga tidak ada fitur kembar pada 12 fitur kandidat.
* **Pembatasan pencilan (IQR 1,5 — total 440 nilai dibatasi tanpa menghapus baris):**
  * `MonthlyIncome`: 114 nilai (7,76%) — batas atas 16.581,0
  * `YearsSinceLastPromotion`: 107 nilai (7,28%) — batas atas 7,5
  * `YearsAtCompany`: 104 nilai (7,07%) — batas atas 18,0
  * `TotalWorkingYears`: 63 nilai (4,29%) — batas atas 28,5
  * `NumCompaniesWorked`: 52 nilai (3,54%) — batas atas 8,5
* **Bukti visualisasi EDA:** Tersimpan di `gambar/eda_distribusi.png` dan `gambar/eda_korelasi.png`.

---

## 5. Perbandingan Tiga Kriteria & Pemilihan Model

### Perbandingan Tiga Kriteria Penentuan k

Ketiga varian memakai himpunan fitur dan penskalaan yang sama, sehingga yang dibandingkan benar-benar kriteria pemilihan k.

| Varian   | Dikerjakan   | Kriteria             | Cara memilih             |   k terpilih |   Silhouette |   Davies-Bouldin |   Inertia |
|:---------|:-------------|:---------------------|:-------------------------|-------------:|-------------:|-----------------:|----------:|
| Varian 1 | Anggota 1    | Metode Elbow         | titik siku kurva inertia |            5 |       0.1126 |           2.2237 |   11924.1 |
| Varian 2 | Anggota 2    | Silhouette Score     | nilai tertinggi          |            2 |       0.2003 |           2.0103 |   14665.1 |
| Varian 3 | Anggota 3    | Davies-Bouldin Index | nilai terendah           |            2 |       0.2003 |           2.0103 |   14665.1 |

**k yang dipakai untuk model final: 3** (ditetapkan kelompok lewat K_KELOMPOK (usulan otomatis: 2)).

> Kolom Inertia tidak dibandingkan antarbaris dengan k berbeda, karena inertia selalu turun ketika k bertambah.

### Pemilihan Himpunan Fitur Final (k = 3)

| Metrik | Himpunan A (12 fitur lengkap) | Himpunan B (6 fitur tersaring) |
| :--- | :---: | :---: |
| Jumlah fitur | 12 | 6 |
| Silhouette Score | 0,1274 | **0,3092** (`+0,1818`) |
| Davies-Bouldin Index | 2,2982 | **1,2465** |
| Inertia | 13.535,94 | 4.747,69 |

**6 Fitur Final (Himpunan B):** `Age`, `MonthlyIncome`, `TotalWorkingYears`, `YearsAtCompany`, `YearsSinceLastPromotion`, dan `OverTime_Yes`.

### Kesimpulan Pemilihan Model

**1. Penetapan k dan dasar pemilihannya.** Model final kelompok ditetapkan memakai **k = 3** melalui keputusan kelompok (`K_KELOMPOK = 3`), alih-alih mengikuti usulan otomatis `k = 2` dari suara mayoritas dua kriteria. Pada data 12 fitur awal, `k = 2` hanya membelah karyawan menjadi dua kutub besar berdasarkan senioritas sehingga terlalu kasar untuk menyusun rekomendasi tindakan HR yang spesifik, sementara `k = 5` memberi Silhouette 0,1126 (lebih rendah dari 0,1274 pada `k = 3`). Nilai `k = 3` dipilih bukan karena memiliki Silhouette tertinggi, melainkan karena merupakan jumlah segmen paling ringkas di atas dua yang sudah memunculkan pembeda operasional dari sisi beban kerja lembur pada kelompok junior-menengah, dengan tidak ada segmen yang terlalu kecil: Klaster 0 sebanyak 801 karyawan (54,5%, junior-menengah tanpa lembur), Klaster 1 sebanyak 343 karyawan (23,3%, senior berpendapatan dan masa kerja tinggi), serta Klaster 2 sebanyak 326 karyawan (22,2%, junior-menengah dengan status lembur tinggi).

**2. Kesepakatan ketiga kriteria dan penyebab perbedaannya.** Ketiga kriteria pada 12 fitur awal tidak sepenuhnya sepakat: Varian 2 (Silhouette Score = 0,2003) dan Varian 3 (Davies-Bouldin Index = 2,0103) sama-sama menunjuk `k = 2`, sedangkan Varian 1 (Metode Elbow) menunjuk `k = 5` pada kurva inertia yang melandai tumpul (inertia 11.924,13; Silhouette pendukung 0,1126). Pemeriksa silang Calinski-Harabasz pada Varian 3 juga memuncak di `k = 2` (297,8), tetapi nilainya turun terus dari `k = 2` sampai `k = 10` (ke 120,1) — pola yang lazim muncul pada data berstruktur lemah — sehingga tidak menjadi konfirmasi independen bagi `k = 2`. Perbedaan hasil ini wajar karena yang diukur berbeda: Elbow hanya menilai kerapatan di dalam klaster (inertia) yang selalu turun ketika `k` naik sehingga jarak tegak lurus terjauh cenderung jatuh di tengah rentang uji, sedangkan Silhouette (berbasis jarak per baris ke klaster tetangga) dan Davies-Bouldin (berbasis rasio sebaran klaster terhadap jarak antarpusat) sama-sama menghukum klaster yang batasnya rapat sehingga pada data berstruktur lemah cenderung memuncak di `k = 2`.

**3. Himpunan fitur final, perubahan metrik, dan batasan pembacaannya.** Pada `k = 3`, kelompok memilih **Himpunan Fitur B (6 fitur)**: `Age`, `MonthlyIncome`, `TotalWorkingYears`, `YearsAtCompany`, `YearsSinceLastPromotion`, dan `OverTime_Yes`. Saringan pertama tidak menemukan pasangan fitur kembar (r > 0,9), sedangkan saringan kedua membuang enam fitur yang simpangannya di bawah 0,25 simpangan baku antarklaster (`WorkLifeBalance`, `JobInvolvement`, `DistanceFromHome`, `JobSatisfaction`, `EnvironmentSatisfaction`, dan `NumCompaniesWorked`). Setelah penyaringan, Silhouette naik dari 0,1274 menjadi 0,3092 (+0,1818, masuk kategori struktur lemah namun masih dapat dipertanggungjawabkan pada rentang 0,25–0,50) dan Davies-Bouldin turun dari 2,2982 menjadi 1,2465 (pemisahan sedang, 0,8–1,5). Kenaikan skor ini tetap perlu dibaca secara hati-hati karena empat keterbatasan: pertama, pembuangan fitur datar dilakukan berdasarkan klaster yang dibentuk dari fitur yang sama sehingga kenaikan Silhouette memang hampir pasti terjadi secara mekanis; kedua, `OverTime_Yes` bersifat biner (0/1) yang setelah distandarisasi langsung membelah kelompok non-senior ke dua kutub tajam (-0,63 sd dan +1,59 sd); ketiga, pada proyeksi PCA 2D (PC1 dan PC2, 66,8% varians), Klaster 0 dan Klaster 2 tampak tumpang tindih karena pemisah utamanya (lembur) paling besar termuat di PC3 yang tidak ditampilkan. Pada PC1 vs PC3 keduanya tampak jauh lebih terpisah, sedangkan batas Klaster 1 dengan dua klaster lain memang menyambung: Silhouette rata-rata untuk Klaster 0, 1, dan 2 berturut-turut adalah 0,36; 0,18; dan 0,32, dengan seluruh 80 baris negatif (5,4% dari seluruh data) berada di Klaster 1, sehingga batas segmen senior paling tidak tegas. Keempat, dataset IBM HR bersifat sintetis sehingga tiga segmen ini adalah pembagian praktis berbasis fitur, bukan kelompok alami yang terpisah tegas.

**4. Konsekuensi yang dikorbankan.** Memilih `k = 3` dengan Himpunan Fitur B membawa dua pengorbanan utama. Dari sisi evaluasi pada himpunan 12 fitur awal, kelompok melepaskan pilihan otomatis dua kriteria (`k = 2`) yang secara matematis memiliki Silhouette lebih tinggi (0,2003 dibanding 0,1274 pada `k = 3`) dan Davies-Bouldin lebih rendah (2,0103 dibanding 2,2982) demi memperoleh pembeda segmen yang lebih berguna untuk tindakan HR. Dari sisi fitur dan aplikasi web, pembuangan enam fitur datar membuat aplikasi tidak lagi menangkap dimensi persepsi kepuasan (kerja, lingkungan, keseimbangan kerja-hidup, keterlibatan), jarak rumah ke kantor, maupun riwayat jumlah perusahaan sebelumnya, sehingga penentuan segmen karyawan sepenuhnya bergantung pada usia, kompensasi, masa kerja/promosi, dan status lembur.

### Model Final dan Tafsiran Segmen (Pertemuan 14)

Pada tahap final, model dilatih kembali menggunakan Himpunan Fitur B (6 fitur: `Age`, `MonthlyIncome`, `TotalWorkingYears`, `YearsAtCompany`, `YearsSinceLastPromotion`, dan `OverTime_Yes`) dengan `k = 3`, `StandardScaler`, serta `KMeans` (`SEED = 42`, `n_init = 20`). Hasil evaluasi tetap konsisten dengan Bagian 5, yaitu Silhouette Score sebesar 0,3092, Davies-Bouldin Index sebesar 1,2465, serta stabilitas penuh terhadap variasi seed (rata-rata ARI = 1,000 pada empat seed uji). Artefak model disimpan melalui `joblib` ke `model/model.pkl`, `model/scaler.pkl`, dan `model/fitur.pkl`, sementara nama segmen, profil rata-rata, dan rekomendasi tindakan dicatat di `model/segmen.json`. Pada aplikasi web, data masukan pengguna ditransformasikan memakai `scaler.transform` (bukan `fit_transform`) dengan urutan fitur yang mengacu langsung pada `fitur.pkl`.

| Segmen | Nama | Anggota | Ciri utama (simpangan terhadap rata-rata seluruh data) | Rata-rata nilai fitur setelah praproses (sebelum standardisasi) |
| :--- | :--- | :--- | :--- | :--- |
| 0 | Karyawan masa kerja awal-menengah tanpa lembur | 801 (54,5%) | Lembur −0,63 sd; pengalaman kerja −0,43 sd; pendapatan −0,42 sd | Usia 34,2 tahun; pengalaman 8,0 tahun; pendapatan 4.521; lembur 0% |
| 1 | Karyawan senior berpengalaman dengan pendapatan tinggi | 343 (23,3%) | Pengalaman kerja +1,39 sd; pendapatan +1,34 sd; lama di perusahaan +1,09 sd; usia +0,93 sd; jeda promosi +0,88 sd | Usia 45,4 tahun; pengalaman 21,2 tahun; pendapatan 12.182; lembur 26% |
| 2 | Karyawan masa kerja awal-menengah dengan beban lembur | 326 (22,2%) | Lembur +1,59 sd; pengalaman kerja −0,40 sd; pendapatan −0,37 sd | Usia 34,8 tahun; pengalaman 8,2 tahun; pendapatan 4.762; lembur 100% |

Segmen 0 dan Segmen 2 mempunyai karakteristik usia, pengalaman kerja, dan pendapatan yang berdekatan, sehingga faktor pembeda utamanya terletak pada status lembur (0% berbanding 100%). Di sisi lain, Segmen 1 menghimpun karyawan senior berpendapatan dan masa kerja tinggi, dengan batas pemisahan terhadap dua segmen lainnya tergolong paling lemah (sebagaimana dicatat pada nilai Silhouette per klaster di Kesimpulan Pemilihan Model). Nilai `MonthlyIncome` dipertahankan sesuai satuan asli dataset tanpa konversi mata uang, dan saran tindakan masing-masing segmen dimuat oleh aplikasi dari kunci `tindakan_disarankan` pada `model/segmen.json`.

---

## 6. Struktur Repositori

~~~text
Kelompok-4_K-Means_IBM-HR-Employee-Attrition/
├── app.py                               # [P14] Aplikasi web Streamlit (di akar)
├── requirements.txt                     # [P14] Daftar pustaka (scikit-learn==1.6.1)
├── alat.py                              # [P14] Salinan modul bersama (identik dengan versi P12)
├── README.md
├── .streamlit/                          # Konfigurasi tema antarmuka Streamlit
│   └── config.toml                      #   Pengaturan tema warna dan font aplikasi
├── assets/                              # Aset tampilan dan ilustrasi aplikasi web
│   ├── style.css                        #   Stylesheet kustom antarmuka aplikasi
│   └── illustrations/                   #   Ilustrasi lokal header dan profil segmen
│       ├── hero_segmentation.svg        #     Ilustrasi header segmentasi K-Means
│       ├── segmen_0.webp                #     Ilustrasi profil Segmen 0
│       ├── segmen_1.webp                #     Ilustrasi profil Segmen 1
│       └── segmen_2.webp                #     Ilustrasi profil Segmen 2
├── model/                               # [P14] Model final
│   ├── model.pkl                        #   Model K-Means terlatih
│   ├── scaler.pkl                       #   StandardScaler terlatih
│   ├── fitur.pkl                        #   Daftar dan urutan 6 fitur
│   └── segmen.json                      #   Nama segmen, profil, label/satuan, saran tindakan
├── data/
│   ├── kamus_data.csv                   # Dokumentasi arti, satuan, dan peran 33 kolom
│   ├── keputusan_k.json                 # [P13] Keputusan k final kelompok
│   ├── tabel_perbandingan.md            # [P13] Tabel perbandingan 3 kriteria
│   ├── tabel_perbandingan.csv           # [P13] Versi CSV tabel perbandingan
│   ├── pemilihan_fitur.json             # [P13] Keputusan himpunan fitur final
│   ├── hasil_klaster.csv                # [P14] Data 6 fitur + nomor klaster + nama segmen
│   └── contoh_nilai_masukan.csv         # [P14] Contoh isian untuk menguji formulir
├── gambar/
│   ├── eda_distribusi.png               # [P12] Histogram 12 fitur kandidat
│   ├── eda_korelasi.png                 # [P12] Heatmap korelasi 12 fitur kandidat
│   ├── varian1_elbow.png                # [P13] Kurva Elbow (Anggota 1)
│   ├── varian2_silhouette.png           # [P13] Grafik & diagram Silhouette (Anggota 2)
│   ├── varian3_davies_bouldin.png       # [P13] Grafik Davies-Bouldin & CH (Anggota 3)
│   ├── pemilihan_fitur.png              # [P13] Perbandingan fitur & PCA klaster
│   └── pemilihan_fitur_tambahan.png     # [P13] PCA PC1-PC2, PC1-PC3, dan heatmap profil klaster
├── Pertemuan_12_Penyiapan_Data/
│   ├── data/
│   │   ├── raw.csv                      # [P12] Salinan mentah dari Kaggle (tidak pernah diubah)
│   │   └── data_bersih.csv              # [P12] Data bersih bersama (1.470 x 13)
│   ├── Pertemuan_12_Penyiapan_Data.ipynb  # [P12] Penyiapan data & EDA (Colab)
│   └── alat.py                          # [P12] Modul bersama ketiga varian
├── Pertemuan_13_Varian_Opsi_B/
│   ├── P13_Anggota_1_Varian_Elbow.ipynb          # Varian 1 (Noval)
│   ├── P13_Anggota_2_Varian_Silhouette.ipynb     # Varian 2 (Faqih)
│   ├── P13_Anggota_3_Varian_Davies_Bouldin.ipynb # Varian 3 (Irfan)
│   ├── P13_Kelompok_Perbandingan_dan_Fitur.ipynb # Bagian 5 (Kelompok)
│   └── varian1.json  varian2.json  varian3.json  # Hasil tiap varian
├── Pertemuan_14_Aplikasi_Web/
│   └── Pertemuan_14_Aplikasi_Web_Kelompok4.ipynb # [P14] Model final dan aplikasi web (Bagian 6-7)
├── notebook/
│   └── 01_eksplorasi.ipynb              # Eksplorasi awal (arsip)
└── laporan/
    └── proposal.pdf                     # Proposal proyek akhir
~~~

> Catatan: selama pengerjaan di Google Drive, folder kerja memakai struktur `data/`, `gambar/`, dan `model/` yang diakses secara relatif oleh `alat.py` serta notebook. Pada repositori GitHub, `app.py`, `requirements.txt`, dan folder `model/` diletakkan langsung di direktori akar agar dapat dibaca oleh aplikasi Streamlit, sedangkan berkas notebook dikelompokkan berdasarkan pertemuan.

*(Penanda `[P12]`, `[P13]`, dan `[P14]` menunjukkan tahap pertemuan penyusunan masing-masing berkas.)*

---

## 7. Cara Menjalankan

### Menjalankan Notebook Penyiapan Data (Google Colab)
1. Buka `Pertemuan_12_Penyiapan_Data/Pertemuan_12_Penyiapan_Data.ipynb` di Google Colaboratory, lalu pilih **File > Save a copy in Drive**.
2. Jalankan **Bagian 0 (Persiapan)** untuk menghubungkan Google Drive (`MyDrive/ProyekML_KlasteringKMeans`), memuat pustaka, dan menulis modul bersama `alat.py`.
3. Jalankan **Bagian 1 (Sel 1.1–1.8)** secara berurutan. Dataset diunduh otomatis melalui `kagglehub` (`pavansubhasht/ibm-hr-analytics-attrition-dataset`), dibersihkan, lalu disimpan ke folder Drive bersama sebagai `data/raw.csv`, `data/data_bersih.csv`, `gambar/eda_distribusi.png`, dan `gambar/eda_korelasi.png`.
4. Versi pustaka utama yang dicatat saat eksekusi di Colab: `scikit-learn == 1.6.1`.

### Menjalankan Aplikasi Web
Aplikasi web sudah dapat diakses langsung tanpa perlu login di **https://kmeans-ibmhr-kelompok4.streamlit.app**. Pengguna cukup memasukkan profil satu karyawan (usia, pendapatan bulanan, total pengalaman kerja, lama bekerja di perusahaan, lama sejak promosi terakhir, dan status lembur) untuk melihat segmen yang paling sesuai, karakteristik segmen, posisi nilai terhadap rata-rata data, serta rekomendasi tindakan.

Untuk menjalankan aplikasi secara lokal (disarankan menggunakan Python 3.12):
1. Klon repositori ini dan masuk ke folder akar proyek melalui terminal.
2. Pasang seluruh dependensi: `pip install -r requirements.txt`
3. Jalankan server Streamlit: `python -m streamlit run app.py`
4. Akses `http://localhost:8501` melalui peramban.

Catatan publikasi: aplikasi dideploy di Streamlit Community Cloud dari branch `main` dengan berkas utama `app.py` pada lingkungan Python 3.12. Versi `scikit-learn` pada `requirements.txt` (`1.6.1`) sengaja disesuaikan dengan versi saat pelatihan model agar berkas `.pkl` dapat dimuat dengan aman tanpa kendala kompatibilitas.

---

## 8. Batasan dan Catatan

* Dataset bersifat **sintetis** untuk keperluan pembelajaran; hasil segmentasi bersifat deskriptif dan tidak merepresentasikan kondisi aktual perusahaan tertentu.
* Beberapa atribut kepuasan (`JobSatisfaction`, `EnvironmentSatisfaction`, `WorkLifeBalance`, `JobInvolvement`) berskala ordinal 1–4 yang diperlakukan numerik dalam perhitungan jarak K-Means.
* Mata uang `MonthlyIncome` dan satuan jarak `DistanceFromHome` mengikuti nilai asli dataset tanpa asumsi konversi satuan.
