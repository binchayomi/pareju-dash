# Dashboard Pareju — bahan pembuat

Dashboard BCP Parepare & BCP Mamuju (GT, MT, MDS). `index.html` di root repo adalah file yang tayang di GitHub Pages: satu file mandiri berisi data + kode.

## Isi folder `build/`
| File | Fungsi |
|---|---|
| `template.html` | Kerangka halaman + CSS (gaya Modern Clean versi ringkas). Berisi penanda `/*__PJ_DATA__*/` dan `/*__PJ_APP__*/`. |
| `app.js` | Seluruh mesin hitung, tampilan, dan mesin PDF (tanpa library luar). |
| `assemble.py` | Merakit `index.html` dari `data.json` + `template.html` + `app.js`. |
| `extract.py` | Mengambil `data.json` dari `index.html` yang sedang tayang. |
| `update_sales.py` | Menambah/mengganti satu bulan dari Excel "DATABASE SO" (update belum closing atau closing) ke `data.json`, plus baris CSV untuk Database Penjualan Pareju. |
| `remap_sales.py` | Atribusi salesman (lihat aturan di bawah). Dijalankan ke data mentah sebelum dirakit. |

```
python3 build/extract.py index.html data.json          # data yang tayang sekarang
python3 build/assemble.py data.json index.html         # rakit ulang
```
`extract` lalu `assemble` tanpa perubahan menghasilkan file yang identik byte per byte.

## Alur update bulanan
1. Pengguna mengirim file penjualan (Sales/MDS) bulan baru lewat chat atau folder yang terhubung.
2. Cocokkan total per cabang (omzet gross, retur, net, EA) dengan angka kontrol di file sumber; laporkan selisih sebelum lanjut.
3. Gabungkan ke "Database Penjualan Pareju" (artifact Claude, CSV transaksi + manifest.json), tanpa duplikasi.
4. Bentuk ulang `data.json` (skema di bawah), jalankan `remap_sales.py`, lalu `assemble.py`.
5. Uji semua halaman dan semua tombol PDF di browser, lalu commit `index.html` + perubahan `build/`.

## Aturan data yang sudah diputuskan pengguna
- **Salesman (9 Nov 2026):** hanya 7 salesman aktif closing Okt 2026 — Parepare: Ahmad Zulhijjah, Andika Saputra, Chandra Ruspian, Nengsi Warsi, Retno Saputra; Mamuju: Muh Ansar, Rezki Akbar.
  **Semua** transaksi (termasuk antar salesman aktif) diatribusikan ke pemilik outlet saat ini menurut master FJP. AWALUDDIN di FJP = ANDIKA SAPUTRA. Outlet di luar FJP → salesman aktif dengan omzet terbesar di outlet itu 12 bulan terakhir, lalu sepanjang histori, lalu terbesar di kabupaten/cabang. `gtDaily` dibagi proporsional per salesman asal × bulan × merek.
- Filter cabang memakai cabang outlet. GT/MT mengikuti channel item. Omzet distributor = DPP net; MDS = Value valid. KPI aktivitas memakai Valid_Aktivitas = 1.
- EC/day YTD = ΣEC ÷ Σhari; Line/EA YTD = rata-rata rasio bulanan. HiLo target varian: Parepare ≥5, Mamuju ≥3. Nutrisari target ≥10 varian.
- NS Tea = 6 SKU (dikonfirmasi 9 Nov 2026): NS LEMON / PEACH / LYCHEE / ORANGE / BLACKCURRANT / APPLE TEA PLS 4PX40SX11G (flag `tea` di `items`). Refill 400G dan Mix 4 Rasa tidak termasuk.
- Retail Modern (11 Nov 2026) = 23 toko non klasifikasi pilihan pengguna. Parepare (13): CV Berkat Restu Bunda, CV Cahaya Mallusetasi, 77 Mart, CV Berkah Kita, 27 Mart, Misi Pasaraya Kota Barru, Prima Mart, Misi Pasaraya Sidrap, Koperasi DDI Mangkoso, Misi Pasaraya Madello, Andika Mart, CV Cahaya Ujung, Misi Pasaraya Pekkae. Mamuju (10): Goo Mart, Kupa One Mart Topoyo, Anugrah Topoyo, Sinar Belawa Maju, Wilda TK, Rahma, Oke Mart, Pantai Karossa Mart, Hello Mart, Belawa Maju 3.
- Toko MT klasifikasi (bukan bagian Retail Modern): Parepare — Sejahtera Parepare, Sejahtera Pinrang, Varia Baru Mart, TK Baru Enrekang, Toserba Diana (DIANA/JL.POROS TAKALASI), Sinar Manis Rappang; Mamuju — CV Alam Jaya, Family Mart (FAMILY (PKP)). Selain itu = non klasifikasi.
- Item fokus MT 20 & GT 15 (11 dari dashboard lama + HI LO SCHOOL COKELAT SUSU PLS 12RX10SX30G, HI LO SCHOOL STRAWBERRY PLS 12RX10SX27G, HI LO SCHOOL VANILLA SUSU PLS 12RX10SX27G, HI LO 3IN1 SUSU COKLAT BELGIA PLS 12RX10SX25G; 11 Nov 2026); stockist 13 nama: 14 nama dashboard lama dikurangi TK.MULYA/PASAR LAKESSI (bukan stockist lagi, 9 Nov 2026).

## PDF (9 Nov 2026)
Semua tombol PDF mengikuti filter cabang & salesman di atas halaman (tidak ada filter tambahan di panel).
- Tabel daftar toko (A4 landscape, dikelompokkan per salesman): DPI — belum transaksi kuartal (Semua/NS/HiLo); Outlet — growth AVG positif/negatif, growth negatif NS/HiLo (Top 100 total cabang / Top 20 salesman), F3=0; Area — ringkasan area, growth negatif, F3=0, belum transaksi kuartal.
- Form per toko berwarna (A4 portrait): Nutrisari 5–9 varian (semua SKU NS GT aktif 12 bulan + SKU yang pernah dibeli toko), Retail Modern (fokus MT + fokus GT + histori toko), Misi Pasaraya (135 SKU master + barcode).
  Merah = belum pernah order; Kuning = pernah order, belum order kuartal berjalan; Putih = sudah order kuartal berjalan. Kolom Stok/Order kosong, catatan, tanggal kunjungan, paraf outlet.
- Tidak dibuat (permintaan pengguna): Executive PDF, PDF data penduduk, PDF ringkasan stockist.

## Skema `data.json`
Indeks bulan `ym` = (tahun − 2023) × 12 + (bulan − 1); hari = jumlah hari sejak 2023-01-01.
| Kunci | Isi |
|---|---|
| `meta` | closing, closingYm, generated, salesRule, jumlah baris |
| `cabs`, `brands` | daftar cabang dan merek |
| `sales` | `[nama, cabang]` — indeks dipakai di baris transaksi |
| `items` | `[channel GT/MT, nama item, merek, id varian, NS Tea, HiLo School, flag]` |
| `outlets` | `[Outlet_Key, cabang, nama, [ShipTo...], kabupaten, kecamatan]` |
| `gt`, `mt` | `[sales, outlet, item, ym, net, retur, mask hari aktivitas valid (bit = tanggal)]` |
| `gtDaily` | `[sales, merek, hari, net, cabang]` — untuk grafik omzet mingguan |
| `rekon` | angka kontrol closing per cabang |
| `fjp` | master FJP: `{k ShipTo, cab, n, sr salesman, f, vd hari kunjungan, o outlet, noo}` |
| `retail`, `focusMT`, `focusGT`, `stockist` | master Retail Modern, item fokus, stockist |
| `misi`, `misiShip`, `misiTx` | master 135 SKU Misi, ShipTo Misi, transaksi Misi per barcode |
| `mds`, `mdsDim` | transaksi MDS dan dimensinya |

Catatan: skrip pembentuk `data.json` dari file sumber dibuat di sesi lama dan belum ada di repo. Saat closing November, skrip itu dibuat ulang mengikuti skema di atas lalu ditambahkan ke `build/`.

## Log update
- 9 Des 2026: tab **Modern Trade** dapat view baru **TOP 20** (`viewTop20`, urutan kedua setelah Sales Overview). Isinya target dan achievement 20 outlet MT penyumbang terbesar cabang terpilih pada bulan berjalan, plus kolom historis.
  Metode target: `bulan normal` tiap outlet = max(rata-rata bulanan tahun berjalan dari bulan yang sudah tutup, realisasi bulan yang sama tahun lalu); outlet di luar top 20 diasumsikan berjalan pada level normalnya; `faktor` = (target cabang − outlet lain) ÷ Σ bulan normal top 20; `target outlet` = bulan normal × faktor. Satu faktor untuk semua, jadi tiap outlet ditarget pada persentase yang sama dari kapasitasnya sendiri.
  Target cabang default di `MT_TARGET`: Parepare Rp200 jt, Mamuju Rp100 jt (ditetapkan pengguna 9 Des 2026). Bisa diubah langsung di halaman lewat kotak isian, tersimpan di `S.mtTgt<CABANG>`, dan dikembalikan ke default lewat tombol di sebelahnya.
  Kolom tabel: outlet, salesman, bulan normal, target, realisasi, capaian, sisa, YTD, AVG/bulan, rekor bulanan tahun berjalan, bulan sebelumnya, bulan sama tahun lalu, order terakhir, status. Ditambah rekap per salesman dan dua grafik (tren omzet top 20, jumlah outlet top 20 yang order per bulan).
  Peringkat top 20 memakai omzet YTD sampai bulan terpilih, jadi keanggotaannya ikut berubah kalau filter bulan digeser.
  Visual capaian (9 Des 2026): blok batang mendatar "Capaian per outlet" (realisasi / target, hijau bila >=100%, ungu bila sebagian, abu bila nol) plus dua bar chart target vs realisasi — per salesman, dan per outlet (scroll mendatar, minWidth 1900).
- 8 Des 2026: **Desember berjalan** (SO 1–7 Des, nota s.d. 8 Des) dari "Update Database BCP Parepare dan Mamuju November (Desember Sementara).xlsx" + FJP 10 Okt 2026, tanpa `--final` (meta.partial=true, closing 2026-12-07). 1.188 baris valid ditambahkan sebagai bulan baru (ym 47); November dan bulan sebelumnya tidak berubah. GT Des Parepare Rp275.173.119 / EA 151; Mamuju Rp13.812.008 / EA 11. MT Rp50.750.338 / Rp4.307.172. Tidak ada outlet baru. MDS tetap s.d. 7 Nov.
  `NEW_ITEMS` ditambah 3 kode: 17/010200840E → HI LO SCHOOL STRAWBERRY PLS 12RX10SX27G dan 17/010212702A → HI LO DRINK CHOCO MALT PLS 8RX10SX14G (keduanya kemasan 12 renceng dari varian yang sudah ada), serta 17/010212201A → **HI LO ACTIVE POWERMELON 12DX7SX32G** sebagai item MT betul-betul baru (nama resmi dari master item 22 Okt 2026) — order pertama di PT.CITRASULAWESI SEJAHTERA, hasil listing 7 Des 2026.
  Database penjualan di folder pengguna: "Database Penjualan Sales sd 7 Des 2026.xlsx" (210.833 baris).
- 1 Des 2026: **closing November 2026** dari "Update Database BCP Parepare dan Mamuju November (Closing November).xlsx" + FJP 10 Okt 2026, dijalankan dengan `--final` (meta.partial=false). 6.666 baris valid menggantikan seluruh November. GT Nov Rp1.543.900.397 (Parepare Rp1.260,2 jt / EA 696; Mamuju Rp283,7 jt / EA 216 — keduanya rekor EA sejak Jun 2023); MT Rp188.601.495. 4 outlet baru: Toko Zahra Cell, TK Chelsi, Stand Tasya/Nur Alam, Toko Nanda. MDS tetap s.d. 7 Nov.
  `update_sales.py`: (1) kolom CABANG dinormalkan karena ekspor baru menulis 'PARE-PARE'; (2) `NEW_ITEMS` ditambah 17/010201403F dan 17/010201401P (kemasan 12 renceng) yang dipetakan ke varian 15R yang sudah ada, sehingga tidak ada baris yang terbuang.
  Database penjualan di folder pengguna: "Database Penjualan Sales Closing November 2026.xlsx" (209.645 baris).
- 17 Nov 2026 (revisi 10:10): atas keputusan pengguna, kode barang baru yang belum termapping dipetakan ke item yang mirip (`NEW_ITEMS`): 17/010202801K → HI LO SCHOOL VANILLA SUSU PLS 12RX10SX27G; 17/010201407D → HI LO SCHOOL SUSU COKELAT 8GUSX10SX35G (MT); 17/010201403I → HI LO DRINK CHOCOLATE BANANA PLS 15RX10SX14G; 17/010101901G → NS JERUK PERAS PLS 18PX40SX14G. Valid 3.519 baris. Aturan ke depan: kode barang baru tetap dihitung dan dipetakan ke item yang mirip, lalu dilaporkan ke pengguna.
- 17 Nov 2026 (revisi 10:06): pengguna memperbaiki mapping 3 kode barang di file update → masuk sebagai item GT baru dengan id varian yang sama dengan versi 15R: HI LO DRINK CHOCO HAZELNUT / AVOCADO CHOCOLATE / WHITE CHOCOLATE PLS 12RX10SX14G (+Rp2.399.231, Mamuju). Valid 3.515 baris; GT Nov Mamuju Rp183.271.920. Masih belum termapping (4 baris, net Rp445.090): 17/010202801K, 17/010201407D, 17/010201403I, 17/010101901G. `update_sales.py`: item baru yang hanya beda jumlah renceng memakai id varian yang sudah ada.
- 17 Nov 2026: update November belum closing (SO 2–16 Nov, nota s.d. 17 Nov) dari "Update Database BCP Parepare dan Mamuju November (Belum Closing).xlsx" + FJP 10 Okt 2026. 3.512 baris valid menggantikan seluruh November. GT Nov Parepare Rp736.810.796 / EA 460; Mamuju Rp180.872.689 / EA 108; MT Rp60.447.385 / Rp24.631.525. 4 outlet NOO baru (slot NOO di FJP, kecamatan kosong, kabupaten dari kota nota): TK Keysha, Zi & Zi Mart, UD. Bintang 72, Toko YY. MDS tidak berubah (s.d. 7 Nov).
  7 baris (net Rp2.844.321) dikeluarkan karena kode barang belum ada di mapping NFI (Item NFI = ITEM NON DISTRIBUTOR/BONUS): 17/010201003B, 17/010202801K, 17/010204901D, 17/010201407D, 17/010201201E, 17/010201403I, 17/010101901G. Masukkan lewat `NEW_ITEMS` setelah nama Item NFI dipastikan pengguna. `update_sales.py` kini mengeluarkan + melaporkan baris seperti ini (sebelumnya berhenti), dan slot NOO memakai kota dari nota.
  Database Penjualan Sales kini berupa Excel di folder pengguna ("Database Penjualan Sales sd 17 Nov 2026.xlsx", 206.491 baris; nota di file update menggantikan nota yang sama, kunci KodeNota + KodeBarang).
- 11 Nov 2026: MDS November belum closing (transaksi 2–7 Nov) dari export Appsheet 01.2_SKOR_KPI_-_Monitoring_New_Appsheet_NOV_2026.xlsx (sheet DB Order). 1.062 baris ditambahkan ke `mds` (1 baris BONUS dikeluarkan), omzet Rp20.744.500, EA 315, EA sekolah 52. `meta.mdsLast` = 2026-11-07. Baris diambil dari mds_all.csv di Database Penjualan Pareju; skema baris `mds` = [mds, cust, kab, kec, brand, item, hari, value, valid_omzet, valid_aktivitas, klas, tipe, sek].
- 11 Nov 2026: item fokus GT jadi 15 (tambah 3 HiLo School PLS + HiLo 3in1 Coklat Belgia).
- 11 Nov 2026: daftar Retail Modern diganti dari 35 outlet dashboard lama menjadi 23 toko non klasifikasi pilihan pengguna.
- 10 Nov 2026: update November belum closing (transaksi 2–9 Nov). GT Nov Parepare Rp393.102.030 / EA 217; Mamuju Rp39.400.970 / EA 45. Item baru NS MILKY MANGO PLS 4PX40SX11G (kode distributor 17/010102610C, belum ada di mapping NFI → dipetakan manual sebagai Nutrisari GT). `meta.partial = true` → header "Update s.d. … · belum closing".
