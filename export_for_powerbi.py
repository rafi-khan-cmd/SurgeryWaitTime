"""
Export data from SQLite database to CSV for Power BI import
- Removes Canada aggregate rows
- Pivots metrics into separate columns (50th and 90th percentile)
- Adds useful analysis columns
"""
import pandas as pd
import sys
from pathlib import Path
from sqlalchemy import create_engine
import numpy as np

sys.path.append(str(Path(__file__).parent / "src"))
from utils.config import DATABASE_URL, PROCESSED_DATA_DIR

def export_for_powerbi():
    """Export and transform data for Power BI with enhanced columns"""
    print("Exporting data for Power BI...")
    
    try:
        # Connect to database
        engine = create_engine(DATABASE_URL)
        
        # Query the view - exclude Canada and null results
        query = """
        SELECT * FROM v_wait_times_powerbi 
        WHERE indicator_result IS NOT NULL 
        AND province_name != 'Canada'
        AND UPPER(province_name) != 'CANADA'
        """
        df = pd.read_sql(query, engine)
        
        if df.empty:
            print("⚠️  No data found. Please run the ETL pipeline first:")
            print("   python run_etl_pipeline.py")
            return
        
        print(f"   Loaded {len(df):,} records")
        print(f"   Filtering out Canada rows...")
        
        # Additional filter to be safe
        df = df[~df['province_name'].str.upper().isin(['CANADA', 'CAN'])]
        
        print(f"   After filtering: {len(df):,} records")
        print(f"   Pivoting metrics into columns...")
        
        # Pivot metrics into separate columns
        # Group by key dimensions and pivot metric_name
        pivot_cols = ['province_name', 'province_code', 'procedure_name', 'procedure_category', 
                     'data_year', 'fiscal_year', 'quarter', 'reporting_level', 'region', 'is_outlier']
        
        # Create pivot table
        df_pivot = df.pivot_table(
            index=pivot_cols,
            columns='metric_name',
            values='indicator_result',
            aggfunc='first'  # Should be unique per combination
        ).reset_index()
        
        # Flatten column names
        df_pivot.columns.name = None
        
        # Rename metric columns to be more readable
        metric_rename = {
            '50th_Percentile': 'wait_time_50th_percentile',
            '90th_Percentile': 'wait_time_90th_percentile',
            'Percent_Meeting_Benchmark': 'percent_meeting_benchmark',
            'Volume': 'volume_cases'
        }
        
        for old_name, new_name in metric_rename.items():
            if old_name in df_pivot.columns:
                df_pivot = df_pivot.rename(columns={old_name: new_name})
        
        print(f"   Adding analysis columns...")
        
        # Add useful analysis columns
        df_final = df_pivot.copy()
        
        # 1. Wait Time Category (for 50th percentile)
        if 'wait_time_50th_percentile' in df_final.columns:
            df_final['wait_time_category'] = pd.cut(
                df_final['wait_time_50th_percentile'],
                bins=[0, 30, 60, 90, 180, float('inf')],
                labels=['0-29 days', '30-59 days', '60-89 days', '90-179 days', '180+ days'],
                include_lowest=True
            )
        
        # 2. Target Compliance Indicator (50th percentile < 30 days)
        if 'wait_time_50th_percentile' in df_final.columns:
            df_final['meets_50th_target'] = (df_final['wait_time_50th_percentile'] <= 30).astype(int)
            df_final['meets_50th_target'] = df_final['meets_50th_target'].fillna(0)
        
        # 3. Target Compliance Indicator (90th percentile < 90 days)
        if 'wait_time_90th_percentile' in df_final.columns:
            df_final['meets_90th_target'] = (df_final['wait_time_90th_percentile'] <= 90).astype(int)
            df_final['meets_90th_target'] = df_final['meets_90th_target'].fillna(0)
        
        # 4. Gap from 50th Target (days)
        if 'wait_time_50th_percentile' in df_final.columns:
            df_final['gap_from_50th_target'] = df_final['wait_time_50th_percentile'] - 30
            df_final['gap_from_50th_target'] = df_final['gap_from_50th_target'].clip(lower=0)
        
        # 5. Gap from 90th Target (days)
        if 'wait_time_90th_percentile' in df_final.columns:
            df_final['gap_from_90th_target'] = df_final['wait_time_90th_percentile'] - 90
            df_final['gap_from_90th_target'] = df_final['gap_from_90th_target'].clip(lower=0)
        
        # 6. Percentile Spread (90th - 50th)
        if 'wait_time_50th_percentile' in df_final.columns and 'wait_time_90th_percentile' in df_final.columns:
            df_final['percentile_spread'] = df_final['wait_time_90th_percentile'] - df_final['wait_time_50th_percentile']
        
        # 7. Year-over-Year calculations (grouped by province and procedure)
        df_final = df_final.sort_values(['province_name', 'procedure_name', 'data_year'])
        
        if 'wait_time_50th_percentile' in df_final.columns:
            df_final['prev_year_50th'] = df_final.groupby(['province_name', 'procedure_name'])['wait_time_50th_percentile'].shift(1)
            df_final['yoy_change_50th'] = df_final['wait_time_50th_percentile'] - df_final['prev_year_50th']
            df_final['yoy_pct_change_50th'] = (df_final['yoy_change_50th'] / df_final['prev_year_50th'] * 100).round(2)
        
        if 'wait_time_90th_percentile' in df_final.columns:
            df_final['prev_year_90th'] = df_final.groupby(['province_name', 'procedure_name'])['wait_time_90th_percentile'].shift(1)
            df_final['yoy_change_90th'] = df_final['wait_time_90th_percentile'] - df_final['prev_year_90th']
            df_final['yoy_pct_change_90th'] = (df_final['yoy_change_90th'] / df_final['prev_year_90th'] * 100).round(2)
        
        # 8. Provincial Rankings (by 50th percentile, within year and procedure)
        if 'wait_time_50th_percentile' in df_final.columns:
            df_final['provincial_rank_50th'] = df_final.groupby(['procedure_name', 'data_year'])['wait_time_50th_percentile'].rank(method='min', ascending=True)
            # Convert to int where not NaN, keep NaN as NaN
            df_final['provincial_rank_50th'] = df_final['provincial_rank_50th'].where(
                df_final['provincial_rank_50th'].notna(),
                np.nan
            )
            # Round to int for display, but keep as float to preserve NaN
            df_final['provincial_rank_50th'] = df_final['provincial_rank_50th'].round(0)
        
        if 'wait_time_90th_percentile' in df_final.columns:
            df_final['provincial_rank_90th'] = df_final.groupby(['procedure_name', 'data_year'])['wait_time_90th_percentile'].rank(method='min', ascending=True)
            df_final['provincial_rank_90th'] = df_final['provincial_rank_90th'].where(
                df_final['provincial_rank_90th'].notna(),
                np.nan
            )
            df_final['provincial_rank_90th'] = df_final['provincial_rank_90th'].round(0)
        
        # 9. Moving Average (3-year) for 50th percentile
        if 'wait_time_50th_percentile' in df_final.columns:
            df_final['moving_avg_3yr_50th'] = df_final.groupby(['province_name', 'procedure_name'])['wait_time_50th_percentile'].transform(
                lambda x: x.rolling(window=3, min_periods=1).mean()
            )
        
        # 10. Trend Indicator (improving, worsening, stable)
        if 'yoy_change_50th' in df_final.columns:
            df_final['trend_50th'] = df_final['yoy_change_50th'].apply(
                lambda x: 'Improving' if x < -1 else ('Worsening' if x > 1 else 'Stable')
            )
        
        # 11. Performance Score (0-100, lower wait time = higher score)
        if 'wait_time_50th_percentile' in df_final.columns:
            max_wait = df_final['wait_time_50th_percentile'].max()
            df_final['performance_score_50th'] = ((max_wait - df_final['wait_time_50th_percentile']) / max_wait * 100).round(2)
            df_final['performance_score_50th'] = df_final['performance_score_50th'].clip(0, 100)
        
        # 12. Is Latest Year flag
        latest_year = df_final['data_year'].max()
        df_final['is_latest_year'] = (df_final['data_year'] == latest_year).astype(int)
        
        # 13. Years Since 2008
        df_final['years_since_2008'] = df_final['data_year'] - 2008
        
        # Fill NaN values in numeric columns with 0 or appropriate defaults (except ranks)
        numeric_cols = df_final.select_dtypes(include=[np.number]).columns
        exclude_from_fillna = ['data_year', 'quarter', 'is_outlier', 'is_latest_year', 'years_since_2008', 
                              'provincial_rank_50th', 'provincial_rank_90th']
        for col in numeric_cols:
            if col not in exclude_from_fillna:
                df_final[col] = df_final[col].fillna(0)
        
        # Reorder columns for better readability
        priority_cols = [
            'province_name', 'province_code', 'procedure_name', 'procedure_category',
            'data_year', 'fiscal_year', 'quarter',
            'wait_time_50th_percentile', 'wait_time_90th_percentile',
            'percent_meeting_benchmark', 'volume_cases',
            'wait_time_category', 'meets_50th_target', 'meets_90th_target',
            'gap_from_50th_target', 'gap_from_90th_target', 'percentile_spread',
            'prev_year_50th', 'yoy_change_50th', 'yoy_pct_change_50th',
            'prev_year_90th', 'yoy_change_90th', 'yoy_pct_change_90th',
            'provincial_rank_50th', 'provincial_rank_90th',
            'moving_avg_3yr_50th', 'trend_50th', 'performance_score_50th',
            'is_latest_year', 'years_since_2008',
            'reporting_level', 'region', 'is_outlier'
        ]
        
        # Keep only columns that exist
        final_cols = [col for col in priority_cols if col in df_final.columns]
        # Add any remaining columns
        remaining_cols = [col for col in df_final.columns if col not in final_cols]
        df_final = df_final[final_cols + remaining_cols]
        
        # Export to CSV
        output_file = PROCESSED_DATA_DIR / "powerbi_export.csv"
        df_final.to_csv(output_file, index=False)
        
        print(f"✅ Data exported successfully!")
        print(f"   File: {output_file}")
        print(f"   Records: {len(df_final):,}")
        print(f"   Columns: {len(df_final.columns)}")
        print(f"   Provinces: {df_final['province_name'].nunique()}")
        print(f"   Procedures: {df_final['procedure_name'].nunique()}")
        print(f"   Years: {df_final['data_year'].min():.0f} - {df_final['data_year'].max():.0f}")
        
        print(f"\n📊 Key Columns Added:")
        print(f"   - wait_time_50th_percentile (median wait time)")
        print(f"   - wait_time_90th_percentile (90th percentile wait time)")
        print(f"   - wait_time_category (binned categories)")
        print(f"   - yoy_change_50th, yoy_pct_change_50th (year-over-year changes)")
        print(f"   - provincial_rank_50th, provincial_rank_90th (rankings)")
        print(f"   - gap_from_50th_target, gap_from_90th_target (target gaps)")
        print(f"   - trend_50th (improving/worsening/stable)")
        print(f"   - performance_score_50th (0-100 score)")
        print(f"   - moving_avg_3yr_50th (3-year moving average)")
        
        print(f"\n📊 Next steps:")
        print(f"   1. Open Power BI Desktop")
        print(f"   2. Get Data → Text/CSV")
        print(f"   3. Select: {output_file}")
        print(f"   4. Click Load")
        
        # Export summary stats
        summary_file = PROCESSED_DATA_DIR / "powerbi_summary.txt"
        with open(summary_file, 'w') as f:
            f.write("Power BI Export Summary\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Total Records: {len(df_final):,}\n")
            f.write(f"Provinces: {df_final['province_name'].nunique()}\n")
            f.write(f"Procedures: {df_final['procedure_name'].nunique()}\n")
            f.write(f"Years: {df_final['data_year'].min():.0f} - {df_final['data_year'].max():.0f}\n")
            f.write(f"\nColumns ({len(df_final.columns)}):\n")
            for col in df_final.columns:
                f.write(f"  - {col}\n")
        
        print(f"   Summary saved to: {summary_file}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("\nTroubleshooting:")
        print("  1. Make sure database exists: database/surgery_wait_times.db")
        print("  2. Run ETL pipeline first: python run_etl_pipeline.py")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    export_for_powerbi()

