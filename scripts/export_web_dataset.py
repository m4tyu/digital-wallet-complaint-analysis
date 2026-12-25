"""Export a compact, pre-aggregated JSON dataset for the web Power BI explorer.

Reads data/raw/digital_wallet_2024_2025.csv, verifies its SHA-256 checksum,
aggregates rows by (year, year_month, company, issue, timely_response,
company_response_to_consumer), checks full numeric parity against the Power BI
Executive Overview, and writes dictionary-encoded JSON.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path

EXPECTED_SHA256 = "349570b33bb7bd7539d361066934b553d58cb434176472ca6fd65b6955167e3b"
OUTCOME_ORDER = [
    "Closed with explanation",
    "Closed with monetary relief",
    "Closed with non-monetary relief",
    "Untimely response",
]
TIMELY_ORDER = ["No", "Yes"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_parity(payload: dict) -> dict:
    years = payload["years"]
    months = payload["months"]
    companies = payload["companies"]
    issues = payload["issues"]
    timely = payload["timely"]
    outcomes = payload["outcomes"]

    total = 0
    by_year: Counter[int] = Counter()
    by_month: Counter[str] = Counter()
    by_company: Counter[str] = Counter()
    by_issue: Counter[str] = Counter()
    by_issue_late: Counter[str] = Counter()
    by_timely: Counter[str] = Counter()
    by_outcome: Counter[str] = Counter()

    for y_idx, m_idx, c_idx, i_idx, t_idx, o_idx, count in payload["rows"]:
        yr = years[y_idx]
        ym = months[m_idx]
        co = companies[c_idx]
        iss = issues[i_idx]
        tm = timely[t_idx]
        out = outcomes[o_idx]

        assert ym.startswith(str(yr)), f"Month {ym} does not match year {yr}"
        total += count
        by_year[yr] += count
        by_month[ym] += count
        by_company[co] += count
        by_issue[iss] += count
        if tm == "No":
            by_issue_late[iss] += count
        by_timely[tm] += count
        by_outcome[out] += count

    # Core totals & YoY
    assert total == 23063, f"Expected 23063 total, got {total}"
    assert by_year[2024] == 5913, f"Expected 5913 in 2024, got {by_year[2024]}"
    assert by_year[2025] == 17150, f"Expected 17150 in 2025, got {by_year[2025]}"
    yoy_str = f"{(by_year[2025] - by_year[2024]) / by_year[2024] * 100:+.2f}%"
    assert yoy_str == "+190.04%", f"Expected +190.04% YoY, got {yoy_str}"

    # Timeliness
    timely_n = by_timely["Yes"]
    late_n = by_timely["No"]
    known_n = timely_n + late_n
    assert timely_n == 22497, f"Expected 22497 timely, got {timely_n}"
    assert late_n == 566, f"Expected 566 late, got {late_n}"
    assert known_n == 23063, f"Expected 23063 known responses, got {known_n}"
    assert f"{timely_n / known_n * 100:.2f}%" == "97.55%"
    assert f"{late_n / known_n * 100:.2f}%" == "2.45%"

    # Companies
    assert len(companies) == 264, f"Expected 264 companies, got {len(companies)}"
    top5_co = sorted(by_company.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    top5_co_share = sum(c for _, c in top5_co) / total * 100
    assert f"{top5_co_share:.2f}%" == "81.07%", f"Expected 81.07% top5 co share, got {top5_co_share:.2f}%"
    assert by_company["Block, Inc."] == 8723
    assert f"{by_company['Block, Inc.'] / total * 100:.2f}%" == "37.82%"
    assert by_company["Paypal Holdings, Inc"] == 6387

    # Issues
    assert len(issues) == 9, f"Expected 9 issues, got {len(issues)}"
    unauth = "Unauthorized transactions or other transaction problem"
    funds = "Trouble accessing funds in your mobile or digital wallet"
    assert by_issue[unauth] == 7418
    assert by_issue_late[unauth] == 153
    assert f"{by_issue[unauth] / total * 100:.2f}%" == "32.16%"
    assert f"{by_issue_late[unauth] / by_issue[unauth] * 100:.2f}%" == "2.06%"
    assert by_issue[funds] == 4404
    assert by_issue_late[funds] == 151
    assert f"{by_issue[funds] / total * 100:.2f}%" == "19.10%"
    assert f"{by_issue_late[funds] / by_issue[funds] * 100:.2f}%" == "3.43%"
    top5_iss = sorted(by_issue.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    top5_iss_share = sum(c for _, c in top5_iss) / total * 100
    assert f"{top5_iss_share:.2f}%" == "95.43%", f"Expected 95.43% top5 issue share, got {top5_iss_share:.2f}%"

    # Months
    assert len(months) == 24, f"Expected 24 months, got {len(months)}"
    peak_ym, peak_n = sorted(by_month.items(), key=lambda kv: (-kv[1], kv[0]))[0]
    assert peak_ym == "2025-01" and peak_n == 3455
    assert round(total / 24) == 961

    # Outcomes
    expected_outcomes = {
        "Closed with explanation": (20571, "89.19%"),
        "Closed with monetary relief": (1231, "5.34%"),
        "Closed with non-monetary relief": (1228, "5.32%"),
        "Untimely response": (33, "0.14%"),
    }
    for name, (exp_n, exp_pct) in expected_outcomes.items():
        got_n = by_outcome[name]
        assert got_n == exp_n, f"{name}: expected {exp_n}, got {got_n}"
        assert f"{got_n / total * 100:.2f}%" == exp_pct, (
            f"{name}: expected {exp_pct}, got {got_n / total * 100:.2f}%"
        )

    return {
        "total": total,
        "year_2024": by_year[2024],
        "year_2025": by_year[2025],
        "yoy": yoy_str,
        "timely": timely_n,
        "late": late_n,
        "companies": len(companies),
        "top5_co_share": f"{top5_co_share:.2f}%",
        "top5_iss_share": f"{top5_iss_share:.2f}%",
        "peak": f"{peak_ym} ({peak_n})",
        "mean_24m": round(total / 24),
        "outcomes": {k: by_outcome[k] for k in OUTCOME_ORDER},
    }


def build_dataset(csv_path: Path) -> dict:
    digest = sha256_file(csv_path)
    assert digest == EXPECTED_SHA256, (
        f"CSV SHA-256 mismatch: expected {EXPECTED_SHA256}, got {digest}"
    )

    groups: Counter[tuple[int, str, str, str, str, str]] = Counter()
    co_totals: Counter[str] = Counter()
    iss_totals: Counter[str] = Counter()
    ym_set: set[str] = set()
    yr_set: set[int] = set()
    unexpected_outcomes: set[str] = set()
    unexpected_timely: set[str] = set()

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ym = row["Date received"][:7]
            yr = int(ym[:4])
            co = row["Company"]
            iss = row["Issue"]
            tm = row["Timely response?"]
            out = row["Company response to consumer"]

            if tm not in TIMELY_ORDER:
                unexpected_timely.add(tm)
            if out not in OUTCOME_ORDER:
                unexpected_outcomes.add(out)

            groups[(yr, ym, co, iss, tm, out)] += 1
            co_totals[co] += 1
            iss_totals[iss] += 1
            ym_set.add(ym)
            yr_set.add(yr)

    assert not unexpected_timely, f"Unexpected timely values: {unexpected_timely}"
    assert not unexpected_outcomes, f"Unexpected outcome values: {unexpected_outcomes}"

    years = sorted(yr_set)
    months = sorted(ym_set)
    companies = sorted(co_totals.keys(), key=lambda c: (-co_totals[c], c))
    issues = sorted(iss_totals.keys(), key=lambda i: (-iss_totals[i], i))

    yr_idx = {v: i for i, v in enumerate(years)}
    ym_idx = {v: i for i, v in enumerate(months)}
    co_idx = {v: i for i, v in enumerate(companies)}
    iss_idx = {v: i for i, v in enumerate(issues)}
    tm_idx = {v: i for i, v in enumerate(TIMELY_ORDER)}
    out_idx = {v: i for i, v in enumerate(OUTCOME_ORDER)}

    rows = [
        [yr_idx[yr], ym_idx[ym], co_idx[co], iss_idx[iss], tm_idx[tm], out_idx[out], cnt]
        for (yr, ym, co, iss, tm, out), cnt in sorted(
            groups.items(),
            key=lambda kv: (
                yr_idx[kv[0][0]],
                ym_idx[kv[0][1]],
                co_idx[kv[0][2]],
                iss_idx[kv[0][3]],
                tm_idx[kv[0][4]],
                out_idx[kv[0][5]],
            ),
        )
    ]

    return {
        "meta": {
            "snapshot": "Dec 7, 2026",
            "source": "CFPB Consumer Complaint Database",
            "subProduct": "Mobile or digital wallet",
            "dateRange": ["2024-01-01", "2025-12-31"],
            "totalRecords": sum(groups.values()),
            "sourceCsvSha256": digest,
        },
        "years": years,
        "months": months,
        "companies": companies,
        "issues": issues,
        "timely": TIMELY_ORDER,
        "outcomes": OUTCOME_ORDER,
        "rows": rows,
    }


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--csv",
        type=Path,
        default=repo_root / "data" / "raw" / "digital_wallet_2024_2025.csv",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=repo_root / "output" / "wallet_web_dataset.json",
    )
    parser.add_argument(
        "--copy-to",
        type=Path,
        default=None,
        help="Optional secondary destination (e.g. portfolio src/data/wallet-ops-dashboard.json).",
    )
    args = parser.parse_args()

    payload = build_dataset(args.csv)
    summary = verify_parity(payload)

    encoded = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(encoded, encoding="utf-8")

    if args.copy_to is not None:
        args.copy_to.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(args.out, args.copy_to)

    print(f"Wrote {args.out} ({len(encoded.encode('utf-8')):,} bytes, {len(payload['rows']):,} aggregated rows)")
    print("Parity check PASSED:", json.dumps(summary))


if __name__ == "__main__":
    main()
