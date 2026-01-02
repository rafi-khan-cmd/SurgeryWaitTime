"""
05_transform_and_load.py
Transform data for star schema and load into SQL database
"""
import pandas as pd
import numpy as np
import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from datetime import datetime

sys.path.append(str(Path(__file__).parent.parent))
from utils.config import DATABASE_URL, PROCESSED_DATA_DIR
from utils.helpers import setup_logging, load_dataframe, get_timestamp

logger = setup_logging()

def load_sql_schema(engine):
    """Load SQL schema from file"""
    logger.info("Loading database schema...")
    
    schema_file = Path(__file__).parent.parent.parent / "src" / "sql" / "schema" / "01_create_tables.sql"
    
    if not schema_file.exists():
        logger.error(f"Schema file not found: {schema_file}")
        raise FileNotFoundError(f"Schema file not found: {schema_file}")
    
    with open(schema_file, 'r') as f:
        schema_sql = f.read()
    
    # Execute schema creation using begin() for transaction
    with engine.begin() as conn:
        # Split by semicolon and execute each statement
        statements = [s.strip() for s in schema_sql.split(';') if s.strip()]
        for statement in statements:
            # Skip comments
            if statement.startswith('--'):
                continue
            # Remove inline comments
            statement = statement.split('--')[0].strip()
            if not statement:
                continue
            try:
                conn.execute(text(statement))
            except Exception as e:
                error_msg = str(e).lower()
                # Ignore "table already exists" errors for DROP statements
                # Ignore "no such table" errors for DROP statements  
                if "already exists" in error_msg or ("no such table" in error_msg and "drop" in statement.lower()):
                    pass  # Expected errors, ignore
                else:
                    logger.warning(f"Schema statement warning: {e}")
                    logger.warning(f"Statement was: {statement[:100]}")
    
    logger.info("Database schema loaded")

def create_dimension_tables(engine, df):
    """Create and populate dimension tables"""
    logger.info("Creating dimension tables...")
    
    # Dimension: Province
    logger.info("Creating dim_province...")
    provinces = df['Province'].dropna().unique()
    province_data = []
    for province in provinces:
        province_code = province.upper().replace(' ', '_')[:10]  # Simple code generation
        is_canada = 1 if province == 'Canada' else 0
        province_data.append({
            'province_code': province_code,
            'province_name': province,
            'region': None,  # Could be enhanced with region mapping
            'is_canada_total': is_canada
        })
    
    # Clear existing data first (if table exists)
    with engine.connect() as conn:
        try:
            conn.execute(text("DELETE FROM dim_province"))
            conn.commit()
        except Exception:
            pass  # Table doesn't exist yet, that's okay
    
    province_df = pd.DataFrame(province_data)
    # Insert data - SQLite will auto-generate province_id
    province_df.to_sql('dim_province', engine, if_exists='append', index=False)
    
    # Get province IDs back
    with engine.connect() as conn:
        province_mapping = pd.read_sql("SELECT province_id, province_name FROM dim_province", conn)
    logger.info(f"Created {len(province_mapping)} province records")
    
    # Dimension: Procedure
    logger.info("Creating dim_procedure...")
    procedures = df['Indicator'].dropna().unique()
    procedure_data = []
    for procedure in procedures:
        procedure_code = procedure.upper().replace(' ', '_').replace(',', '')[:20]
        # Categorize procedures
        category = 'Other'
        if 'Cancer' in procedure:
            category = 'Cancer Surgery'
        elif 'CABG' in procedure or 'Cardiac' in procedure:
            category = 'Cardiac'
        elif 'Cataract' in procedure:
            category = 'Ophthalmology'
        elif 'Hip' in procedure or 'Knee' in procedure:
            category = 'Orthopedics'
        elif 'Scan' in procedure or 'MRI' in procedure:
            category = 'Diagnostic'
        
        procedure_data.append({
            'procedure_code': procedure_code,
            'procedure_name': procedure,
            'procedure_category': category,
            'priority_level': None  # Could be enhanced
        })
    
    # Clear existing data first (if table exists)
    with engine.connect() as conn:
        try:
            conn.execute(text("DELETE FROM dim_procedure"))
            conn.commit()
        except Exception:
            pass  # Table doesn't exist yet, that's okay
    
    procedure_df = pd.DataFrame(procedure_data)
    procedure_df.to_sql('dim_procedure', engine, if_exists='append', index=False)
    
    with engine.connect() as conn:
        procedure_mapping = pd.read_sql("SELECT procedure_id, procedure_name FROM dim_procedure", conn)
    logger.info(f"Created {len(procedure_mapping)} procedure records")
    
    # Dimension: Time
    logger.info("Creating dim_time...")
    years = sorted(df['Data_year'].dropna().unique())
    time_data = []
    for year in years:
        year_int = int(year)
        fiscal_year = f"FY{year_int}"
        quarter = ((year_int - 2008) % 4) + 1  # Simple quarter assignment
        quarter_name = f"Q{quarter}"
        is_leap = 1 if year_int % 4 == 0 and (year_int % 100 != 0 or year_int % 400 == 0) else 0
        
        time_data.append({
            'time_id': year_int,
            'data_year': year_int,
            'fiscal_year': fiscal_year,
            'quarter': quarter,
            'quarter_name': quarter_name,
            'is_leap_year': is_leap
        })
    
    time_df = pd.DataFrame(time_data)
    time_df.to_sql('dim_time', engine, if_exists='append', index=False)
    logger.info(f"Created {len(time_df)} time records")
    
    # Dimension: Metric
    logger.info("Creating dim_metric...")
    metrics_info = {
        '50th_Percentile': {'unit': 'Days', 'is_percentile': 1, 'percentile_value': 50},
        '90th_Percentile': {'unit': 'Days', 'is_percentile': 1, 'percentile_value': 90},
        'Percent_Meeting_Benchmark': {'unit': 'Proportion', 'is_percentile': 0, 'percentile_value': None},
        'Volume': {'unit': 'Number of cases', 'is_percentile': 0, 'percentile_value': None}
    }
    
    metric_data = []
    for metric_name in df['Metric'].dropna().unique():
        if pd.isna(metric_name):
            continue
        
        metric_code = metric_name.upper().replace(' ', '_').replace('%', 'PCT')
        info = metrics_info.get(metric_name, {'unit': 'Unknown', 'is_percentile': 0, 'percentile_value': None})
        
        metric_data.append({
            'metric_code': metric_code,
            'metric_name': metric_name,
            'unit_of_measurement': info['unit'],
            'is_percentile': info['is_percentile'],
            'percentile_value': info['percentile_value']
        })
    
    # Clear existing data first (if table exists)
    with engine.connect() as conn:
        try:
            conn.execute(text("DELETE FROM dim_metric"))
            conn.commit()
        except Exception:
            pass  # Table doesn't exist yet, that's okay
    
    metric_df = pd.DataFrame(metric_data)
    metric_df.to_sql('dim_metric', engine, if_exists='append', index=False)
    
    with engine.connect() as conn:
        metric_mapping = pd.read_sql("SELECT metric_id, metric_name FROM dim_metric", conn)
    logger.info(f"Created {len(metric_mapping)} metric records")
    
    return {
        'province_mapping': province_mapping,
        'procedure_mapping': procedure_mapping,
        'metric_mapping': metric_mapping
    }

def transform_for_fact_table(df, dimension_mappings):
    """Transform data for fact table"""
    logger.info("Transforming data for fact table...")
    
    # Merge with dimension mappings
    df_fact = df.copy()
    
    # Merge province
    df_fact = df_fact.merge(
        dimension_mappings['province_mapping'],
        left_on='Province',
        right_on='province_name',
        how='left'
    )
    
    # Merge procedure
    df_fact = df_fact.merge(
        dimension_mappings['procedure_mapping'],
        left_on='Indicator',
        right_on='procedure_name',
        how='left'
    )
    
    # Merge time (time_id is the year)
    df_fact['time_id'] = df_fact['Data_year'].astype(int)
    
    # Merge metric
    df_fact = df_fact.merge(
        dimension_mappings['metric_mapping'],
        left_on='Metric',
        right_on='metric_name',
        how='left'
    )
    
    # Select and rename columns for fact table
    fact_columns = {
        'province_id': 'province_id',
        'procedure_id': 'procedure_id',
        'time_id': 'time_id',
        'metric_id': 'metric_id',
        'Reporting_level': 'reporting_level',
        'Region': 'region',
        'Indicator_result': 'indicator_result',
        'is_outlier': 'is_outlier'
    }
    
    df_fact_clean = df_fact[[col for col in fact_columns.keys() if col in df_fact.columns]].copy()
    df_fact_clean = df_fact_clean.rename(columns=fact_columns)
    
    # Fill missing values appropriately
    df_fact_clean['region'] = df_fact_clean['region'].fillna('')
    df_fact_clean['is_outlier'] = df_fact_clean['is_outlier'].fillna(0).astype(int)
    
    # Remove rows with missing foreign keys
    initial_count = len(df_fact_clean)
    df_fact_clean = df_fact_clean.dropna(subset=['province_id', 'procedure_id', 'time_id', 'metric_id'])
    removed = initial_count - len(df_fact_clean)
    
    if removed > 0:
        logger.warning(f"Removed {removed} rows with missing foreign keys")
    
    logger.info(f"Fact table data transformed: {len(df_fact_clean)} rows")
    return df_fact_clean

def load_fact_table(engine, df_fact):
    """Load data into fact table"""
    logger.info("Loading fact table...")
    
    # Load in chunks to handle large datasets
    chunk_size = 10000
    total_rows = len(df_fact)
    chunks = [df_fact[i:i+chunk_size] for i in range(0, total_rows, chunk_size)]
    
    for i, chunk in enumerate(chunks):
        try:
            chunk.to_sql('fact_wait_times', engine, if_exists='append', index=False, method='multi')
            logger.info(f"Loaded chunk {i+1}/{len(chunks)}: {len(chunk)} rows")
        except Exception as e:
            logger.error(f"Error loading chunk {i+1}: {e}")
            # Try row by row for this chunk
            for idx, row in chunk.iterrows():
                try:
                    row_df = pd.DataFrame([row])
                    row_df.to_sql('fact_wait_times', engine, if_exists='append', index=False)
                except Exception as inner_e:
                    logger.warning(f"Skipping row {idx}: {inner_e}")
    
    # Verify load
    with engine.connect() as conn:
        count = pd.read_sql("SELECT COUNT(*) as count FROM fact_wait_times", conn)['count'].iloc[0]
    
    logger.info(f"Fact table loaded: {count} rows")

if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("Starting Transform and Load Process")
    logger.info("=" * 50)
    
    try:
        # Load cleaned data
        input_file = PROCESSED_DATA_DIR / "02_cleaned_data.csv"
        if not input_file.exists():
            logger.error(f"Input file not found: {input_file}")
            logger.info("Please run 02_data_cleaning.py first")
            sys.exit(1)
        
        df_clean = load_dataframe(input_file, file_format='csv')
        logger.info(f"Loaded {len(df_clean)} rows for transformation")
        
        # Create database engine
        engine = create_engine(DATABASE_URL, echo=False)
        logger.info(f"Connected to database: {DATABASE_URL}")
        
        # Load schema
        load_sql_schema(engine)
        
        # Create dimension tables
        dimension_mappings = create_dimension_tables(engine, df_clean)
        
        # Transform for fact table
        df_fact = transform_for_fact_table(df_clean, dimension_mappings)
        
        # Load fact table
        load_fact_table(engine, df_fact)
        
        logger.info("=" * 50)
        logger.info("Transform and Load Completed Successfully")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"Transform and load failed: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)

