"""
06_data_profiling.py
Automated data profiling reports
"""
import pandas as pd
import numpy as np
import sys
from pathlib import Path
from sqlalchemy import create_engine

sys.path.append(str(Path(__file__).parent.parent))
from utils.config import DATABASE_URL, REPORTS_DIR
from utils.helpers import setup_logging, save_dataframe

logger = setup_logging()

def profile_table(engine, table_name):
    """Generate profile for a table"""
    logger.info(f"Profiling table: {table_name}")
    
    with engine.connect() as conn:
        # Get row count
        count_query = f"SELECT COUNT(*) as row_count FROM {table_name}"
        row_count = pd.read_sql(count_query, conn)['row_count'].iloc[0]
        
        # Get column information
        columns_query = f"PRAGMA table_info({table_name})"
        columns_info = pd.read_sql(columns_query, conn)
        
        # Get sample data
        sample_query = f"SELECT * FROM {table_name} LIMIT 10"
        sample_data = pd.read_sql(sample_query, conn)
        
        # Get statistics for numeric columns
        numeric_cols = columns_info[columns_info['type'].str.contains('INT|REAL|NUMERIC', case=False, na=False)]['name'].tolist()
        stats = {}
        
        for col in numeric_cols:
            stats_query = f"""
                SELECT 
                    COUNT(*) as count,
                    COUNT(DISTINCT {col}) as distinct_count,
                    AVG({col}) as mean,
                    MIN({col}) as min_val,
                    MAX({col}) as max_val
                FROM {table_name}
                WHERE {col} IS NOT NULL
            """
            try:
                col_stats = pd.read_sql(stats_query, conn)
                stats[col] = col_stats.iloc[0].to_dict()
            except Exception as e:
                logger.warning(f"Could not get stats for {col}: {e}")
        
        profile = {
            'table_name': table_name,
            'row_count': row_count,
            'column_count': len(columns_info),
            'columns': columns_info.to_dict('records'),
            'numeric_column_stats': stats,
            'sample_data': sample_data
        }
        
        return profile

def generate_data_profiling_report(engine):
    """Generate comprehensive data profiling report"""
    logger.info("Generating data profiling report...")
    
    # Get all tables
    with engine.connect() as conn:
        tables_query = "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        tables = pd.read_sql(tables_query, conn)['name'].tolist()
    
    profiles = {}
    
    for table in tables:
        try:
            profile = profile_table(engine, table)
            profiles[table] = profile
            
            # Create detailed profile report for each table
            profile_report = {
                'Table_Name': [table],
                'Row_Count': [profile['row_count']],
                'Column_Count': [profile['column_count']]
            }
            
            profile_df = pd.DataFrame(profile_report)
            report_file = REPORTS_DIR / f"06_profiling_{table}.csv"
            save_dataframe(profile_df, report_file, file_format='csv')
            
            # Save column information
            if 'columns' in profile:
                columns_df = pd.DataFrame(profile['columns'])
                columns_file = REPORTS_DIR / f"06_profiling_{table}_columns.csv"
                save_dataframe(columns_df, columns_file, file_format='csv')
            
            # Save numeric statistics
            if profile['numeric_column_stats']:
                stats_list = []
                for col, stats in profile['numeric_column_stats'].items():
                    stats['column_name'] = col
                    stats_list.append(stats)
                
                stats_df = pd.DataFrame(stats_list)
                stats_file = REPORTS_DIR / f"06_profiling_{table}_statistics.csv"
                save_dataframe(stats_df, stats_file, file_format='csv')
            
            logger.info(f"Profile for {table} generated: {profile['row_count']} rows, {profile['column_count']} columns")
            
        except Exception as e:
            logger.error(f"Error profiling table {table}: {e}")
    
    # Generate summary report
    summary_data = []
    for table, profile in profiles.items():
        summary_data.append({
            'Table_Name': table,
            'Row_Count': profile['row_count'],
            'Column_Count': profile['column_count'],
            'Numeric_Columns': len(profile.get('numeric_column_stats', {}))
        })
    
    summary_df = pd.DataFrame(summary_data)
    summary_file = REPORTS_DIR / "06_profiling_summary.csv"
    save_dataframe(summary_df, summary_file, file_format='csv')
    
    logger.info(f"Data profiling report generated: {len(profiles)} tables profiled")
    
    return profiles

def analyze_data_quality(engine):
    """Analyze data quality metrics"""
    logger.info("Analyzing data quality...")
    
    quality_metrics = []
    
    # Analyze fact table
    with engine.connect() as conn:
        # Check for nulls in key columns
        null_check_query = """
            SELECT 
                COUNT(*) as total_rows,
                SUM(CASE WHEN province_id IS NULL THEN 1 ELSE 0 END) as null_province_id,
                SUM(CASE WHEN procedure_id IS NULL THEN 1 ELSE 0 END) as null_procedure_id,
                SUM(CASE WHEN time_id IS NULL THEN 1 ELSE 0 END) as null_time_id,
                SUM(CASE WHEN metric_id IS NULL THEN 1 ELSE 0 END) as null_metric_id,
                SUM(CASE WHEN indicator_result IS NULL THEN 1 ELSE 0 END) as null_indicator_result,
                SUM(CASE WHEN is_outlier = 1 THEN 1 ELSE 0 END) as outlier_count
            FROM fact_wait_times
        """
        quality_df = pd.read_sql(null_check_query, conn)
        
        quality_metrics.append({
            'Table': 'fact_wait_times',
            'Metric': 'Total_Rows',
            'Value': quality_df['total_rows'].iloc[0]
        })
        
        for col in ['null_province_id', 'null_procedure_id', 'null_time_id', 'null_metric_id', 'null_indicator_result']:
            quality_metrics.append({
                'Table': 'fact_wait_times',
                'Metric': col.replace('null_', 'Null_'),
                'Value': quality_df[col].iloc[0],
                'Percentage': (quality_df[col].iloc[0] / quality_df['total_rows'].iloc[0] * 100) if quality_df['total_rows'].iloc[0] > 0 else 0
            })
        
        quality_metrics.append({
            'Table': 'fact_wait_times',
            'Metric': 'Outlier_Count',
            'Value': quality_df['outlier_count'].iloc[0],
            'Percentage': (quality_df['outlier_count'].iloc[0] / quality_df['total_rows'].iloc[0] * 100) if quality_df['total_rows'].iloc[0] > 0 else 0
        })
    
    quality_report_df = pd.DataFrame(quality_metrics)
    quality_file = REPORTS_DIR / "06_data_quality_metrics.csv"
    save_dataframe(quality_report_df, quality_file, file_format='csv')
    
    logger.info("Data quality analysis completed")
    return quality_report_df

if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("Starting Data Profiling Process")
    logger.info("=" * 50)
    
    try:
        # Connect to database
        engine = create_engine(DATABASE_URL, echo=False)
        logger.info(f"Connected to database: {DATABASE_URL}")
        
        # Generate profiling reports
        profiles = generate_data_profiling_report(engine)
        
        # Analyze data quality
        quality_report = analyze_data_quality(engine)
        
        logger.info("=" * 50)
        logger.info("Data Profiling Completed Successfully")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"Data profiling failed: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)

