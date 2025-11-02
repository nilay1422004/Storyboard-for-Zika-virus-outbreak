import pandas as pd
import numpy as np
from datetime import datetime

def clean_tableau_dataset():
    # Read the CSV file
    try:
        df = pd.read_csv('Tableau-Dataset.csv')
    except Exception as e:
        print(f"Error reading file: {e}")
        return None

    # Remove quotes from column names and data
    df.columns = df.columns.str.strip('"')
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].str.strip('"')

    # Convert date format
    def standardize_date(date_str):
        try:
            # Handle various date formats
            parts = date_str.split('/')
            day = int(parts[0])
            month = int(parts[1])
            year = int(parts[2])
            
            # Validate and fix date components
            if month > 12:  # Fix swapped month/day
                month, day = day, month
            
            # Validate days per month
            days_in_month = {
                1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30,
                7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31
            }
            if day > days_in_month[month]:
                day = days_in_month[month]
            
            # Format date consistently as dd/mm/yyyy
            return f"{day:02d}/{month:02d}/{year:04d}"
        except:
            return None

    df['Date'] = df['Date'].apply(standardize_date)

    # Remove rows with invalid dates
    df = df.dropna(subset=['Date'])

    # Convert numeric columns and handle errors
    numeric_cols = ['Avg Temp Anomaly (°C)', 'Healthcare Spend (M USD)', 
                   'Cumulative Emissions (tons CO2)', 'Zika Incidence Rate (per 100k)',
                   'Confirmed Case Ratio (%)', 'Population (M)']

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Handle missing values with forward fill and backward fill within each country
    df = df.sort_values(['Entity', 'Date'])
    df[numeric_cols] = df.groupby('Entity')[numeric_cols].transform(
        lambda x: x.fillna(method='ffill').fillna(method='bfill')
    )

    # Remove any remaining rows with NaN values
    df = df.dropna()

    # Remove duplicates
    df = df.drop_duplicates()

    # Validate and constrain values to reasonable ranges
    constraints = {
        'Avg Temp Anomaly (°C)': (-10, 10),
        'Healthcare Spend (M USD)': (0, None),
        'Cumulative Emissions (tons CO2)': (0, None),
        'Zika Incidence Rate (per 100k)': (0, 100),
        'Confirmed Case Ratio (%)': (0, 100),
        'Population (M)': (0, None)
    }

    for col, (min_val, max_val) in constraints.items():
        if min_val is not None:
            df = df[df[col] >= min_val]
        if max_val is not None:
            df = df[df[col] <= max_val]

    # Round numeric values appropriately
    rounding = {
        'Avg Temp Anomaly (°C)': 2,
        'Healthcare Spend (M USD)': 0,
        'Cumulative Emissions (tons CO2)': 0,
        'Zika Incidence Rate (per 100k)': 2,
        'Confirmed Case Ratio (%)': 1,
        'Population (M)': 1
    }

    for col, decimals in rounding.items():
        df[col] = df[col].round(decimals)

    # Sort the dataset
    df = df.sort_values(['Entity', 'Date'])

    # Reset index
    df = df.reset_index(drop=True)

    # Save cleaned dataset
    try:
        df.to_csv('Tableau-Dataset-Cleaned.csv', index=False)
        print("Cleaned dataset saved successfully")
        print(f"Original shape: {df.shape}")
        print("\nSummary of cleaning:")
        print(f"Number of unique countries: {df['Entity'].nunique()}")
        print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")
        
        # Print summary statistics for numeric columns
        print("\nNumeric columns summary:")
        for col in numeric_cols:
            non_zero = (df[col] > 0).sum()
            total = len(df[col])
            print(f"{col}:")
            print(f"  Range: {df[col].min():.2f} to {df[col].max():.2f}")
            print(f"  Non-zero values: {non_zero}/{total} ({(non_zero/total)*100:.1f}%)")
    
    except Exception as e:
        print(f"Error saving file: {e}")
        try:
            df.to_csv('Tableau-Dataset-Cleaned-Backup.csv', index=False)
            print("Saved to backup file instead")
        except:
            print("Failed to save dataset")

    return df

if __name__ == "__main__":
    clean_tableau_dataset()