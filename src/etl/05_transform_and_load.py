"""
05_transform_and_load.py - FIXED VERSION
Transform data for star schema and load into SQL database
"""
import pandas as pd
import numpy as np
import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from datetime import datetime
import sqlite3

sys.path.append(str(Path(__file__).parent.parent))
from utils.config import DATABASE_URL, PROCESSED_DATA_DIR
from utils.helpers import setup_logging, load_dataframe

logger = setup_logging()

def load_sql_schema(engine):
    """Load SQL schema from file - FIXED"""
    logger.info("Loading database schema...")
    
    schema_file = Path(__file__).parent.parent.parent / "src" / "sql" / "schema" / "01_create_tables.sql"
    
    if not schema_file.exists():
        logger.error(f"Schema file not found: {schema_file}")
        raise FileNotFoundError(f"Schema file not found: {schema_file}")
    
    with open(schema_file, 'r') as f:
        content = f.read()
    
    # Split statements properly (handle multi-line)
    statements = []
    current = ""
    for line in content.split('\n'):
        stripped = line.strip()
        if stripped.startswith('--'):
            continue
        current += line + '\n'
        if ';' in line:
            stmt = current.strip()
            if stmt:
                statements.append(stmt)
            current = ""
    
    # Execute schema creation
    with engine.begin() as conn:
        for stmt in statements:
            if stmt.strip():
                try:
                    conn.execute(text(stmt))
                except Exception as e:
                    err = str(e).lower()
                    if 'already exists' not in err and ('no such table' not in err or 'drop' not in stmt.lower()):
                        logger.warning(f"Schema warning: {e}")
    
    logger.info("Database schema loaded")

def create_dimension_tables(engine, df):
    """Create and populate dimension tables using raw SQL"""
    logger.info("Creating dimension tables...")
    
    # Use raw SQLite connection for better control
    db_path = str(Path(__file__).parent.parent.parent / "database" / "surgery_wait_times.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Dimension: Province
        logger.info("Creating dim_province...")
        provinces = df['Province'].dropna().unique()
        for province in provinces:
            province_code = province.upper().replace(' ', '_')[:10]
            is_canada = 1 if province == 'Canada' else 0
            cursor.execute("""
                INSERT INTO dim_province (province_code, province_name, region, is_canada_total)
                VALUES (?, ?, ?, ?)
            """, (province_code, province, None, is_canada))
        
        conn.commit()
        
        # Get province mapping
        cursor.execute("SELECT province_id, province_name FROM dim_province")
        province_mapping = pd.DataFrame(cursor.fetchall(), columns=['province_id', 'province_name'])
        logger.info(f"Created {len(province_mapping)} province records")
        
        # Dimension: Procedure
        logger.info("Creating dim_procedure...")
        procedures = df['Indicator'].dropna().unique()
        for procedure in procedures:
            procedure_code = procedure.upper().replace(' ', '_').replace(',', '')[:20]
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
            
            cursor.execute("""
                INSERT INTO dim_procedure (procedure_code, procedure_name, procedure_category, priority_level)
                VALUES (?, ?, ?, ?)
            """, (procedure_code, procedure, category, None))
        
        conn.commit()
        
        cursor.execute("SELECT procedure_id, procedure_name FROM dim_procedure")
        procedure_mapping = pd.DataFrame(cursor.fetchall(), columns=['procedure_id', 'procedure_name'])
        logger.info(f"Created {len(procedure_mapping)} procedure records")
        
        # Dimension: Time
        logger.info("Creating dim_time...")
        years = sorted([int(y) for y in df['Data_year'].dropna().unique() if pd.notna(y)])
        for year in years:
            fiscal_year = f"FY{year}"
            quarter = ((year - 2008) % 4) + 1
            quarter_name = f"Q{quarter}"
            is_leap = 1 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 0
            
            cursor.execute("""
                INSERT OR IGNORE INTO dim_time (time_id, data_year, fiscal_year, quarter, quarter_name, is_leap_year)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (year, year, fiscal_year, quarter, quarter_name, is_leap))
        
        conn.commit()
        logger.info(f"Created {len(years)} time records")
        
        # Dimension: Metric
        logger.info("Creating dim_metric...")
        metrics_info = {
            '50th_Percentile': {'unit': 'Days', 'is_percentile': 1, 'percentile_value': 50},
            '90th_Percentile': {'unit': 'Days', 'is_percentile': 1, 'percentile_value': 90},
            'Percent_Meeting_Benchmark': {'unit': 'Proportion', 'is_percentile': 0, 'percentile_value': None},
            'Volume': {'unit': 'Number of cases', 'is_percentile': 0, 'percentile_value': None}
        }
        
        for metric_name in df['Metric'].dropna().unique():
            if pd.isna(metric_name):
                continue
            metric_code = metric_name.upper().replace(' ', '_').replace('%', 'PCT')
            info = metrics_info.get(metric_name, {'unit': 'Unknown', 'is_percentile': 0, 'percentile_value': None})
            
            cursor.execute("""
                INSERT INTO dim_metric (metric_code, metric_name, unit_of_measurement, is_percentile, percentile_value)
                VALUES (?, ?, ?, ?, ?)
            """, (metric_code, metric_name, info['unit'], info['is_percentile'], info['percentile_value']))
        
        conn.commit()
        
        cursor.execute("SELECT metric_id, metric_name FROM dim_metric")
        metric_mapping = pd.DataFrame(cursor.fetchall(), columns=['metric_id', 'metric_name'])
        logger.info(f"Created {len(metric_mapping)} metric records")
        
    finally:
        conn.close()
    
    return {
        'province_mapping': province_mapping,
        'procedure_mapping': procedure_mapping,
        'metric_mapping': metric_mapping
    }

def transform_for_fact_table(df, dimension_mappings):
    """Transform data for fact table"""
    logger.info("Transforming data for fact table...")
    
    df_fact = df.copy()
    
    # Merge with dimension mappings
    df_fact = df_fact.merge(
        dimension_mappings['province_mapping'],
        left_on='Province',
        right_on='province_name',
        how='left'
    )
    
    df_fact = df_fact.merge(
        dimension_mappings['procedure_mapping'],
        left_on='Indicator',
        right_on='procedure_name',
        how='left'
    )
    
    df_fact['time_id'] = df_fact['Data_year'].astype(int)
    
    df_fact = df_fact.merge(
        dimension_mappings['metric_mapping'],
        left_on='Metric',
        right_on='metric_name',
        how='left'
    )
    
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
    
    df_fact_clean['region'] = df_fact_clean['region'].fillna('')
    df_fact_clean['is_outlier'] = df_fact_clean['is_outlier'].fillna(0).astype(int)
    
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
    
    # Use smaller chunks - SQLite has limit on SQL variables
    chunk_size = 500  # Smaller chunks to avoid SQLite variable limit
    total_rows = len(df_fact)
    chunks = [df_fact[i:i+chunk_size] for i in range(0, total_rows, chunk_size)]
    
    for i, chunk in enumerate(chunks):
        try:
            # Use default method (None) - more reliable with SQLite
            chunk.to_sql('fact_wait_times', engine, if_exists='append', index=False)
            if (i+1) % 10 == 0 or i == len(chunks)-1:
                logger.info(f"Loaded chunk {i+1}/{len(chunks)}: {len(chunk)} rows")
        except Exception as e:
            logger.error(f"Error loading chunk {i+1}: {e}")
            # Try even smaller sub-chunks
            sub_chunks = [chunk[j:j+50] for j in range(0, len(chunk), 50)]
            for j, sub_chunk in enumerate(sub_chunks):
                try:
                    sub_chunk.to_sql('fact_wait_times', engine, if_exists='append', index=False)
                except Exception as sub_e:
                    logger.warning(f"  Skipping sub-chunk {j+1}: {sub_e}")
    
    with engine.connect() as conn:
        count = pd.read_sql("SELECT COUNT(*) as count FROM fact_wait_times", conn)['count'].iloc[0]
    
    logger.info(f"Fact table loaded: {count} rows")

if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("Starting Transform and Load Process")
    logger.info("=" * 50)
    
    try:
        input_file = PROCESSED_DATA_DIR / "02_cleaned_data.csv"
        if not input_file.exists():
            logger.error(f"Input file not found: {input_file}")
            sys.exit(1)
        
        df_clean = load_dataframe(input_file, file_format='csv')
        logger.info(f"Loaded {len(df_clean)} rows for transformation")
        
        engine = create_engine(DATABASE_URL, echo=False)
        logger.info(f"Connected to database: {DATABASE_URL}")
        
        load_sql_schema(engine)
        dimension_mappings = create_dimension_tables(engine, df_clean)
        df_fact = transform_for_fact_table(df_clean, dimension_mappings)
        load_fact_table(engine, df_fact)
        
        logger.info("=" * 50)
        logger.info("Transform and Load Completed Successfully")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"Transform and load failed: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)

