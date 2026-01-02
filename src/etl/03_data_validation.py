"""
03_data_validation.py
Data quality framework with automated checks and validation rules
"""
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))
from utils.config import MIN_YEAR, MAX_YEAR, MIN_WAIT_TIME_DAYS, MAX_WAIT_TIME_DAYS, PROCESSED_DATA_DIR
from utils.helpers import setup_logging, save_dataframe, load_dataframe, get_timestamp

logger = setup_logging()

class DataValidator:
    """Data validation class with various validation rules"""
    
    def __init__(self):
        self.validation_results = []
        self.validation_errors = []
        
    def validate_year_range(self, df):
        """Validate data year is within expected range"""
        logger.info("Validating year range...")
        
        if 'Data_year' not in df.columns:
            self.validation_errors.append("Data_year column not found")
            return
        
        invalid_years = df[(df['Data_year'] < MIN_YEAR) | (df['Data_year'] > MAX_YEAR)]['Data_year']
        if len(invalid_years) > 0:
            error_msg = f"Found {len(invalid_years)} rows with years outside range [{MIN_YEAR}, {MAX_YEAR}]"
            logger.warning(error_msg)
            self.validation_errors.append(error_msg)
        else:
            logger.info(f"Year range validation passed: all years between {MIN_YEAR} and {MAX_YEAR}")
            self.validation_results.append("Year range validation: PASSED")
    
    def validate_wait_times(self, df):
        """Validate wait time values are within reasonable bounds"""
        logger.info("Validating wait time values...")
        
        if 'Indicator_result' not in df.columns or 'Unit_of_measurement' not in df.columns:
            return
        
        # Filter to wait time metrics (Days unit)
        wait_time_data = df[df['Unit_of_measurement'] == 'Days'].copy()
        
        if len(wait_time_data) == 0:
            logger.info("No wait time data found for validation")
            return
        
        invalid_wait_times = wait_time_data[
            (wait_time_data['Indicator_result'] < MIN_WAIT_TIME_DAYS) |
            (wait_time_data['Indicator_result'] > MAX_WAIT_TIME_DAYS)
        ]
        
        if len(invalid_wait_times) > 0:
            error_msg = f"Found {len(invalid_wait_times)} rows with wait times outside range [{MIN_WAIT_TIME_DAYS}, {MAX_WAIT_TIME_DAYS}] days"
            logger.warning(error_msg)
            self.validation_errors.append(error_msg)
        else:
            logger.info(f"Wait time validation passed: all values between {MIN_WAIT_TIME_DAYS} and {MAX_WAIT_TIME_DAYS} days")
            self.validation_results.append("Wait time validation: PASSED")
    
    def validate_required_fields(self, df):
        """Validate required fields are not null"""
        logger.info("Validating required fields...")
        
        required_fields = ['Province', 'Indicator', 'Metric', 'Data_year']
        missing_fields = [field for field in required_fields if field not in df.columns]
        
        if missing_fields:
            error_msg = f"Required fields missing: {missing_fields}"
            logger.error(error_msg)
            self.validation_errors.append(error_msg)
            return
        
        for field in required_fields:
            null_count = df[field].isnull().sum()
            if null_count > 0:
                error_msg = f"Field '{field}' has {null_count} null values"
                logger.warning(error_msg)
                self.validation_errors.append(error_msg)
            else:
                logger.info(f"Field '{field}': all values present")
                self.validation_results.append(f"Required field '{field}': PASSED")
    
    def validate_data_consistency(self, df):
        """Validate data consistency rules"""
        logger.info("Validating data consistency...")
        
        # Check that metric and unit_of_measurement combinations are valid
        valid_combinations = {
            '50th_Percentile': 'Days',
            '90th_Percentile': 'Days',
            'Percent_Meeting_Benchmark': 'Proportion',
            'Volume': 'Number of cases'
        }
        
        invalid_combinations = []
        for _, row in df.iterrows():
            metric = row.get('Metric')
            unit = row.get('Unit_of_measurement')
            
            if pd.notna(metric) and pd.notna(unit):
                expected_unit = valid_combinations.get(metric)
                if expected_unit and unit != expected_unit:
                    invalid_combinations.append({
                        'Metric': metric,
                        'Unit': unit,
                        'Expected_Unit': expected_unit
                    })
        
        if invalid_combinations:
            error_msg = f"Found {len(invalid_combinations)} invalid metric-unit combinations"
            logger.warning(error_msg)
            self.validation_errors.append(error_msg)
        else:
            logger.info("Data consistency validation passed")
            self.validation_results.append("Data consistency validation: PASSED")
    
    def validate_referential_integrity(self, df):
        """Validate referential integrity (future: check against dimension tables)"""
        logger.info("Validating referential integrity...")
        
        # Check for unexpected province values
        expected_provinces = [
            'Alberta', 'British Columbia', 'Manitoba', 'New Brunswick',
            'Newfoundland and Labrador', 'Nova Scotia', 'Ontario',
            'Prince Edward Island', 'Quebec', 'Saskatchewan',
            'Yukon', 'Northwest Territories', 'Nunavut', 'Canada'
        ]
        
        if 'Province' in df.columns:
            unexpected_provinces = df[~df['Province'].isin(expected_provinces)]['Province'].unique()
            if len(unexpected_provinces) > 0:
                error_msg = f"Unexpected province values: {unexpected_provinces}"
                logger.warning(error_msg)
                self.validation_errors.append(error_msg)
            else:
                logger.info("Province referential integrity: PASSED")
                self.validation_results.append("Province referential integrity: PASSED")
    
    def validate_completeness(self, df):
        """Validate data completeness"""
        logger.info("Validating data completeness...")
        
        total_rows = len(df)
        logger.info(f"Total rows: {total_rows}")
        
        # Check completeness by key dimensions
        completeness_checks = {}
        
        if 'Province' in df.columns:
            completeness_checks['Province'] = df['Province'].notna().sum() / total_rows * 100
        
        if 'Indicator' in df.columns:
            completeness_checks['Indicator'] = df['Indicator'].notna().sum() / total_rows * 100
        
        if 'Data_year' in df.columns:
            completeness_checks['Data_year'] = df['Data_year'].notna().sum() / total_rows * 100
        
        if 'Indicator_result' in df.columns:
            completeness_checks['Indicator_result'] = df['Indicator_result'].notna().sum() / total_rows * 100
        
        for field, completeness in completeness_checks.items():
            logger.info(f"{field} completeness: {completeness:.2f}%")
            if completeness < 50:  # Alert if less than 50% complete
                error_msg = f"{field} completeness is low: {completeness:.2f}%"
                logger.warning(error_msg)
                self.validation_errors.append(error_msg)
            else:
                self.validation_results.append(f"{field} completeness: {completeness:.2f}%")
    
    def run_all_validations(self, df):
        """Run all validation checks"""
        logger.info("=" * 50)
        logger.info("Running Data Validation Checks")
        logger.info("=" * 50)
        
        self.validate_required_fields(df)
        self.validate_year_range(df)
        self.validate_wait_times(df)
        self.validate_data_consistency(df)
        self.validate_referential_integrity(df)
        self.validate_completeness(df)
        
        # Summary
        logger.info("=" * 50)
        logger.info("Validation Summary")
        logger.info("=" * 50)
        logger.info(f"Passed validations: {len(self.validation_results)}")
        logger.info(f"Failed validations: {len(self.validation_errors)}")
        
        if self.validation_errors:
            logger.warning("Validation Errors:")
            for error in self.validation_errors:
                logger.warning(f"  - {error}")
        else:
            logger.info("All validations passed!")
        
        return len(self.validation_errors) == 0
    
    def get_validation_report(self):
        """Get validation report as DataFrame"""
        report_data = {
            'Validation_Type': [],
            'Status': [],
            'Details': []
        }
        
        for result in self.validation_results:
            report_data['Validation_Type'].append(result.split(':')[0])
            report_data['Status'].append('PASSED')
            report_data['Details'].append(result.split(':')[1].strip() if ':' in result else result)
        
        for error in self.validation_errors:
            report_data['Validation_Type'].append(error.split(':')[0] if ':' in error else 'Error')
            report_data['Status'].append('FAILED')
            report_data['Details'].append(error)
        
        return pd.DataFrame(report_data)

def validate_data(df):
    """Main validation function"""
    validator = DataValidator()
    is_valid = validator.run_all_validations(df)
    report = validator.get_validation_report()
    
    return is_valid, report

if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("Starting Data Validation Process")
    logger.info("=" * 50)
    
    try:
        # Load cleaned data
        input_file = PROCESSED_DATA_DIR / "02_cleaned_data.csv"
        if not input_file.exists():
            logger.error(f"Input file not found: {input_file}")
            logger.info("Please run 02_data_cleaning.py first")
            sys.exit(1)
        
        df_clean = load_dataframe(input_file, file_format='csv')
        logger.info(f"Loaded {len(df_clean)} rows for validation")
        
        # Validate data
        is_valid, validation_report = validate_data(df_clean)
        
        # Save validation report
        report_file = PROCESSED_DATA_DIR / "03_validation_report.csv"
        save_dataframe(validation_report, report_file, file_format='csv')
        logger.info(f"Saved validation report to {report_file}")
        
        if is_valid:
            logger.info("=" * 50)
            logger.info("Data Validation Completed Successfully")
            logger.info("=" * 50)
        else:
            logger.warning("Data Validation Completed with Warnings")
            logger.warning("Please review validation report before proceeding")
        
    except Exception as e:
        logger.error(f"Data validation failed: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)

