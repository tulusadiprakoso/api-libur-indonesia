# API Hari Libur Indonesia

Static JSON API untuk daftar **hari libur nasional** dan **cuti bersama** Indonesia yang dapat diakses langsung secara gratis tanpa API key.

Data diperbarui mengikuti tahun berjalan (timezone `Asia/Jakarta` / WIB) dan mengacu pada **SKB 3 Menteri** untuk tahun yang sudah resmi ditetapkan.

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
