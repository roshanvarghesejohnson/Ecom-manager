#!/usr/bin/env python3
"""Extract Flipkart data from Excel 'Cash Back Report' sheet and convert to CSV."""
import sys
from pathlib import Path

import pandas as pd

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

def extract_cash_back_report_to_csv(excel_path: str, output_csv_path: str = None):
    """
    Extract data from 'Cash Back Report' sheet in Excel file and save as CSV.
    
    Args:
        excel_path: Path to the Excel file
        output_csv_path: Optional output CSV path. Defaults to flipkart_min.csv in sample_data
    """
    excel_file = Path(excel_path)
    if not excel_file.exists():
        raise FileNotFoundError(f"Excel file not found: {excel_path}")
    
    # Default output path
    if output_csv_path is None:
        sample_data_dir = Path(__file__).resolve().parents[2] / "sample_data"
        sample_data_dir.mkdir(exist_ok=True)
        output_csv_path = sample_data_dir / "flipkart_min.csv"
    else:
        output_csv_path = Path(output_csv_path)
    
    print(f"Reading Excel file: {excel_file}")
    print(f"Looking for sheet: 'Cash Back Report'")
    
    try:
        # Read the 'Cash Back Report' sheet
        df = pd.read_excel(excel_file, sheet_name="Cash Back Report")
        print(f"Found {len(df)} rows in 'Cash Back Report' sheet")
        print(f"Columns: {list(df.columns)}")
        
        # Ensure required columns exist or can be mapped
        # The parser will handle column name variations, but we should preserve original structure
        print(f"\nSaving to: {output_csv_path}")
        df.to_csv(output_csv_path, index=False)
        print(f"✅ Successfully extracted {len(df)} rows to {output_csv_path}")
        
        # Show first few rows
        print(f"\nFirst few rows:")
        print(df.head().to_string())
        
        return output_csv_path
        
    except ValueError as e:
        if "Worksheet named 'Cash Back Report' not found" in str(e):
            print(f"❌ Error: Sheet 'Cash Back Report' not found in Excel file")
            print(f"Available sheets: {pd.ExcelFile(excel_file).sheet_names}")
            raise
        else:
            raise
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        raise


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python extract_flipkart_from_excel.py <excel_file_path> [output_csv_path]")
        print("\nExample:")
        print("  python extract_flipkart_from_excel.py /path/to/flipkart_data.xlsx")
        print("  python extract_flipkart_from_excel.py /path/to/flipkart_data.xlsx /path/to/output.csv")
        sys.exit(1)
    
    excel_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        extract_cash_back_report_to_csv(excel_path, output_path)
    except Exception as e:
        print(f"Failed: {e}")
        sys.exit(1)

