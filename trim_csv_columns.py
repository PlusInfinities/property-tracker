import pandas as pd
import sys
from pathlib import Path

def trim_csv_columns(input_file: str, output_file: str = None):
    """
    Trim the Arkansas properties CSV to only include specified columns.
    
    Args:
        input_file: Path to the input CSV file
        output_file: Path to the output CSV file (optional, defaults to input_file_trimmed.csv)
    """
    
    # Define the columns to keep
    columns_to_keep = [
        'sourcedate', 
        'ownername',
        'adrlabel',
        'parceltype',
        'assessvalue',
        'impvalue',
        'landvalue',
        'subdivision',
        'taxarea',
        'taxcode',
        'totalvalue'
    ]
    
    try:
        print(f"Reading CSV file: {input_file}")
        # Read the CSV file
        df = pd.read_csv(input_file)
        
        print(f"Original file has {len(df)} rows and {len(df.columns)} columns")
        print(f"Original columns: {list(df.columns)}")
        
        # Check which columns exist in the file
        missing_columns = [col for col in columns_to_keep if col not in df.columns]
        if missing_columns:
            print(f"Warning: The following columns are missing from the file: {missing_columns}")
            # Only keep columns that exist
            columns_to_keep = [col for col in columns_to_keep if col in df.columns]
            print(f"Keeping only existing columns: {columns_to_keep}")
        
        # Select only the specified columns
        df_trimmed = df[columns_to_keep]
        
        # Generate output filename if not provided
        if output_file is None:
            input_path = Path(input_file)
            output_file = input_path.parent / f"arkansas_properties_trimmed{input_path.suffix}"
        
        # Save the trimmed dataframe
        df_trimmed.to_csv(output_file, index=False)
        
        print(f"Trimmed file saved as: {output_file}")
        print(f"Trimmed file has {len(df_trimmed)} rows and {len(df_trimmed.columns)} columns")
        print(f"Kept columns: {list(df_trimmed.columns)}")
        
        # Show sample of the trimmed data
        print(f"\nSample of trimmed data:")
        print(df_trimmed.head())
        
        return df_trimmed
        
    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found.")
        return None
    except Exception as e:
        print(f"Error processing file: {e}")
        return None

def main():
    """Main function to run the CSV trimming."""
    input_file = "data/arkansas_properties.csv"
    
    # Check if input file exists
    if not Path(input_file).exists():
        print(f"Error: Input file '{input_file}' not found.")
        print("Please make sure the file exists in the current directory.")
        return
    
    print("Arkansas Properties CSV Trimmer")
    print("=" * 40)
    
    # Trim the CSV file
    trimmed_df = trim_csv_columns(input_file)
    
    if trimmed_df is not None:
        print(f"\nSuccessfully trimmed the CSV file!")
        print(f"Output file: arkansas_properties_trimmed.csv")
        
        # Show some statistics
        print(f"\nStatistics:")
        print(f"Total records: {len(trimmed_df)}")
        
        # Count non-null values for each column
        print(f"\nNon-null value counts:")
        for col in trimmed_df.columns:
            non_null_count = trimmed_df[col].notna().sum()
            print(f"  {col}: {non_null_count}/{len(trimmed_df)} ({non_null_count/len(trimmed_df)*100:.1f}%)")
        
        # Show unique values for categorical columns
        categorical_cols = ['parceltype', 'taxcode']
        for col in categorical_cols:
            if col in trimmed_df.columns:
                unique_vals = trimmed_df[col].nunique()
                print(f"  {col}: {unique_vals} unique values")
    
    else:
        print("Failed to trim the CSV file.")

if __name__ == "__main__":
    main()
