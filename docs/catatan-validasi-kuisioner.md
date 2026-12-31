# Catatan: Validasi dan Pembuatan Kuisioner

Dokumen ini menjelaskan aturan validasi kuisioner di `itgov/questionnaire.py`
serta cara `generate_starter` menyusun kuisioner baru dari registry objektif.
Validasi ini hanya memeriksa **struktur** kuisioner; pemeriksaan jawaban
(kelengkapan, tipe integer, rentang 0-5) dilakukan terpisah di
`itgov/assessment.py`.

## Ringkasan

- `validate_questionnaire(data)` mengembalikan **daftar pesan error**;
  daftar kosong berarti dokumen valid.
- `load_questionnaire(source)` menerima `dict` atau path JSON, memvalidasi, dan
  melempar `ValidationError(errors)` bila ada masalah.
- `generate_starter(questions_per_objective=2, domain=None)` membuat kuisioner
  awal dari registry (40 objektif: EDM 5, APO 14, BAI 11, DSS 6, MEA 4).
- `save_questionnaire(data, path)` menulis JSON UTF-8 dengan indentasi 2.

## Aturan Validasi

| Bagian | Aturan | Pesan error |
| --- | --- | --- |
| Dokumen | Harus objek JSON | `Questionnaire must be a JSON object.` |
| `version` | String tidak kosong | `Questionnaire 'version' must be a non-empty string.` |
| `title` | String tidak kosong | `Questionnaire 'title' must be a non-empty string.` |
| `description` | Opsional; bila ada harus string | `Questionnaire 'description' must be a string when provided.` |
| `scale` | Opsional; bila ada harus `{min: 0, max: 5}` | `Questionnaire 'scale' must be 0-5.` |
| `objectives` | List tidak kosong | `Questionnaire 'objectives' must be a non-empty list.` |
| `objectives[i].code` | Wajib, harus ada di registry, unik | `... has unknown objective code: 'APX01'` / `Duplicate objective code: 'EDM01'` |
| `objectives[i].weight` | Angka positif (default 1) | `... must have a positive numeric 'weight'.` |
| `objectives[i].questions` | List tidak kosong | `... must contain a non-empty 'questions' list.` |
| `questions[j].id` | Wajib, unik di **seluruh** dokumen | `Duplicate question id: 'EDM01-Q1'` |
| `questions[j].text` | String tidak kosong | `... must have non-empty 'text'.` |
| `questions[j].weight` | Angka positif (default 1) | `... must have a positive numeric 'weight'.` |

Beberapa detail yang mudah terlewat:

- Kode objektif harus milik registry `itgov/domains.py`; `get_objective`
  melakukan pencarian case-insensitive (`edm01` setara `EDM01`).
- Keunikan `id` pertanyaan diperiksa lintas objektif, bukan per objektif.
- Bobot bertipe `bool` ditolak walaupun di Python `True == 1`.
- Bila `objectives` tidak valid, validasi berhenti lebih awal dan langsung
  mengembalikan error (`return errors`).

## Contoh Pemakaian

```python
from itgov import load_questionnaire
from itgov.assessment import ValidationError

try:
    questionnaire = load_questionnaire("data/sample-questionnaire.json")
except ValidationError as error:
    for message in error.errors:
        print("-", message)
```

Membuat kuisioner baru khusus satu domain:

```python
from itgov import generate_starter, save_questionnaire

starter = generate_starter(questions_per_objective=3, domain="EDM")
save_questionnaire(starter, "data/edm-questionnaire.json")
```

`generate_starter` memakai empat template pertanyaan yang bergiliran
(`index % 4`), memberi id `{kode}-Q{n}`, dan bobot pertanyaan/objektif default
`1`. Nilai `questions_per_objective` harus integer `>= 1`, dan `domain` harus
salah satu dari `EDM`, `APO`, `BAI`, `DSS`, `MEA`; selain itu dilempar
`ValueError`.

## Checklist

- [ ] `version` dan `title` terisi.
- [ ] `scale` (bila ditulis) bernilai `min: 0`, `max: 5`.
- [ ] Semua `code` objektif ada di registry dan tidak duplikat.
- [ ] Semua `id` pertanyaan unik di seluruh dokumen.
- [ ] Setiap bobot pertanyaan dan objektif `> 0`.
- [ ] Setiap pertanyaan punya `text` yang tidak kosong.
- [ ] Jawaban responden memakai data dummy dan sudah dicek terpisah oleh
      `assess`.
