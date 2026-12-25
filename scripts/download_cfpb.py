"""Download the scoped public CSV and validate coverage before SQL analysis."""
import csv
import hashlib
import io
import json
from collections import Counter
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import urlopen

from inspect_cfpb import BASE, ROOT, fetch


def main():
    filters = {"product": "Money transfer, virtual currency, or money service\u2022Mobile or digital wallet"}
    metadata = fetch("digital_wallet_2024_2025", size=3, **filters)
    assert metadata["hits"]["total"]["relation"] == "eq"
    params = {"date_received_min": "2024-01-01", "date_received_max": "2025-12-31",
              "format": "csv", **filters}
    url = BASE + "?" + urlencode(params)
    with urlopen(url, timeout=120) as response:
        content = response.read()
    rows = list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))
    assert rows, "Empty export"
    print("Columns:", list(rows[0]), flush=True)
    assert len(rows) == metadata["hits"]["total"]["value"], "Export/API count mismatch"
    ids = [r["Complaint ID"] for r in rows]
    assert len(ids) == len(set(ids)), "Duplicate complaint IDs"
    for row in rows:
        assert row["Product"] == "Money transfer, virtual currency, or money service"
        assert row["Sub-product"] == "Mobile or digital wallet"
    dates = [datetime.fromisoformat(r["Date received"].replace("Z", "+00:00")).date().isoformat() for r in rows]
    print("Observed date bounds:", min(dates), max(dates), flush=True)
    assert min(dates) >= "2024-01-01" and max(dates) < "2026-01-01"
    months = Counter(d[:7] for d in dates)
    expected = [f"{year}-{month:02}" for year in (2024, 2025) for month in range(1, 13)]
    assert sorted(months) == expected, "Missing calendar months"
    raw = ROOT / "data/raw/digital_wallet_2024_2025.csv"
    raw.parent.mkdir(parents=True, exist_ok=True)
    raw.write_bytes(content)
    summary = {"retrieved_at_utc": datetime.now(timezone.utc).isoformat(), "url": url,
               "sha256": hashlib.sha256(content).hexdigest(), "rows": len(rows),
               "unique_ids": len(set(ids)), "min_date": min(dates), "max_date": max(dates),
               "monthly_counts": dict(sorted(months.items())),
               "year_counts": dict(sorted(Counter(d[:4] for d in dates).items())),
               "company_counts": dict(Counter(r["Company"] for r in rows).most_common()),
               "api_metadata": metadata.get("_meta"),
               "checks": "Passed: exact API count, unique IDs, exact scope, date bounds, 24 months"}
    (ROOT / "data/inspection/coverage.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("url", "company_counts")}, indent=2))


if __name__ == "__main__":
    main()
