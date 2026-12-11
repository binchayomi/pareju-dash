"""Ganti data MDS dari bulan tertentu ke atas di data.json, sumbernya file "Database_Penjualan MDS" terbaru.

python3 build/update_mds.py <Database_Penjualan MDS.xlsx> data.json data_baru.json <YYYY-MM>

- Semua baris MDS dengan tanggal >= YYYY-MM-01 diganti oleh baris dari file sumber; bulan sebelumnya dipertahankan apa adanya.
- MDS pemilik area = kolom MDS_Kesinambungan (histori MDS lama dialihkan ke pemilik area terbaru).
- Baris mds: [mds, cust, kab, kec, brand, item, hari sejak 2023-01-01, value, Valid_Omzet, Valid_Aktivitas, klas, tipe, sek].
- Kolom sek hanya dipakai app.js untuk baris Tipe Customer = Kantin Sekolah; baris lain diisi '' (kosong).
- Nilai dimensi baru (customer, kabupaten, kecamatan, item, klasifikasi, tipe, sekolah, nama MDS) ditambahkan ke akhir mdsDim.
"""
import sys, json, datetime
import pandas as pd

src, dj, out, since = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
B = datetime.date(2023, 1, 1)
cut = datetime.date(int(since[:4]), int(since[5:7]), 1)
cutday = (cut - B).days
KAN = 'Kantin Sekolah'

D = json.load(open(dj, encoding='utf8')); MD = D['mdsDim']
m = pd.read_excel(src)
m['Tanggal_ISO'] = pd.to_datetime(m['Tanggal_ISO'])
m = m[m.Tanggal_ISO.dt.date >= cut].copy()
m = m.rename(columns={'Tipe Customer': 'TipeC', 'Nama Item': 'NamaItem', 'Nama Customer': 'NamaCust'})

ix = {k: {v: i for i, v in enumerate(MD[k])} for k in MD}
baru = {k: 0 for k in MD}

def idx(k, v, nama=None):
    if v in ix[k]: return ix[k][v]
    MD[k].append(v); ix[k][v] = len(MD[k]) - 1; baru[k] += 1
    if k == 'cust': MD['custName'].append(nama)
    return ix[k][v]

def g(t, c):
    v = getattr(t, c); return '' if pd.isna(v) else v

rows = []
for t in m.itertuples(index=False):
    d = t.Tanggal_ISO.date(); tipe = g(t, 'TipeC')
    sek = g(t, 'Sekolah_Normalisasi') if tipe == KAN else ''
    rows.append([idx('mds', t.MDS_Kesinambungan), idx('cust', t.Customer_Key_Kode, g(t, 'NamaCust')),
                 idx('kab', g(t, 'Kabupaten')), idx('kec', g(t, 'Kecamatan')),
                 idx('brand', t.Brand_Standar), idx('item', t.NamaItem), (d - B).days,
                 float(t.Value), int(t.Valid_Omzet), int(t.Valid_Aktivitas),
                 idx('klas', g(t, 'Klasifikasi')), idx('tipe', tipe), idx('sek', sek)])

lama = D['mds']; tetap = [r for r in lama if r[6] < cutday]; buang = len(lama) - len(tetap)
D['mds'] = tetap + rows
D['meta']['mdsRows'] = len(D['mds'])
D['meta']['mdsLast'] = str(m.Tanggal_ISO.max().date())
s = D['meta'].get('sumber', [])
nm = src.split('/')[-1]
if nm not in s: s.append(nm); D['meta']['sumber'] = s
json.dump(D, open(out, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(f"baris lama {len(lama)} | dibuang (>= {since}) {buang} | ditambah {len(rows)} | total {len(D['mds'])}")
print('dimensi baru:', {k: v for k, v in baru.items() if v})
print('mdsLast', D['meta']['mdsLast'])
pre = [r for r in tetap]
print('cek omzet valid: sebelum cut', round(sum(r[7] for r in pre if r[8] == 1)), '| baru', round(sum(r[7] for r in rows if r[8] == 1)))
