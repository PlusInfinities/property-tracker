# Development Guide

Technical reference for setting up and running the Howard County Property Tracker locally.

---

## Requirements

- Python 3.6+
- Docker & Docker Compose
- Dependencies: `pip install -r requirements.txt`

---

## Project Structure

| File | Purpose |
|---|---|
| `extract_arkansas_properties.py` | Pulls all parcel records from the Arkansas GIS API (handles pagination, 200-record limit per request) |
| `scrape_countypay.py` | Scrapes Howard County tax data from countypay.ark.org and joins it to the parcel dataset via parcel ID |
| `trim_csv_columns.py` | Reduces the full CSV to a trimmed set of columns for use in the dashboard |
| `property_map.html` | Interactive Leaflet map of Nashville, AR parcels |
| `property_directory.html` | Searchable, filterable parcel directory |
| `property_dashboard.html` | Analytics dashboard (Plotly charts) for parcel type and tax data |
| `parcel_type_reference.csv` | Reference table mapping parcel type codes to descriptions |

---

## Data Pipeline

```
extract_arkansas_properties.py
    → arkansas_properties.csv / arkansas_properties.json

trim_csv_columns.py
    → arkansas_properties_trimmed.csv

scrape_countypay.py
    → countypay_data.csv
```

Large data files (`.csv` > 100KB, `.json`) are excluded from version control via `.gitignore`.

---

## Running Locally

**Start the web dashboard:**
```bash
docker compose up -d dashboard
```
Serves the HTML files via nginx on `http://localhost:8080`.

**Run data extraction:**
```bash
python extract_arkansas_properties.py
python trim_csv_columns.py
python scrape_countypay.py
```

---

## Data Sources

| Source | Details |
|---|---|
| Arkansas GIS Feature Service | `https://gis.arkansas.gov/arcgis/rest/services/FEATURESERVICES/Planning_Cadastre/FeatureServer/6/query` |
| Howard County Tax Records | `https://countypay.ark.org` (DataScout OneMap) |

**Notes:**
- The GIS API has a 200-record limit per request; `extract_arkansas_properties.py` handles pagination automatically
- The scraper includes a 0.75-second delay between requests and refreshes its session every 200 requests
- Parcel ID format conversion: `750-01223-0000` → `R00750012230000` (countypay format)

---

## Parcel ID Format

The Arkansas GIS API returns parcel IDs in the format `XXX-XXXXX-XXXX`. The county tax system uses a prefixed format:

```
countypay_id = "R00" + parcelid.replace("-", "")
```

The two datasets are joinable on `parcelid` (GIS) ↔ derived `countypay_id` (tax records).
