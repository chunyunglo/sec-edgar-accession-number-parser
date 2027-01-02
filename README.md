# SEC EDGAR Accession Number Parser & Link Builder

SEC EDGAR Accession Number Parser (also an EDGAR filing link builder and accession number validator) turns SEC accession numbers or sec.gov filing URLs into structured fields and ready-to-use EDGAR links. One call costs US$0.002 and handles up to 500 items. It runs offline: it never contacts the SEC, so it never hits a rate limit.

## What it returns

For each input item you get one row with:

- `status`: `ok` or `invalid_input`
- `accessionNumber`: normalized `NNNNNNNNNN-YY-NNNNNN`
- `filerIdPrefix`: the 10-digit ID of the entity that submitted the filing (a filing agent or the company)
- `year`: 4-digit filing year, `sequence`: the filing counter for that submitter in that year
- `cik` and `cikPadded` (when known), `folderUrl`, `indexUrl`, `submissionsApiUrl`, `companyFactsUrl`
- `message`: a short explanation, useful when an item is invalid

## Input example

```json
{
  "items": [
    "0000320193-23-000106",
    "https://www.sec.gov/Archives/edgar/data/320193/000032019323000106/aapl-20230930.htm"
  ],
  "cik": "320193"
}
```

- `items`: 1 to 500 strings. Accession numbers with or without dashes, or sec.gov URLs under `/Archives/edgar/data/<CIK>/<accession>/`.
- `cik` (optional): 1 to 10 digits. Needed to build links for bare accession numbers. A CIK inside a URL takes priority.

## Output example

```json
{
  "input": "0000320193-23-000106",
  "status": "ok",
  "accessionNumber": "0000320193-23-000106",
  "filerIdPrefix": "0000320193",
  "year": 2023,
  "sequence": 106,
  "cik": "320193",
  "cikPadded": "0000320193",
  "folderUrl": "https://www.sec.gov/Archives/edgar/data/320193/000032019323000106/",
  "indexUrl": "https://www.sec.gov/Archives/edgar/data/320193/000032019323000106/0000320193-23-000106-index.htm",
  "submissionsApiUrl": "https://data.sec.gov/submissions/CIK0000320193.json",
  "companyFactsUrl": "https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json",
  "message": "Parsed."
}
```

## Pricing

US$0.002 per call, regardless of how many items (max 500) the call contains.

## Limits

- Parses and builds links only. It does not download filings or check that a filing exists.
- The filing year is derived from the 2-digit year in the accession number (93-99 map to 1993-1999, 00-92 to 2000-2092).
- Only sec.gov and www.sec.gov URLs are accepted.

## For AI agents (MCP)

Call this Actor through Apify's MCP server when you need to normalize an accession number or get EDGAR links before fetching a filing. Every row has a `status` field so you can tell a valid parse from `invalid_input`. Copy-paste input:

```json
{"items": ["0000320193-23-000106"], "cik": "320193"}
```

One call costs US$0.002.

## Credits

No third-party code is used. The accession number and URL formats follow the public SEC EDGAR documentation (sec.gov). This Actor is not affiliated with the U.S. Securities and Exchange Commission.


---
**Hosted version:** [Apify Store](https://apify.com/chun_yung_lo/sec-edgar-accession-number-parser) · **Docs:** [https://chunyunglo.github.io/afw-tools/sec-edgar-accession-number-parser/](https://chunyunglo.github.io/afw-tools/sec-edgar-accession-number-parser/)
