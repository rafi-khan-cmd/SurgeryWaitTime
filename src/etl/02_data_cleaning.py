"""
02_data_cleaning.py
Comprehensive data cleaning: outlier detection, missing data handling, standardization
"""
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))
from utils.config import PROCESSED_DATA_DIR
from utils.helpers import setup_logging, save_dataframe, load_dataframe, get_timestamp

logger = setup_logging()

def clean_data_types(df):
    """
    Clean and convert data types
    """
    logger.info("Cleaning data types...")
    
    df_clean = df.copy()
    
    # Convert Data_year to numeric
    if 'Data_year' in df_clean.columns:
        df_clean['Data_year'] = pd.to_numeric(df_clean['Data_year'], errors='coerce')
    
    # Convert Indicator_result to numeric
    if 'Indicator_result' in df_clean.columns:
        df_clean['Indicator_result'] = pd.to_numeric(df_clean['Indicator_result'], errors='coerce')
    
    # Clean text columns - strip whitespace and handle NaN
    text_cols = ['Reporting_level', 'Province', 'Region', 'Indicator', 'Metric', 'Unit_of_measurement']
    for col in text_cols:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].astype(str).str.strip().replace('nan', np.nan)
            df_clean[col] = df_clean[col].replace('', np.nan)
    
    logger.info("Data type cleaning completed")
    return df_clean

def handle_missing_values(df):
    """
    Handle missing values appropriately
    """
    logger.info("Handling missing values...")
    
    df_clean = df.copy()
    
    # Log missing values before cleaning
    missing_before = df_clean.isnull().sum()
    logger.info(f"Missing values before cleaning:\n{missing_before[missing_before > 0]}")
    
    # For Indicator_result, we'll keep NaN as it may be legitimate (no data available)
    # But we can remove rows where all key fields are missing
    key_fields = ['Province', 'Indicator', 'Metric', 'Data_year']
    if all(col in df_clean.columns for col in key_fields):
        initial_rows = len(df_clean)
        df_clean = df_clean.dropna(subset=key_fields)
        removed = initial_rows - len(df_clean)
        if removed > 0:
            logger.info(f"Removed {removed} rows with all key fields missing")
    
    # Standardize 'nan' strings to actual NaN
    df_clean = df_clean.replace(['nan', 'NaN', 'None', ''], np.nan)
    
    missing_after = df_clean.isnull().sum()
    logger.info(f"Missing values after cleaning:\n{missing_after[missing_after > 0]}")
    
    return df_clean

def detect_outliers(df):
    """
    Detect outliers using IQR and Z-score methods
    """
    logger.info("Detecting outliers...")
    
    df_clean = df.copy()
    
    # Only detect outliers for Indicator_result (wait times and volumes)
    if 'Indicator_result' not in df_clean.columns:
        return df_clean, pd.DataFrame()
    
    # Filter to numeric values only
    numeric_data = df_clean[df_clean['Indicator_result'].notna()].copy()
    
    if len(numeric_data) == 0:
        logger.info("No numeric data for outlier detection")
        return df_clean, pd.DataFrame()
    
    outlier_flags = []
    
    # Group by Metric type to detect outliers within each metric type
    for metric in numeric_data['Metric'].dropna().unique():
        metric_data = numeric_data[numeric_data['Metric'] == metric]['Indicator_result']
        
        if len(metric_data) < 10:  # Need sufficient data
            continue
        
        # IQR method
        Q1 = metric_data.quantile(0.25)
        Q3 = metric_data.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 3 * IQR  # Using 3*IQR for more conservative detection
        upper_bound = Q3 + 3 * IQR
        
        # Z-score method (for values more than 3 standard deviations away)
        mean = metric_data.mean()
        std = metric_data.std()
        
        if std > 0:
            z_lower = mean - 3 * std
            z_upper = mean + 3 * std
        else:
            z_lower = lower_bound
            z_upper = upper_bound
        
        # Combine bounds
        final_lower = min(lower_bound, z_lower)
        final_upper = max(upper_bound, z_upper)
        
        # Flag outliers
        mask = (numeric_data['Metric'] == metric)
        outlier_mask = (numeric_data.loc[mask, 'Indicator_result'] < final_lower) | \
                      (numeric_data.loc[mask, 'Indicator_result'] > final_upper)
        
        outlier_flags.extend([{
            'Province': row['Province'],
            'Indicator': row['Indicator'],
            'Metric': metric,
            'Data_year': row['Data_year'],
            'Indicator_result': row['Indicator_result'],
            'Outlier_method': 'IQR_ZScore',
            'Lower_bound': final_lower,
            'Upper_bound': final_upper
        } for idx, row in numeric_data[mask][outlier_mask].iterrows()])
    
    outliers_df = pd.DataFrame(outlier_flags)
    logger.info(f"Detected {len(outliers_df)} potential outliers")
    
    # Add outlier flag to main dataframe (but don't remove them - just flag)
    df_clean['is_outlier'] = False
    if len(outliers_df) > 0:
        for _, outlier in outliers_df.iterrows():
            mask = (
                (df_clean['Province'] == outlier['Province']) &
                (df_clean['Indicator'] == outlier['Indicator']) &
                (df_clean['Metric'] == outlier['Metric']) &
                (df_clean['Data_year'] == outlier['Data_year']) &
                (df_clean['Indicator_result'] == outlier['Indicator_result'])
            )
            df_clean.loc[mask, 'is_outlier'] = True
    
    return df_clean, outliers_df

def standardize_values(df):
    """
    Standardize values (provinces, procedures, metrics)
    """
    logger.info("Standardizing values...")
    
    df_clean = df.copy()
    
    # Standardize province names (handle variations)
    if 'Province' in df_clean.columns:
        province_mapping = {
            'British Columbia': 'British Columbia',
            'B.C.': 'British Columbia',
            'Alberta': 'Alberta',
            'Saskatchewan': 'Saskatchewan',
            'Manitoba': 'Manitoba',
            'Ontario': 'Ontario',
            'Quebec': 'Quebec',
            'New Brunswick': 'New Brunswick',
            'N.B.': 'New Brunswick',
            'Nova Scotia': 'Nova Scotia',
            'N.S.': 'Nova Scotia',
            'Prince Edward Island': 'Prince Edward Island',
            'P.E.I.': 'Prince Edward Island',
            'Newfoundland and Labrador': 'Newfoundland and Labrador',
            'N.L.': 'Newfoundland and Labrador',
            'Yukon': 'Yukon',
            'Northwest Territories': 'Northwest Territories',
            'N.W.T.': 'Northwest Territories',
            'Nunavut': 'Nunavut',
            'Canada': 'Canada'
        }
        df_clean['Province'] = df_clean['Province'].replace(province_mapping)
    
    # Standardize metric names
    if 'Metric' in df_clean.columns:
        metric_mapping = {
            '50th Percentile': '50th_Percentile',
            '90th Percentile': '90th_Percentile',
            '% Meeting Benchmark': 'Percent_Meeting_Benchmark',
            'Volume': 'Volume'
        }
        df_clean['Metric'] = df_clean['Metric'].replace(metric_mapping)
    
    # Standardize reporting level
    if 'Reporting_level' in df_clean.columns:
        df_clean['Reporting_level'] = df_clean['Reporting_level'].str.strip()
    
    logger.info("Value standardization completed")
    return df_clean

def clean_data(df):
    """
    Main data cleaning function
    """
    logger.info("Starting data cleaning process...")
    
    # Step 1: Clean data types
    df_clean = clean_data_types(df)
    
    # Step 2: Handle missing values
    df_clean = handle_missing_values(df_clean)
    
    # Step 3: Standardize values
    df_clean = standardize_values(df_clean)
    
    # Step 4: Detect outliers (flag but don't remove)
    df_clean, outliers_df = detect_outliers(df_clean)
    
    logger.info(f"Data cleaning completed. Final shape: {df_clean.shape}")
    
    return df_clean, outliers_df

if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("Starting Data Cleaning Process")
    logger.info("=" * 50)
    
    try:
        # Load extracted data
        input_file = PROCESSED_DATA_DIR / "01_extracted_raw_data.csv"
        if not input_file.exists():
            logger.error(f"Input file not found: {input_file}")
            logger.info("Please run 01_extract_data.py first")
            sys.exit(1)
        
        df_raw = load_dataframe(input_file, file_format='csv')
        logger.info(f"Loaded {len(df_raw)} rows for cleaning")
        
        # Clean data
        df_clean, outliers_df = clean_data(df_raw)
        
        # Save cleaned data
        output_file = PROCESSED_DATA_DIR / "02_cleaned_data.csv"
        save_dataframe(df_clean, output_file, file_format='csv')
        logger.info(f"Saved cleaned data to {output_file}")
        
        # Save outliers report
        if len(outliers_df) > 0:
            outliers_file = PROCESSED_DATA_DIR / "02_outliers_detected.csv"
            save_dataframe(outliers_df, outliers_file, file_format='csv')
            logger.info(f"Saved outliers report to {outliers_file}")
        
        logger.info("=" * 50)
        logger.info("Data Cleaning Completed Successfully")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"Data cleaning failed: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)

