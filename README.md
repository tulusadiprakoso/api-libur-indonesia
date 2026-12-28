# API Hari Libur Indonesia (Raw GitHub URL)

Static JSON API untuk hari libur nasional dan cuti bersama Indonesia yang di-host langsung lewat **Raw GitHub URL**.

Data selalu mengikuti tahun berjalan secara otomatis melalui **GitHub Actions** dengan pendekatan **hybrid**:
1. **Baseline otomatis:** Untuk tahun yang belum memiliki file override, [`scripts/generate.py`](scripts/generate.py) men-generate hari libur otomatis menggunakan library Python [`holidays`](https://pypi.org/project/holidays/).
2. **Override resmi (SKB 3 Menteri):** Jika file `overrides/<tahun>.json` tersedia, data resmi (termasuk cuti bersama dan koreksi tanggal sidang isbat) akan dipakai untuk menggantikan atau melengkapi hasil otomatis.
3. **Rolling tahunan:** Setiap pergantian tahun (timezone `Asia/Jakarta` / WIB), GitHub Actions memperbarui `data/latest.json`, `data/index.json`, dan menyiapkan file untuk tahun berjalan serta tahun berikutnya.

## Endpoint Raw GitHub URL

- **Tahun berjalan (dinamis otomatis):**
  ```text
  https://raw.githubusercontent.com/tulusadiprakoso/api-libur-indonesia/main/data/latest.json
  ```
- **Tahun tertentu:**
  ```text
  https://raw.githubusercontent.com/tulusadiprakoso/api-libur-indonesia/main/data/2026.json
  https://raw.githubusercontent.com/tulusadiprakoso/api-libur-indonesia/main/data/2027.json
  ```
- **Daftar tahun yang tersedia:**
  ```text
  https://raw.githubusercontent.com/tulusadiprakoso/api-libur-indonesia/main/data/index.json
  ```

## Contoh Format JSON

```json
{
  "year": 2027,
  "country": "ID",
  "source": "SKB 3 Menteri Nomor 1205/2026, 3/2026, dan 2/2026",
  "total": 26,
  "total_national": 18,
  "total_cuti": 8,
  "holidays": [
    {
      "date": "2027-01-01",
      "name": "Tahun Baru 2027 Masehi",
      "is_cuti": false
    }
  ]
}
```

## Contoh Pemakaian

### JavaScript / TypeScript
```js
const year = new Date().getFullYear();
const url = `https://raw.githubusercontent.com/tulusadiprakoso/api-libur-indonesia/main/data/${year}.json`;
// atau selalu tahun sekarang:
// const url = "https://raw.githubusercontent.com/tulusadiprakoso/api-libur-indonesia/main/data/latest.json";

const res = await fetch(url);
const data = await res.json();

// Hanya libur nasional (tanpa cuti bersama)
const nasional = data.holidays.filter((h) => !h.is_cuti);
console.log(nasional);
```

### Python
```python
from datetime import datetime
import requests

year = datetime.now().year
url = f"https://raw.githubusercontent.com/tulusadiprakoso/api-libur-indonesia/main/data/{year}.json"
data = requests.get(url, timeout=10).json()

for item in data["holidays"]:
    label = "Cuti Bersama" if item["is_cuti"] else "Libur Nasional"
    print(f"{item['date']} - {item['name']} ({label})")
```

### cURL
```bash
curl -s https://raw.githubusercontent.com/tulusadiprakoso/api-libur-indonesia/main/data/latest.json
```

## Cara Menambah / Memperbarui SKB 3 Menteri

Buat atau edit file `overrides/<tahun>.json`. Tersedia 2 mode:

- **`"mode": "replace"`** — gunakan seluruh daftar dari file override apa adanya (disarankan saat SKB 3 Menteri sudah terbit agar tidak ada duplikasi atau selisih ±1 hari dari library).
- **`"mode": "merge"`** — tetap gunakan hasil otomatis library `holidays`, lalu tambahkan/timpa tanggal tertentu atau hapus tanggal lewat `"remove": ["YYYY-MM-DD"]`.

Setelah di-push ke branch `main`, GitHub Actions akan otomatis me-regenerate file di folder `data/`.

## Menjalankan Secara Lokal

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/generate.py
```

Untuk generate tahun tertentu (misalnya pengujian tahun otomatis tanpa override):

```bash
python3 scripts/generate.py --years 2026 2027 2028
```

## Setup di GitHub

1. Inisialisasi repo dan push ke GitHub (branch `main`).
2. Pastikan **Settings → Actions → General → Workflow permissions** mengizinkan **Read and write permissions** (sudah di-declare juga di workflow).
3. Workflow `Update Indonesian Holidays JSON` akan jalan otomatis saat ada perubahan di `overrides/`/`scripts/`, tiap awal bulan, dan tiap **1 Januari 00:05 WIB**.
