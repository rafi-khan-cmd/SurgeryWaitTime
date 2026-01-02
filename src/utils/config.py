"""
Configuration file for the Surgery Wait Time Analytics project
"""
import os
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Data paths
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Database paths
DATABASE_DIR = PROJECT_ROOT / "database"
DATABASE_PATH = DATABASE_DIR / "surgery_wait_times.db"

# Output paths
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
REPORTS_DIR = OUTPUTS_DIR / "reports"
VISUALIZATIONS_DIR = OUTPUTS_DIR / "visualizations"
PRESENTATIONS_DIR = OUTPUTS_DIR / "presentations"

# Source data file
SOURCE_EXCEL_FILE = PROJECT_ROOT / "wait-times-priority-procedures-in-canada-2025-data-tables-en.xlsx"
SOURCE_SHEET_NAME = "Table 1"

# Create directories if they don't exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, DATABASE_DIR, 
                  OUTPUTS_DIR, REPORTS_DIR, VISUALIZATIONS_DIR, PRESENTATIONS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Database connection string
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# Data quality thresholds
MIN_YEAR = 2008
MAX_YEAR = 2024
MIN_WAIT_TIME_DAYS = 0
MAX_WAIT_TIME_DAYS = 1000  # Reasonable upper bound

