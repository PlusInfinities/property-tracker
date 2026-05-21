# Arkansas Property Data Extractor

This Python script extracts all property data from the Arkansas GIS API for a specified city. The API has a 200 record limit per request, so this script handles pagination to retrieve all available records.

## Features

- Extracts all property records for a given city (default: NASHVILLE)
- Handles API pagination automatically
- Saves data in both JSON and CSV formats
- Provides summary statistics
- Includes error handling and rate limiting

## Installation

1. Install Python 3.6 or higher
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage
```bash
python extract_arkansas_properties.py
```

This will extract all properties for Nashville, Arkansas and save them to:
- `arkansas_properties.json` (GeoJSON format)
- `arkansas_properties.csv` (CSV format)

### Customizing the City

To extract data for a different city, modify the script or create a custom version:

```python
# Change the city name in the main() function
properties = extract_all_properties("YOUR_CITY_NAME")
```

## Output Files

- **arkansas_properties.json**: Complete GeoJSON file with all property data including geometry
- **arkansas_properties.csv**: CSV file with flattened property data for easy analysis

## Data Fields

The extracted data includes:
- Property details (parcel ID, legal description, etc.)
- Owner information
- Address information
- Assessment values
- Geographic coordinates
- Tax information
- And more...

## API Information

This script uses the Arkansas GIS Feature Service:
- Base URL: `https://gis.arkansas.gov/arcgis/rest/services/FEATURESERVICES/Planning_Cadastre/FeatureServer/6/query`
- Data source: DataScout OneMap
- Update frequency: As provided by the state

## Notes

- The script includes a 0.5-second delay between requests to be respectful to the API
- All data is extracted in GeoJSON format and converted to CSV for analysis
- The script handles errors gracefully and provides progress updates

