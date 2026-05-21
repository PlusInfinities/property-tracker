import os
import requests
import json
import time
from typing import List, Dict, Any

def extract_all_properties(city: str = "NASHVILLE") -> List[Dict[str, Any]]:
    """
    Extract all property data from Arkansas GIS API for a given city.
    
    Args:
        city: The city name to search for (default: "NASHVILLE")
    
    Returns:
        List of all property records
    """
    base_url = "https://gis.arkansas.gov/arcgis/rest/services/FEATURESERVICES/Planning_Cadastre/FeatureServer/6/query"
    
    all_properties = []
    offset = 0
    max_records = 200  # API limit per request
    has_more_data = True
    
    print(f"Starting extraction for city: {city}")
    
    while has_more_data:
        # Construct the query parameters
        params = {
            'where': f"adrcity='{city}'",
            'outFields': '*',
            'f': 'geojson',
            'resultOffset': offset,
            'resultRecordCount': max_records
        }
        
        try:
            print(f"Fetching records {offset + 1} to {offset + max_records}...")
            response = requests.get(base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Check if we got any features
            if 'features' in data and data['features']:
                features = data['features']
                all_properties.extend(features)
                print(f"Retrieved {len(features)} records (Total so far: {len(all_properties)})")
                
                # Check if we've reached the end
                if len(features) < max_records:
                    has_more_data = False
                    print("Reached end of data")
                else:
                    offset += max_records
                    
            else:
                print("No more features found")
                has_more_data = False
                
            # Add a small delay to be respectful to the API
            time.sleep(0.5)
            
        except requests.exceptions.RequestException as e:
            print(f"Error making request: {e}")
            break
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}")
            break
        except Exception as e:
            print(f"Unexpected error: {e}")
            break
    
    print(f"\nExtraction complete! Total records retrieved: {len(all_properties)}")
    return all_properties

def save_to_json(data: List[Dict[str, Any]], filename: str = "arkansas_properties.json"):
    """Save the extracted data to a JSON file."""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")
    except Exception as e:
        print(f"Error saving to file: {e}")

def save_to_csv(data: List[Dict[str, Any]], filename: str = "arkansas_properties.csv"):
    """Save the extracted data to a CSV file."""
    import csv
    
    if not data:
        print("No data to save")
        return
    
    try:
        # Get all unique field names from all records
        all_fields = set()
        for record in data:
            if 'properties' in record:
                all_fields.update(record['properties'].keys())
        
        # Add geometry fields
        all_fields.add('geometry_type')
        all_fields.add('coordinates')
        
        # Write CSV
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=sorted(all_fields))
            writer.writeheader()
            
            for record in data:
                row = {}
                if 'properties' in record:
                    row.update(record['properties'])
                if 'geometry' in record:
                    row['geometry_type'] = record['geometry'].get('type', '')
                    row['coordinates'] = str(record['geometry'].get('coordinates', ''))
                
                writer.writerow(row)
        
        print(f"Data saved to {filename}")
    except Exception as e:
        print(f"Error saving to CSV: {e}")

def main():
    """Main function to run the extraction."""
    print("Arkansas Property Data Extractor")
    print("=" * 40)
    
    # Extract all properties
    properties = extract_all_properties("NASHVILLE")
    
    if properties:
        os.makedirs("data", exist_ok=True)

        # Save to JSON
        save_to_json(properties, "data/arkansas_properties.json")

        # Save to CSV
        save_to_csv(properties, "data/arkansas_properties.csv")
        
        # Print summary statistics
        print(f"\nSummary:")
        print(f"Total properties: {len(properties)}")
        
        # Count by parcel type
        parcel_types = {}
        for prop in properties:
            if 'properties' in prop and 'parceltype' in prop['properties']:
                ptype = prop['properties']['parceltype']
                parcel_types[ptype] = parcel_types.get(ptype, 0) + 1
        
        if parcel_types:
            print(f"Parcel types:")
            for ptype, count in sorted(parcel_types.items()):
                print(f"  {ptype}: {count}")
        
        # Count by owner
        owners = {}
        for prop in properties:
            if 'properties' in prop and 'ownername' in prop['properties']:
                owner = prop['properties']['ownername']
                owners[owner] = owners.get(owner, 0) + 1
        
        print(f"Unique owners: {len(owners)}")
        
        # Show some sample data
        print(f"\nSample record:")
        if properties:
            sample = properties[0]
            print(json.dumps(sample, indent=2)[:500] + "...")
    
    else:
        print("No data extracted")

if __name__ == "__main__":
    main()
