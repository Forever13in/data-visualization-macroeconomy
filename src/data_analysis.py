"""Data analysis module for statistical summaries and insights."""
from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np


def get_summary_stats(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate comprehensive statistical summary of a DataFrame.
    
    Args:
        df: pandas DataFrame
        
    Returns:
        DataFrame containing statistical summary
    """
    # Get basic stats for numeric columns
    numeric_df = df.select_dtypes(include=[np.number])
    
    if len(numeric_df.columns) == 0:
        return pd.DataFrame({'Message': ['No numeric columns found']})
    
    stats = numeric_df.describe().T
    
    # Add additional statistics
    stats['median'] = numeric_df.median()
    stats['variance'] = numeric_df.var()
    stats['skewness'] = numeric_df.skew()
    stats['kurtosis'] = numeric_df.kurtosis()
    stats['missing'] = numeric_df.isnull().sum()
    stats['missing_pct'] = (numeric_df.isnull().sum() / len(df) * 100).round(2)
    
    # Reorder columns
    col_order = ['count', 'missing', 'missing_pct', 'mean', 'median', 'std', 
                 'min', '25%', '50%', '75%', 'max', 'variance', 'skewness', 'kurtosis']
    stats = stats[[c for c in col_order if c in stats.columns]]
    
    return stats.round(2)


def analyze_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyze missing values in a DataFrame.
    
    Args:
        df: pandas DataFrame
        
    Returns:
        DataFrame with missing value analysis
    """
    missing_data = []
    
    for col in df.columns:
        missing_count = df[col].isnull().sum()
        total_count = len(df)
        missing_pct = (missing_count / total_count * 100) if total_count > 0 else 0
        
        missing_data.append({
            'column': col,
            'data_type': str(df[col].dtype),
            'total_count': total_count,
            'missing_count': missing_count,
            'missing_pct': round(missing_pct, 2),
            'non_missing': total_count - missing_count
        })
    
    result = pd.DataFrame(missing_data)
    result = result.sort_values('missing_count', ascending=False)
    
    return result


def get_correlation_matrix(df: pd.DataFrame, method: str = 'pearson') -> pd.DataFrame:
    """
    Calculate correlation matrix for numeric columns.
    
    Args:
        df: pandas DataFrame
        method: Correlation method ('pearson', 'kendall', 'spearman')
        
    Returns:
        DataFrame containing correlation matrix
    """
    numeric_df = df.select_dtypes(include=[np.number])
    
    if len(numeric_df.columns) < 2:
        return pd.DataFrame({'Message': ['Need at least 2 numeric columns for correlation']})
    
    return numeric_df.corr(method=method).round(3)


def detect_outliers(df: pd.DataFrame, columns: Optional[List[str]] = None, 
                    method: str = 'iqr', threshold: float = 1.5) -> pd.DataFrame:
    """
    Detect outliers in numeric columns using IQR or Z-score method.
    
    Args:
        df: pandas DataFrame
        columns: List of columns to check (default: all numeric)
        method: Detection method ('iqr' or 'zscore')
        threshold: IQR multiplier or Z-score threshold
        
    Returns:
        DataFrame with outlier counts and percentages
    """
    if columns is None:
        columns = df.select_dtypes(include=[np.number]).columns.tolist()
    
    outlier_data = []
    
    for col in columns:
        if col not in df.columns:
            continue
            
        if not np.issubdtype(df[col].dtype, np.number):
            continue
        
        data = df[col].dropna()
        
        if len(data) == 0:
            continue
        
        if method == 'iqr':
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - threshold * IQR
            upper_bound = Q3 + threshold * IQR
            outlier_mask = (data < lower_bound) | (data > upper_bound)
        else:  # zscore
            mean = data.mean()
            std = data.std()
            if std == 0:
                outlier_mask = pd.Series([False] * len(data), index=data.index)
            else:
                z_scores = np.abs((data - mean) / std)
                outlier_mask = z_scores > threshold
        
        outlier_count = outlier_mask.sum()
        total_count = len(df[col])
        outlier_pct = (outlier_count / total_count * 100) if total_count > 0 else 0
        
        outlier_data.append({
            'column': col,
            'method': method.upper(),
            'outlier_count': outlier_count,
            'total_count': total_count,
            'outlier_pct': round(outlier_pct, 2),
            'lower_bound': lower_bound if method == 'iqr' else None,
            'upper_bound': upper_bound if method == 'iqr' else None
        })
    
    return pd.DataFrame(outlier_data)


def get_value_counts(df: pd.DataFrame, column: str, top_n: int = 10) -> pd.DataFrame:
    """
    Get value counts for a categorical column.
    
    Args:
        df: pandas DataFrame
        column: Column name
        top_n: Number of top values to return
        
    Returns:
        DataFrame with value counts
    """
    if column not in df.columns:
        return pd.DataFrame({'Message': [f'Column {column} not found']})
    
    value_counts = df[column].value_counts().head(top_n)
    
    result = pd.DataFrame({
        'value': value_counts.index.astype(str),
        'count': value_counts.values,
        'percentage': (value_counts.values / len(df) * 100).round(2)
    })
    
    return result
