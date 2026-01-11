import sys
import os
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from quantify_stock.screener.run import run_screener

def main():
    # Define a small universe
    symbols = ["000001", "600519"] # Ping An, Moutai
    
    print("Running minimal screener...")
    # Note: This will attempt to fetch data using akshare. 
    # Ensure internet connection is available.
    
    try:
        df = run_screener(
            symbols=symbols,
            start_date="20231001",
            end_date="20231031",
            output_path="output/minimal_result.csv"
        )
        
        if not df.empty:
            print("\nTop 5 rows:")
            print(df.head())
            print(f"\nResults saved to output/minimal_result.csv")
        else:
            print("No results found.")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
