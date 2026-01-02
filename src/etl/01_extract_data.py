"""
01_extract_data.py
Extract data from Excel source file and perform initial data exploration
"""
import pandas as pd
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))
from utils.config import SOURCE_EXCEL_FILE, SOURCE_SHEET_NAME, PROCESSED_DATA_DIR
from utils.helpers import setup_logging, save_dataframe, get_timestamp

logger = setup_logging()

def extract_excel_data(file_path, sheet_name):
    """
    Extract data from Excel file
    
    Parameters:
    -----------
    file_path : Path or str
        Path to Excel file
    sheet_name : str
        Name of sheet to extract
    
    Returns:
    --------
    pd.DataFrame
        Extracted raw data
    """
    logger.info(f"Extracting data from {file_path}, sheet: {sheet_name}")
    
    try:
        # Read the Excel file
        df = pd.read_excel(file_path, sheet_name=sheet_name, header=0)
        
        # The first row contains the actual column names
        # Get the header row
        header_row = df.iloc[0].values
        df.columns = header_row
        df = df.iloc[1:].reset_index(drop=True)
        
        # Rename columns to more standard names
        column_mapping = {
            'Reporting level': 'Reporting_level',
            'Province': 'Province',
            'Region': 'Region',
            'Indicator': 'Indicator',
            'Metric': 'Metric',
            'Data year': 'Data_year',
            'Unit of measurement': 'Unit_of_measurement',
            'Indicator result': 'Indicator_result'
        }
        
        # Rename columns
        df = df.rename(columns=column_mapping)
        
        # Keep only the columns we need
        required_cols = ['Reporting_level', 'Province', 'Region', 'Indicator', 
                        'Metric', 'Data_year', 'Unit_of_measurement', 'Indicator_result']
        available_cols = [col for col in required_cols if col in df.columns]
        df = df[available_cols].copy()
        
        logger.info(f"Extracted {len(df)} rows and {len(df.columns)} columns")
        logger.info(f"Columns: {df.columns.tolist()}")
        
        # Save raw extracted data
        output_file = PROCESSED_DATA_DIR / f"01_raw_extracted_{get_timestamp()}.csv"
        save_dataframe(df, output_file, file_format='csv')
        logger.info(f"Saved raw extracted data to {output_file}")
        
        return df
        
    except Exception as e:
        logger.error(f"Error extracting data: {str(e)}")
        raise

def explore_data(df):
    """
    Perform initial data exploration
    """
    logger.info("Performing initial data exploration...")
    
    logger.info(f"\nDataset shape: {df.shape}")
    logger.info(f"\nColumn names: {df.columns.tolist()}")
    logger.info(f"\nData types:\n{df.dtypes}")
    logger.info(f"\nMissing values:\n{df.isnull().sum()}")
    logger.info(f"\nFirst few rows:\n{df.head()}")
    
    # Basic statistics for numeric columns
    numeric_cols = df.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        logger.info(f"\nBasic statistics:\n{df[numeric_cols].describe()}")
    
    # Unique values in key columns
    for col in ['Province', 'Indicator', 'Metric', 'Data_year']:
        if col in df.columns:
            unique_vals = df[col].dropna().unique()
            try:
                sorted_vals = sorted(unique_vals)[:10]
                logger.info(f"\nUnique {col} values ({len(unique_vals)}): {sorted_vals}...")
            except TypeError:
                # If sorting fails (mixed types), just show first 10
                logger.info(f"\nUnique {col} values ({len(unique_vals)}): {list(unique_vals)[:10]}...")

if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("Starting Data Extraction Process")
    logger.info("=" * 50)
    
    try:
        # Extract data
        df_raw = extract_excel_data(SOURCE_EXCEL_FILE, SOURCE_SHEET_NAME)
        
        # Explore data
        explore_data(df_raw)
        
        # Save to processed directory for next step
        output_file = PROCESSED_DATA_DIR / "01_extracted_raw_data.csv"
        save_dataframe(df_raw, output_file, file_format='csv')
        
        logger.info("=" * 50)
        logger.info("Data Extraction Completed Successfully")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"Data extraction failed: {str(e)}")
        sys.exit(1)

