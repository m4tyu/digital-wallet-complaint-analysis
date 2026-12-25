"""Save public API metadata for scope and coverage inspection."""
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "inspection"
BASE = "https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/"


def fetch(name, **filters):
    params = {"size": 0, "date_received_min": "2024-01-01",
              "date_received_max": "2025-12-31", **filters}
    url = BASE + "?" + urlencode(params)
    with urlopen(url, timeout=60) as response:
        data = json.load(response)
    if data.get("timed_out") or data.get("_shards", {}).get("failed", 0):
        raise RuntimeError("Incomplete API response")
    OUT.mkdir(parents=True, exist_ok=True)
    payload = {"retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
               "url": url, "response": data}
    (OUT / f"{name}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(name, "total:", data["hits"]["total"], flush=True)
    print("metadata:", {k: v for k, v in data.get("_meta", {}).items() if k != "break_points"}, flush=True)
    return data


if __name__ == "__main__":
    fetch("products_2024_2025")
    fetch("digital_wallet_2024_2025", size=3,
          product="Money transfer, virtual currency, or money service\u2022Mobile or digital wallet")
