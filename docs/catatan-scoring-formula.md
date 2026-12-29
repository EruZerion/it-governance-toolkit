# Catatan: Formula Scoring Kapabilitas

Dokumen ini menjelaskan bagaimana nilai kapabilitas dihitung di dalam
`itgov/assessment.py`, mulai dari level jawaban per pertanyaan sampai
agregasi skor per objektif, domain, dan keseluruhan. Semua perhitungan
menggunakan pustaka standar Python saja (tanpa numpy/pandas), sehingga hasilnya
deterministik dan mudah diaudit manual.

## Alur perhitungan

```
jawaban (0-5) ──► skor pertanyaan ──► skor objektif ──► skor domain ──► skor total
   (weight)         (weighted mean)      (weighted mean)   (weighted mean)   (weighted mean)
```

1. Setiap pertanyaan punya bobot `wq` (default 1, harus bilangan positif).
2. Skor objektif = rata-rata berbobot dari level jawaban pertanyaannya.
3. Skor domain = rata-rata berbobot dari skor objektif dalam domain tersebut.
4. Skor keseluruhan = rata-rata berbobot dari semua skor objektif.

## Formula ringkas

| Tahap | Formula | Keterangan |
| ----- | ------- | ---------- |
| Skor objektif | `sum(Lq * wq) / sum(wq)` | `Lq` = level jawaban, `wq` = bobot pertanyaan |
| Skor domain | `sum(score_o * Wo) / sum(Wo)` | `Wo` = bobot objektif |
| Skor total | `sum(score_o * Wo) / sum(Wo)` | semua objektif dari semua domain |
| Gap | `max(0, T - score_o)` | `T` = target level (default 3) |
| Prioritas | `gap * Wo` | objektif dengan bobot tinggi naik ke atas |

Contoh perhitungan manual untuk satu objektif dengan 3 pertanyaan:

```python
jawaban = {"Q1": 2, "Q2": 4, "Q3": 5}
bobot   = {"Q1": 1, "Q2": 1, "Q3": 2}

skor = (2*1 + 4*1 + 5*2) / (1 + 1 + 2)  # = 16 / 4 = 4.00
```

Hasil `4.00` lalu dipetakan ke label kapabilitas terdekat (`4 = Quantitatively
Managed`) menggunakan `capability_label()` di `itgov/assessment.py`.

## Level kapabilitas 0-5

| Level | Nama | Arti singkat |
| ----: | ---- | ------------ |
| 0 | Incomplete | Proses belum dijalankan |
| 1 | Performed | Proses dijalankan tapi tidak terkontrol |
| 2 | Managed | Direncanakan, dipantau, dan ada pemilik |
| 3 | Defined | Terdokumentasi dan dijalankan konsisten |
| 4 | Quantitatively Managed | Dikontrol dengan metrik/angka |
| 5 | Optimising | Diperbaiki terus-menerus |

## Checklist memakai scoring dengan benar

- [ ] Pastikan semua pertanyaan dalam kuesioner sudah dijawab (0-5).
- [ ] Bobot pertanyaan dan objektif harus bilangan positif (`> 0`).
- [ ] Kode objektif harus valid (mis. `EDM01`, `APO05`) dan unik.
- [ ] `target_level` diset sesuai ekspektasi organisasi (default 3).
- [ ] Gunakan data responden dummy untuk pengujian, bukan data nyata.
- [ ] Verifikasi hasil dengan `python -m unittest discover -s tests -v`.

## Catatan penting

- Semua skor dibulatkan ke 2 desimal untuk keperluan presentasi (`round(x, 2)`).
- Kesalahan validasi (kode tidak dikenal, jawaban hilang, jawaban bukan
  integer) dikumpulkan dalam satu `ValidationError` berisi daftar pesan
  sehingga semua masalah terlihat sekaligus.
- Proyek ini adalah materi edukatif bergaya COBIT, bukan publikasi resmi
  ISACA. Jangan pakai sebagai satu-satunya dasar keputusan audit.
