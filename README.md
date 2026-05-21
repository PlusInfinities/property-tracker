# Howard County Property Tracker

A property intelligence platform for Howard County, Arkansas — built for buyers, sellers, and zoning professionals who need a clear, up-to-date picture of local parcels.

For technical setup and development details, see [DEVELOPMENT.md](DEVELOPMENT.md).

---

## Who This Is For

**Property Buyers**
Browse available parcels, filter by location and type, and send a direct expression of interest to a property owner — including your proposed price. No cold calls, no guesswork about who owns what.

**Property Sellers**
Mark your parcel as available and list your asking price so that interested buyers can find you. Visibility without the hassle of listing on an external platform.

**Zoning Professionals**
Analyze the full parcel landscape across Nashville and Howard County — filter by parcel type, review tax status, and identify patterns to inform zoning decisions and land use planning.

---

## What You Can Do

- **Browse an interactive map** of all parcels in Nashville, AR, with ownership and parcel details on click
- **Search the property directory** and filter by owner, address, parcel type, or tax status
- **View analytics** on parcel distribution, assessed values, and delinquency trends across the county
- **Express interest in a property** — ping an owner with your name and a proposed purchase price
- **List a property for sale** — mark your parcel as available with an asking price for buyers to find

---

## Coverage

Currently covers **Nashville, Arkansas (Howard County)**. Data is sourced from the Arkansas GIS cadastral layer and Howard County tax records.

---

## Accessing the Platform

The dashboard runs locally via Docker. Once started, open your browser to:

| View | URL |
|---|---|
| Interactive Map | http://localhost:8080/property_map.html |
| Property Directory | http://localhost:8080/property_directory.html |
| Analytics Dashboard | http://localhost:8080/property_dashboard.html |

To start the platform:

```
docker compose up -d dashboard
```
