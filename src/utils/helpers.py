"""
Helper functions for the Surgery Wait Time Analytics project
"""
import logging
from pathlib import Path
from datetime import datetime
import pandas as pd

def setup_logging(log_file=None):
    """Set up logging configuration"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    handlers = [logging.StreamHandler()]
    
    if log_file:
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=handlers
    )
    return logging.getLogger(__name__)

def save_dataframe(df, filepath, file_format='csv', **kwargs):
    """Save DataFrame to file"""
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    if file_format == 'csv':
        df.to_csv(filepath, index=False, **kwargs)
    elif file_format == 'excel':
        df.to_excel(filepath, index=False, **kwargs)
    elif file_format == 'parquet':
        df.to_parquet(filepath, index=False, **kwargs)
    else:
        raise ValueError(f"Unsupported file format: {file_format}")

def load_dataframe(filepath, file_format='csv', **kwargs):
    """Load DataFrame from file"""
    filepath = Path(filepath)
    
    if file_format == 'csv':
        return pd.read_csv(filepath, **kwargs)
    elif file_format == 'excel':
        return pd.read_excel(filepath, **kwargs)
    elif file_format == 'parquet':
        return pd.read_parquet(filepath, **kwargs)
    else:
        raise ValueError(f"Unsupported file format: {file_format}")

def get_timestamp():
    """Get current timestamp as string"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

