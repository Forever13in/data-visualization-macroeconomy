"""Data loading and validation module."""
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import pandas as pd
import streamlit as st


DATA_DIR = Path(__file__).parent.parent / "data"


@st.cache_data
def load_csv(file_path: str) -> pd.DataFrame:
    """
    Load a CSV file into a pandas DataFrame.
    
    Args:
        file_path: Path to the CSV file
        
    Returns:
        DataFrame containing the CSV data
        
    Raises:
        FileNotFoundError: If the file doesn't exist
        pd.errors.EmptyDataError: If the file is empty
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    df = pd.read_csv(file_path)
    
    # Convert date columns automatically
    for col in df.columns:
        if 'date' in col.lower() or 'time' in col.lower():
            try:
                df[col] = pd.to_datetime(df[col])
            except (ValueError, TypeError):
                pass
    
    return df


def validate_file(file_path: str) -> Tuple[bool, str]:
    """
    Validate if a file is a valid CSV.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Tuple of (is_valid, message)
    """
    path = Path(file_path)
    
    if not path.exists():
        return False, f"File not found: {file_path}"
    
    if path.suffix.lower() != '.csv':
        return False, "File must be a CSV file"
    
    if path.stat().st_size == 0:
        return False, "File is empty"
    
    try:
        pd.read_csv(file_path, nrows=1)
        return True, "Valid CSV file"
    except Exception as e:
        return False, f"Invalid CSV format: {str(e)}"


def get_available_datasets() -> List[str]:
    """
    Get list of available CSV datasets in the data directory.
    
    Returns:
        List of dataset filenames
    """
    if not DATA_DIR.exists():
        return []
    
    return sorted([f.name for f in DATA_DIR.glob("*.csv")])


def get_dataset_info(df: pd.DataFrame) -> Dict:
    """
    Get basic metadata about a dataset.
    
    Args:
        df: pandas DataFrame
        
    Returns:
        Dictionary containing dataset information
    """
    info = {
        'rows': len(df),
        'columns': len(df.columns),
        'column_names': list(df.columns),
        'column_types': df.dtypes.astype(str).to_dict(),
        'memory_usage_mb': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2),
        'numeric_columns': list(df.select_dtypes(include=['int64', 'float64']).columns),
        'categorical_columns': list(df.select_dtypes(include=['object', 'category']).columns),
        'datetime_columns': list(df.select_dtypes(include=['datetime64']).columns),
    }
    
    return info


def load_dataset_by_name(dataset_name: str) -> pd.DataFrame:
    """
    Load a dataset by its filename from the data directory.
    
    Args:
        dataset_name: Name of the dataset file
        
    Returns:
        DataFrame containing the dataset
    """
    file_path = DATA_DIR / dataset_name
    return load_csv(str(file_path))
