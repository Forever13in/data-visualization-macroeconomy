"""
Data processing module for cleaning and transforming Chinese economic datasets.
Handles GBK encoding, metadata removal, and wide-to-long transformation.
"""
import re
from pathlib import Path
from typing import Optional, Tuple
import pandas as pd
import numpy as np
import streamlit as st


DATA_DIR = Path(__file__).parent.parent / "data"


@st.cache_data
def load_tax_data() -> pd.DataFrame:
    """
    Load and clean tax revenue dataset.
    
    Returns:
        DataFrame with columns: date, tax_revenue, tax_growth
    """
    file_path = DATA_DIR / "tax_per_mon_2012A.csv"
    
    # Read with GBK encoding, skip metadata rows
    df = pd.read_csv(file_path, encoding='gbk', skiprows=3, header=None)
    
    # Remove footer rows (notes at the end)
    df = df.dropna(how='all')
    df = df[~df[0].astype(str).str.contains('注:|数据来源', na=False)]
    
    # Rename columns
    df.columns = ['date', 'tax_revenue', 'tax_growth']
    
    # Remove rows with missing tax_revenue
    df = df.dropna(subset=['tax_revenue'])
    
    # Parse Chinese date format (e.g., "2025年12月" -> datetime)
    df['date'] = df['date'].apply(parse_chinese_date)
    
    # Sort by date
    df = df.sort_values('date').reset_index(drop=True)
    
    return df


@st.cache_data
def load_gdp_data() -> pd.DataFrame:
    """
    Load and clean provincial GDP dataset.
    Transforms from wide to long format.
    
    Returns:
        DataFrame with columns: province, year, gdp
    """
    file_path = DATA_DIR / "gdp_per_province.csv"
    
    # Read with GBK encoding, skip metadata rows
    df = pd.read_csv(file_path, encoding='gbk', skiprows=3, header=0)
    
    # Get year columns (format: 2025年, 2024年, etc.)
    year_cols = [col for col in df.columns if '年' in str(col)]
    
    # Remove footer rows
    df = df[~df.iloc[:, 0].astype(str).str.contains('注:|数据来源', na=False)]
    df = df.dropna(subset=[df.columns[0]])
    
    # Rename first column to province
    df = df.rename(columns={df.columns[0]: 'province'})
    
    # Melt to long format
    df_long = df.melt(
        id_vars=['province'],
        value_vars=year_cols,
        var_name='year',
        value_name='gdp'
    )
    
    # Clean year column (extract year number)
    df_long['year'] = df_long['year'].str.replace('年', '').astype(int)
    
    # Remove rows with missing GDP
    df_long = df_long.dropna(subset=['gdp'])
    
    # Sort by province and year
    df_long = df_long.sort_values(['province', 'year']).reset_index(drop=True)
    
    return df_long


@st.cache_data
def load_cpi_data() -> pd.DataFrame:
    """
    Load and clean CPI dataset.
    Uses the main CPI index (居民消费价格指数).
    Transforms from wide to long format.
    
    Returns:
        DataFrame with columns: date, cpi, cpi_type
    """
    file_path = DATA_DIR / "cpi_per_mon_2012A.csv"
    
    # Read with GBK encoding, skip metadata rows
    df = pd.read_csv(file_path, encoding='gbk', skiprows=2, header=0)
    
    # Remove footer rows
    df = df[~df.iloc[:, 0].astype(str).str.contains('数据来源', na=False)]
    df = df.dropna(subset=[df.columns[0]])
    
    # Rename first column to cpi_type
    df = df.rename(columns={df.columns[0]: 'cpi_type'})
    
    # Get month columns
    month_cols = [col for col in df.columns if col != 'cpi_type']
    
    # Melt to long format
    df_long = df.melt(
        id_vars=['cpi_type'],
        value_vars=month_cols,
        var_name='date',
        value_name='cpi'
    )
    
    # Parse Chinese date format
    df_long['date'] = df_long['date'].apply(parse_chinese_date)
    
    # Remove rows with missing CPI
    df_long = df_long.dropna(subset=['cpi'])
    
    # Clean CPI type name (remove the (上年同月=100) part)
    df_long['cpi_type'] = df_long['cpi_type'].str.replace(r'\(.*\)', '', regex=True).str.strip()
    
    # Sort by date and cpi_type
    df_long = df_long.sort_values(['date', 'cpi_type']).reset_index(drop=True)
    
    return df_long


@st.cache_data
def load_cpi_main() -> pd.DataFrame:
    """
    Load main CPI (居民消费价格指数) only - the first row in the CPI data.
    
    Returns:
        DataFrame with columns: date, cpi
    """
    file_path = DATA_DIR / "cpi_per_mon_2012A.csv"
    
    # Read with GBK encoding, skip metadata rows (2 header rows)
    df = pd.read_csv(file_path, encoding='gbk', skiprows=2, header=0, nrows=1)
    
    # First column is CPI type, rest are months
    # Get month columns
    month_cols = [col for col in df.columns if col != df.columns[0]]
    
    # Melt to long format
    df_long = df.melt(
        id_vars=[df.columns[0]],
        value_vars=month_cols,
        var_name='date',
        value_name='cpi'
    )
    
    # Parse Chinese date format
    df_long['date'] = df_long['date'].apply(parse_chinese_date)
    
    # Keep only date and cpi
    df_long = df_long[['date', 'cpi']].copy()
    
    # Remove rows with missing CPI
    df_long = df_long.dropna(subset=['cpi'])
    df_long = df_long.sort_values('date').reset_index(drop=True)
    
    return df_long


def parse_chinese_date(date_str: str) -> Optional[pd.Timestamp]:
    """
    Parse Chinese date format (e.g., "2025年12月" or "2025年1月").
    
    Args:
        date_str: Chinese date string
        
    Returns:
        pandas Timestamp or None if parsing fails
    """
    if pd.isna(date_str):
        return None
    
    date_str = str(date_str).strip()
    
    # Pattern: YYYY年M月 or YYYY年MM月
    match = re.match(r'(\d{4})年(\d{1,2})月', date_str)
    if match:
        year = int(match.group(1))
        month = int(match.group(2))
        return pd.Timestamp(year=year, month=month, day=1)
    
    return None


def get_dataset_by_name(dataset_name: str) -> Tuple[pd.DataFrame, str]:
    """
    Load a processed dataset by name.
    
    Args:
        dataset_name: Name of the dataset file
        
    Returns:
        Tuple of (DataFrame, dataset_type)
        dataset_type is one of: 'tax', 'gdp', 'cpi', 'cpi_main', 'other'
    """
    if 'tax' in dataset_name.lower():
        return load_tax_data(), 'tax'
    elif 'gdp' in dataset_name.lower():
        return load_gdp_data(), 'gdp'
    elif 'cpi' in dataset_name.lower():
        return load_cpi_main(), 'cpi_main'
    else:
        # Fallback to original loader for other files
        from .data_loader import load_dataset_by_name as original_load
        return original_load(dataset_name), 'other'


def get_available_processed_datasets() -> list:
    """
    Get list of available processed datasets.
    
    Returns:
        List of dataset names with descriptions
    """
    return [
        ('tax_per_mon_2012A.csv', '财政税收月度数据'),
        ('gdp_per_province.csv', '省级GDP数据'),
        ('cpi_per_mon_2012A.csv', 'CPI月度数据'),
    ]
