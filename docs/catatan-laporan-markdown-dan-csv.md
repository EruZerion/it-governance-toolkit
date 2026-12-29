# Catatan Laporan Markdown dan Ekspor CSV

Dokumen ini menjelaskan keluaran pelaporan `itgov.report`: struktur laporan
Markdown dari `render_markdown`, kolom CSV dari `to_csv`/`export_csv`, dan
helper `write_report`. Semua contoh di bawah dijalankan terhadap data sampel
bawaan repo (`data/sample-questionnaire.json`, `data/sample-responses.json`).

> Data sampel memakai responden fiktif. Jangan menaruh data responden nyata di
> repo ini.

## Alur pelaporan

```text
questionnaire + responses
        |
        v
   assess()  ->  AssessmentResult  --\
                                     +-->  render_markdown() -> report.md
   prioritise() ->  [Gap]  ----------/     to_csv()/export_csv() -> report.csv
```

`render_markdown` menerima `AssessmentResult` dan, bila diberikan, daftar `Gap`
yang sudah jadi. Bila `gaps` dihilangkan, fungsi akan memanggil `prioritise`
sendiri. Bila `gaps` diberikan, urutannya dinormalisasi ulang lewat `rank_gaps`.

## Bagian laporan Markdown

Urutan heading yang dihasilkan `render_markdown` pada data sampel:

| Bagian | Isi |
| --- | --- |
| Header (`# ...`) | Judul laporan, diikuti metadata: tanggal, responden, target, jumlah objective, jumlah pertanyaan |
| `Executive Summary` | Skor keseluruhan tertimbang, jumlah objective di bawah/sama dengan target, domain terkuat dan terlemah |
| `Domain Summary` | Tabel per domain: jumlah objective, rata-rata kapabilitas, target, gap |
| `Capability Distribution` | Tabel jumlah objective untuk setiap level 0-5 (berdasarkan pembulatan terdekat) |
| `Top Gaps` | Tabel gap positif teratas (default 10), atau kalimat "All assessed objectives meet or exceed the target level." |
| `Recommendations` | Maksimal 5 rekomendasi untuk gap teratas |
| `Objective Detail` | Tabel semua objective: kode, domain, judul, skor, label level, target, gap |
| `Method and Disclaimer` | Ringkasan rumus dan disclaimer COBIT/ISACA |

Membaca ulang metadata pada contoh nyata:

```text
# IT Governance Assessment Report

- Generated: 2026-12-29
- Respondent: Sample Respondent (dummy data)
- Target capability level: 3.00
- Objectives assessed: 40
- Questions answered: 80
```

Parameter yang memengaruhi keluaran:

| Parameter | Default | Efek |
| --- | --- | --- |
| `title` | `"IT Governance Assessment Report"` | Heading level-1 |
| `respondent` | `None` | Baris responden hanya ditampilkan bila diisi |
| `generated_on` | tanggal hari ini | Isi string ISO date; isi eksplisit agar laporan bisa direproduksi |
| `limit` | `10` | Batas baris tabel `Top Gaps` |
| `gaps` | `None` | Daftar gap siap pakai; di-ranking ulang dengan `rank_gaps` |

## Ekspor CSV

`to_csv(result, gaps=None)` mengembalikan teks CSV, sedangkan
`export_csv(result, path, gaps=None)` menulis teks itu ke file UTF-8.

Header CSV tetap, satu baris per objective, diurutkan berdasarkan kode (potongan
dari data sampel, 40 objective total):

```text
code,domain,title,current_level,target_level,gap,weight,priority
APO01,APO,Management framework,2.50,3.00,0.50,1.00,0.50
APO02,APO,Strategy management,1.50,3.00,1.50,1.00,1.50
APO03,APO,Enterprise architecture,3.50,3.00,0.00,1.00,0.00
...
```

| Kolom | Sumber |
| --- | --- |
| `code` | Kode objective dari registry |
| `domain` | Prefix domain (`EDM`, `APO`, `BAI`, `DSS`, `MEA`) |
| `title` | Judul objective dari registry |
| `current_level` | Skor objective, dua desimal |
| `target_level` | Target dari dokumen respons |
| `gap` | `max(0, target - current)` |
| `weight` | Bobot objective |
| `priority` | `gap x weight` |

Semua angka diformat dua desimal. Pemisah baris CSV memakai `\n` eksplisit,
jadi file konsisten antar platform.

## Helper `write_report`

Untuk menulis Markdown dan CSV sekaligus:

```python
from itgov import assess, load_questionnaire, load_responses, write_report

questionnaire = load_questionnaire("data/sample-questionnaire.json")
responses = load_responses("data/sample-responses.json")
result = assess(questionnaire, responses)

markdown = write_report(
    result,
    "report.md",
    csv_path="report.csv",
    respondent=responses.get("respondent"),
    generated_on="2026-12-29",
    limit=5,
)
```

`write_report` mengembalikan teks Markdown yang sama dengan yang ditulis ke
file. Keyword tambahan diteruskan ke `render_markdown`.

## Catatan kecil

- Hanya gap positif yang muncul di `Top Gaps`; objective yang sudah memenuhi
  target tetap ada di `Objective Detail` dan CSV.
- Label "Achieved level" memakai pembulatan terdekat (`capability_level`),
  sehingga skor `2.50` tampil sebagai level 3 (Defined) sementara angka mentah
  tetap `2.50`.
- Skor domain hanya muncul untuk domain yang punya objective dalam
  questionnaire; domain kosong tidak ditulis ke tabel `Domain Summary`.

## Checklist reviewer

- [ ] `generated_on` diisi eksplisit bila laporan disimpan ke repo.
- [ ] Data responden adalah data fiktif.
- [ ] Tidak ada token, email, atau data pribadi di Markdown/CSV.
- [ ] Contoh kode bisa dijalankan dari root repo tanpa paket tambahan.
- [ ] Perubahan format dilengkapi pembaruan `tests/test_report.py`.
- [ ] Jalankan `python -m unittest discover -s tests -v` sebelum commit.
