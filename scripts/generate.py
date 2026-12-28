#!/usr/bin/env python3
"""Generate static JSON files for Indonesian public holidays & cuti bersama.

Hybrid strategy:
1. Baseline holidays for any year are generated automatically via the `holidays` library.
2. If `overrides/<year>.json` exists, it either replaces or merges with the baseline
   (recommended for official SKB 3 Menteri dates and cuti bersama).
3. Copies the current year's file (Asia/Jakarta) to `data/latest.json` and writes `data/index.json`.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

try:
    import holidays as py_holidays
except ImportError:
    py_holidays = None

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OVERRIDES_DIR = ROOT / "overrides"
JAKARTA_TZ = ZoneInfo("Asia/Jakarta")


def fetch_auto_holidays(year: int) -> list[dict]:
    if py_holidays is None:
        raise RuntimeError(
            "Package 'holidays' belum terpasang. Jalankan: pip install -r requirements.txt"
        )
    cal = py_holidays.country_holidays("ID", years=year, language="id")
    items = [
        {"date": d.isoformat(), "name": name, "is_cuti": False}
        for d, name in sorted(cal.items())
    ]
    return items


def load_override(year: int) -> dict | None:
    path = OVERRIDES_DIR / f"{year}.json"
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get("holidays"), list):
        raise ValueError(f"Format override tidak valid pada {path}")
    return data


def normalize_entry(entry: dict, year: int) -> dict:
    date_str = entry["date"]
    parsed = datetime.strptime(date_str, "%Y-%m-%d").date()
    if parsed.year != year:
        raise ValueError(f"Tanggal {date_str} tidak sesuai dengan tahun {year}")
    name = str(entry["name"]).strip()
    if not name:
        raise ValueError(f"Nama hari libur kosong untuk tanggal {date_str}")
    return {
        "date": parsed.isoformat(),
        "name": name,
        "is_cuti": bool(entry.get("is_cuti", False)),
    }


def build_year_payload(year: int) -> dict:
    override = load_override(year)

    if override and override.get("mode", "merge") == "replace":
        entries = [normalize_entry(e, year) for e in override["holidays"]]
        source = override.get("source", f"override ({year})")
    else:
        auto_items = fetch_auto_holidays(year)
        # Index by (date, is_cuti) so merge can cleanly replace or add entries.
        merged: dict[tuple[str, bool], dict] = {
            (item["date"], item["is_cuti"]): item for item in auto_items
        }
        source = "auto (library holidays)"

        if override:
            remove_dates = set(override.get("remove", []))
            if remove_dates:
                merged = {
                    key: val
                    for key, val in merged.items()
                    if key[0] not in remove_dates
                }
            for raw in override["holidays"]:
                item = normalize_entry(raw, year)
                merged[(item["date"], item["is_cuti"])] = item
            source = override.get("source", f"auto + override ({year})")

        entries = list(merged.values())

    entries.sort(key=lambda x: (x["date"], x["is_cuti"], x["name"]))
    total_cuti = sum(1 for e in entries if e["is_cuti"])
    total_national = len(entries) - total_cuti

    return {
        "year": year,
        "country": "ID",
        "source": source,
        "total": len(entries),
        "total_national": total_national,
        "total_cuti": total_cuti,
        "holidays": entries,
    }


def write_json_if_changed(path: Path, payload: dict) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    new_content = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == new_content:
        return False
    path.write_text(new_content, encoding="utf-8")
    return True


def collect_target_years(current_year: int, explicit_years: list[int] | None) -> list[int]:
    if explicit_years:
        return sorted(set(explicit_years))
    years = {current_year, current_year + 1}
    if OVERRIDES_DIR.exists():
        for path in OVERRIDES_DIR.glob("*.json"):
            if path.stem.isdigit():
                years.add(int(path.stem))
    return sorted(years)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate static JSON hari libur Indonesia untuk Raw GitHub URL."
    )
    parser.add_argument(
        "--years",
        type=int,
        nargs="+",
        help="Daftar tahun yang ingin di-generate (default: tahun ini, tahun depan, dan semua file overrides).",
    )
    parser.add_argument(
        "--current-year",
        type=int,
        default=datetime.now(JAKARTA_TZ).year,
        help="Override tahun berjalan untuk latest.json (default: tahun sekarang WIB).",
    )
    args = parser.parse_args()

    years = collect_target_years(args.current_year, args.years)
    changed_files: list[str] = []
    latest_payload: dict | None = None

    for year in years:
        payload = build_year_payload(year)
        out_path = DATA_DIR / f"{year}.json"
        if write_json_if_changed(out_path, payload):
            changed_files.append(str(out_path.relative_to(ROOT)))
        if year == args.current_year:
            latest_payload = payload

    if latest_payload is None:
        latest_payload = build_year_payload(args.current_year)
        out_path = DATA_DIR / f"{args.current_year}.json"
        if write_json_if_changed(out_path, latest_payload):
            changed_files.append(str(out_path.relative_to(ROOT)))
        years = sorted(set(years) | {args.current_year})

    latest_path = DATA_DIR / "latest.json"
    if write_json_if_changed(latest_path, latest_payload):
        changed_files.append(str(latest_path.relative_to(ROOT)))

    index_payload = {
        "country": "ID",
        "timezone": "Asia/Jakarta",
        "latest_year": args.current_year,
        "latest_file": "latest.json",
        "available_years": years,
    }
    index_path = DATA_DIR / "index.json"
    if write_json_if_changed(index_path, index_payload):
        changed_files.append(str(index_path.relative_to(ROOT)))

    if changed_files:
        print(f"Updated {len(changed_files)} file(s): {', '.join(changed_files)}")
    else:
        print("Semua file sudah mutakhir (tidak ada perubahan).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
