# Proyek Akhir Pembelajaran Mesin — Kelompok 4

**Mata Kuliah:** Pembelajaran Mesin (INF62325)  
**Program Studi:** S1 Informatika, FITK, UIN Siber Syekh Nurjati Cirebon  
**Kelas:** 5B  
**Paket Dataset:** 5B-4 — IBM HR Employee Attrition  
**Metode:** Klastering (K-Means)  
**Tautan Aplikasi Web:** *(Belum tersedia — dijadwalkan pada Pertemuan 14–15)*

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

### Ringkasan Hasil Eksplorasi & Pembersihan (`01_penyiapan_data.ipynb`)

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



---

## 6. Struktur Repositori

~~~text
Kelompok-4_K-Means_IBM-HR-Employee-Attrition/
├── README.md
├── laporan/
│   └── proposal.pdf                     # Proposal proyek akhir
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
│   ├── varian1.json  varian2.json  varian3.json  # Hasil tiap varian
│   └── model.pkl, scaler.pkl, fitur.pkl, segmen.json  # [P14] model final (menyusul)
├── data/
│   ├── kamus_data.csv                   # Dokumentasi arti, satuan, dan peran 33 kolom
│   ├── keputusan_k.json                 # [P13] Keputusan k final kelompok
│   ├── tabel_perbandingan.md            # [P13] Tabel perbandingan 3 kriteria
│   ├── tabel_perbandingan.csv           # [P13] Versi CSV tabel perbandingan
│   └── pemilihan_fitur.json             # [P13] Keputusan himpunan fitur final
├── gambar/
│   ├── eda_distribusi.png               # [P12] Histogram 12 fitur kandidat
│   ├── eda_korelasi.png                 # [P12] Heatmap korelasi 12 fitur kandidat
│   ├── varian1_elbow.png                # [P13] Kurva Elbow (Anggota 1)
│   ├── varian2_silhouette.png           # [P13] Grafik & diagram Silhouette (Anggota 2)
│   ├── varian3_davies_bouldin.png       # [P13] Grafik Davies-Bouldin & CH (Anggota 3)
│   └── pemilihan_fitur.png              # [P13] Perbandingan fitur & PCA klaster
├── notebook/
│   └── 01_eksplorasi.ipynb              # Eksplorasi awal (arsip)
├── app.py                               # [P14] Aplikasi web segmentasi karyawan
└── requirements.txt                     # [P14] Daftar pustaka (scikit-learn==1.6.1)
~~~

> Catatan: folder kerja di Google Drive memakai struktur `data/`, `gambar/`, `model/` yang dibaca secara relatif oleh `alat.py`; struktur folder GitHub di atas mengikuti pohon luaran Pertemuan 12 dan 13.

*(Berkas bertanda `[P12]` telah selesai pada Progres 1; berkas `[P13]` dan `[P14]` ditambahkan pada pertemuan berikutnya.)*

---

## 7. Cara Menjalankan

### Menjalankan Notebook Penyiapan Data (Google Colab)
1. Buka `Pertemuan_12_Penyiapan_Data/Pertemuan_12_Penyiapan_Data.ipynb` di Google Colaboratory, lalu pilih **File > Save a copy in Drive**.
2. Jalankan **Bagian 0 (Persiapan)** untuk menghubungkan Google Drive (`MyDrive/ProyekML_KlasteringKMeans`), memuat pustaka, dan menulis modul bersama `alat.py`.
3. Jalankan **Bagian 1 (Sel 1.1–1.8)** secara berurutan. Dataset diunduh otomatis melalui `kagglehub` (`pavansubhasht/ibm-hr-analytics-attrition-dataset`), dibersihkan, lalu disimpan ke folder Drive bersama sebagai `data/raw.csv`, `data/data_bersih.csv`, `gambar/eda_distribusi.png`, dan `gambar/eda_korelasi.png`.
4. Versi pustaka utama yang dicatat saat eksekusi di Colab: `scikit-learn == 1.6.1`.

### Menjalankan Aplikasi Web
*(Petunjuk instalasi dan perintah menjalankan `app.py` akan ditambahkan pada Pertemuan 14 setelah model final disimpan.)*

---

## 8. Batasan dan Catatan

* Dataset bersifat **sintetis** untuk keperluan pembelajaran; hasil segmentasi bersifat deskriptif dan tidak merepresentasikan kondisi aktual perusahaan tertentu.
* Beberapa atribut kepuasan (`JobSatisfaction`, `EnvironmentSatisfaction`, `WorkLifeBalance`, `JobInvolvement`) berskala ordinal 1–4 yang diperlakukan numerik dalam perhitungan jarak K-Means.
* Mata uang `MonthlyIncome` dan satuan jarak `DistanceFromHome` mengikuti nilai asli dataset tanpa asumsi konversi satuan.
