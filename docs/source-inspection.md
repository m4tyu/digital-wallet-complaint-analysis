# Source inspection

## Scope decision

The project uses the exact sub-product `Mobile or digital wallet`. It fits the digital payments audience and avoids a combination of unrelated money services, such as virtual currency and check cashing.

The API product metadata for 2024–2025 contains 62,403 domestic money transfer complaints, 23,063 mobile or digital wallet complaints, and 8,537 virtual currency complaints. The selected wallet extract contains 23,063 records and 23,063 unique complaint IDs.

The latest two complete calendar years as of December 7, 2026 are 2024 and 2025. The extract spans January 1, 2024 through December 31, 2025, with at least 417 records in each month. This check establishes month coverage, not completeness of all complaints in the market.

## Publication and freshness

[CFPB](https://www.consumerfinance.gov/data-research/consumer-complaints/) states that eligible complaints appear after a company response that confirms a commercial relationship or after 15 days, whichever comes first. The database generally updates daily.

The API metadata reports December 6, 2026 as the latest update and index date. Both `is_data_stale` and `has_data_issue` are false. The selected period ends more than eleven months before extraction, which exceeds the stated initial publication delay. Historical revisions remain possible.

## API validation

The standalone `sub_product` parameter did not restrict the response. The working filter uses a bullet character (U+2022) between the exact product and sub-product labels within the `product` parameter. The download script checks every returned row against both labels.

The API specification describes an exclusive maximum date, but an actual request with `2026-01-01` included January 1, 2026 records. The final request uses `2025-12-31` and verifies that every record falls within the intended calendar years. The script retains the source date portion of each timestamp without a timezone conversion.

The download passed these checks:

- The CSV count equals the exact API hit count
- Every complaint ID is unique
- Every row matches the exact product and sub-product
- Every source date falls within 2024–2025
- Every calendar month contains records

## Company comparison candidates

Block, Inc. and Paypal Holdings, Inc have the largest scoped totals, with 8,723 and 6,387 records respectively. These totals establish available volume only. Company selection still requires checks of monthly coverage, response fields, and possible changes in complaint composition.

## Environment

The repository started without files or commits and contains no local AGENTS.md instructions. Python 3.12, pandas, and SQLite 3.45.3 are available. The standard-library scripts require no package installation. Initial checks did not locate Power BI Desktop on PATH or at the two common locations inspected, so its installation status remains unconfirmed.
