"""
Scrapes Howard County tax data from countypay.ark.org for each parcel in the dataset.
Produces countypay_data.csv joinable to arkansas_properties.csv via parcelid.

Parcel ID conversion: countypay_id = "R00" + parcelid.replace("-", "")
Example: 750-01223-0000 → R00750012230000
"""

import csv
import time
import requests
from bs4 import BeautifulSoup

SEARCH_URL = "https://countypay.ark.org/index.php/howard/search"
RESULTS_URL = "https://countypay.ark.org/index.php/howard/results"
INPUT_CSV = "arkansas_properties.csv"
OUTPUT_CSV = "countypay_data.csv"
DELAY_SECONDS = 0.75


def make_session():
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})
    r = session.get(SEARCH_URL, timeout=15)
    r.raise_for_status()
    token = BeautifulSoup(r.text, "html.parser").find("input", {"name": "_token"})["value"]
    return session, token


def to_countypay_id(parcelid):
    return "R00" + parcelid.replace("-", "")


def fetch_parcel(session, token, countypay_id):
    r = session.post(
        RESULTS_URL,
        data={"_token": token, "parcel": countypay_id, "name": "", "taxid": "", "address": ""},
        headers={"Referer": SEARCH_URL},
        timeout=15,
        allow_redirects=True,
    )
    # Grab updated token from response page for next request
    soup = BeautifulSoup(r.text, "html.parser")
    token_el = soup.find("input", {"name": "_token"})
    new_token = token_el["value"] if token_el else token

    if r.url.endswith("/amounts") or "/amounts" in r.url:
        return soup, new_token, True
    return soup, new_token, False


def parse_amounts_page(soup, parcelid, countypay_id):
    rows = []
    base = {
        "parcelid": parcelid,
        "countypay_id": countypay_id,
        "taxpayer_id": None,
        "tax_owner_name": None,
        "tax_mailing_address": None,
    }

    # Taxpayer ID from thead
    taxpayer_cell = soup.find("td", title="Taxpayer ID")
    if taxpayer_cell:
        text = taxpayer_cell.get_text(strip=True)
        base["taxpayer_id"] = text.replace("Tax Payer", "").strip()

    # Find the <th> header belonging specifically to countypay_id
    for th in soup.find_all("th", attrs={"rowspan": True}):
        span = th.find("span", class_="h6")
        if span and span.get_text(strip=True) == countypay_id:
            name_el = th.find(class_="parcel-name")
            if name_el:
                base["tax_owner_name"] = name_el.get_text(strip=True)
            # Join all <small> parts to handle addresses split across multiple tags
            smalls = [s.get_text(strip=True) for s in th.find_all("small") if s.get_text(strip=True)]
            if smalls:
                base["tax_mailing_address"] = " ".join(smalls)
            break

    # Only capture tax entries for the searched parcel, not other parcels on the same taxpayer page
    for td in soup.find_all("td", attrs={"data-parcel": countypay_id}):
        row = dict(base)
        row["tax_category"] = td.get("data-category", "")
        row["tax_type"] = td.get("data-type", "")
        amount_el = td.find(class_=lambda c: c and "amount" in c.lower())
        row["amount"] = amount_el.get_text(strip=True) if amount_el else ""
        rows.append(row)

    return rows


def main():
    print(f"Reading {INPUT_CSV}...")
    with open(INPUT_CSV, newline="", encoding="utf-8") as f:
        parcels = [row["parcelid"] for row in csv.DictReader(f) if row.get("parcelid")]

    unique_parcels = list(dict.fromkeys(parcels))  # preserve order, deduplicate
    print(f"Found {len(unique_parcels)} unique parcel IDs", flush=True)

    session, token = make_session()
    print("Session established", flush=True)

    results = []
    not_found = []

    for i, parcelid in enumerate(unique_parcels):
        countypay_id = to_countypay_id(parcelid)

        try:
            soup, token, found = fetch_parcel(session, token, countypay_id)
        except requests.RequestException as e:
            print(f"  [{i+1}] ERROR {parcelid}: {e}")
            # Refresh session on network error
            try:
                session, token = make_session()
                soup, token, found = fetch_parcel(session, token, countypay_id)
            except Exception:
                not_found.append(parcelid)
                time.sleep(DELAY_SECONDS)
                continue

        if found:
            rows = parse_amounts_page(soup, parcelid, countypay_id)
            results.extend(rows)
            categories = set(r["tax_category"] for r in rows)
            label = "DELINQUENT" if "Delinquent" in categories else "ok"
            print(f"  [{i+1}/{len(unique_parcels)}] {label:<12} {parcelid}  ({len(rows)} records)", flush=True)
        else:
            not_found.append(parcelid)
            print(f"  [{i+1}] not found   {parcelid}", flush=True)

        time.sleep(DELAY_SECONDS)

        # Refresh session every 200 requests to avoid expiry
        if (i + 1) % 200 == 0:
            print("  Refreshing session...")
            session, token = make_session()

    if not results:
        print("No results collected.")
        return

    fieldnames = ["parcelid", "countypay_id", "taxpayer_id", "tax_owner_name",
                  "tax_mailing_address", "tax_category", "tax_type", "amount"]

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print(f"\nSaved {len(results)} tax entries for {len(unique_parcels) - len(not_found)} parcels → {OUTPUT_CSV}")
    print(f"Not found: {len(not_found)} parcels")
    if not_found:
        print("  Sample:", not_found[:5])


if __name__ == "__main__":
    main()