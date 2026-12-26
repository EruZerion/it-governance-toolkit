# Catatan Skor Kapabilitas dan Analisis Gap

Catatan ini menjelaskan bagaimana `itgov` menghitung skor kapabilitas,
memetakan level, dan menyusun prioritas gap.

## Skala kapabilitas 0-5

| Level | Nama | Makna ringkas |
|---:|---|---|
| 0 | Incomplete | Proses belum berjalan atau belum menghasilkan keluaran |
| 1 | Performed | Aktivitas sudah dilakukan |
| 2 | Managed | Direncanakan, dimiliki, dan dipantau |
| 3 | Defined | Proses baku dengan peran dan ukuran kinerja |
| 4 | Quantitatively Managed | Kinerja dikendalikan secara kuantitatif |
| 5 | Optimising | Perbaikan berkelanjutan berbasis umpan balik |

## Rumus agregasi

Sumber: `itgov/assessment.py` dan `itgov/gap.py`.

| Tingkat | Rumus | Kode |
|---|---|---|
| Skor objective | rata-rata berbobot level tiap pertanyaan | `score_objective()` |
| Skor domain | rata-rata berbobot skor objective di domain itu | `assess()` |
| Skor keseluruhan | rata-rata berbobot seluruh skor objective | `assess()` |
| Gap | `max(0, target - current)` | `Gap.gap` |
| Prioritas | `gap x weight objective` | `Gap.priority` |

Semua skor dibulatkan dua desimal. Bobot default `1` untuk objective dan
pertanyaan.

### Pemetaan skor ke level

`capability_level(score)` membatasi skor ke rentang 0-5 lalu membulatkan ke
bilangan bulat terdekat (`int(score + 0.5)`):

| Skor | Level | Label |
|---:|---:|---|
| 2.48 | 2 | Managed |
| 2.60 | 3 | Defined |
| 3.50 | 4 | Quantitatively Managed |

Perhatikan `2.60`: karena pembulatan ke atas pada 0.5, skor 2.60 sudah masuk
level 3, bukan 2.

## Contoh nyata

Dijalankan pada `data/sample-questionnaire.json` dan `data/sample-responses.json`:

```python
from itgov import load_questionnaire, load_responses, assess, prioritise

q = load_questionnaire("data/sample-questionnaire.json")
r = load_responses("data/sample-responses.json")
res = assess(q, r)

print("overall", res.overall_score, "target", res.target_level, "answered", res.questions_answered)
print("domain", res.domain_scores)
for gap in prioritise(res)[:3]:
    print(gap.code, gap.current, gap.gap, gap.weight, gap.priority)
```

```text
overall 2.48 target 3.0 answered 80
domain {'EDM': 2.5, 'APO': 2.43, 'BAI': 2.59, 'DSS': 2.5, 'MEA': 2.25}
APO02 1.5 1.5 1.0 1.5
APO05 1.5 1.5 1.0 1.5
APO08 1.5 1.5 1.0 1.5
```

Domain terlemah adalah `MEA` (2.25); gap terbesar pada contoh ini 1.5 dan
prioritas 1.5 karena semua bobot masih 1. Menaikkan bobot satu objective akan
menaikkan prioritasnya walau gap-nya sama.

## Validasi sebelum skor

`assess()` memanggil `validate_responses()` lebih dulu dan melempar
`ValidationError` berisi daftar pesan bila ada masalah, antara lain:

- kode objective tidak dikenal atau duplikat,
- id pertanyaan duplikat,
- bobot bukan bilangan positif,
- jawaban bukan bilangan bulat 0-5, atau di luar rentang,
- jawaban hilang untuk sebagian pertanyaan,
- `target_level` di luar 0-5.

## Menjalankan tes

```bash
python -m unittest discover -s tests
```

Menghasilkan 77 tes lulus. Menjalankan `python -m unittest` tanpa argumen
melaporkan 0 tes: discovery default tidak menyusuri `tests/` karena folder itu
bukan paket (tidak punya `__init__.py`), jadi subdirektori tes harus disebut
eksplisit dengan `-s tests`.

## Checklist kontributor

- [ ] Skala tetap 0-5; jangan menambah level tanpa memperbarui `CAPABILITY_LEVELS`.
- [ ] Bobot objective/pertanyaan selalu bilangan positif.
- [ ] Setiap pertanyaan di questionnaire punya jawaban di responses.
- [ ] `target_level` diisi antara 0 dan 5.
- [ ] Jalankan `python -m unittest discover -s tests` sebelum commit.
- [ ] Perbarui dokumen ini bila rumus agregasi atau prioritas berubah.

> Toolkit ini materi ajar ilustratif berbasis konsep COBIT 2019, bukan
> publikasi resmi COBIT dan tidak didukung ISACA.
