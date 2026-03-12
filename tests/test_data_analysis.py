"""Tests for data_analysis.py module."""
import unittest
import pandas as pd
import numpy as np
from src.data_analysis import (
    get_summary_stats,
    analyze_missing_values,
    get_correlation_matrix,
    detect_outliers,
    get_value_counts
)


class TestDataAnalysis(unittest.TestCase):
    """Tests for data analysis functionality."""
    
    def setUp(self):
        """Create test data."""
        # Create a simple DataFrame for testing
        np.random.seed(42)
        self.test_df = pd.DataFrame({
            'numeric_col': np.random.rand(100),
            'categorical_col': np.random.choice(['A', 'B', 'C'], 100),
            'date_col': pd.date_range('2024-01-01', periods=100),
            'with_missing': np.where(np.random.rand(100) > 0.8, np.nan, np.random.rand(100)),
            'outlier_col': np.concatenate([
                np.random.rand(95),
                np.random.rand(5) * 10  # Outliers
            ])
        })
        
    def test_get_summary_stats(self):
        """Test generating statistical summary."""
        stats_df = get_summary_stats(self.test_df)
        self.assertIsInstance(stats_df, pd.DataFrame)
        self.assertGreater(len(stats_df), 0)
        
        # Check required statistics
        required_stats = ['count', 'missing', 'missing_pct', 'mean', 'median', 'std', 
                        'min', '25%', '50%', '75%', 'max', 'variance', 'skewness', 'kurtosis']
        
        for stat in required_stats:
            if stat in stats_df.columns:
                self.assertTrue(all(pd.notnull(stats_df[stat])))
                
    def test_analyze_missing_values(self):
        """Test analyzing missing values."""
        result = analyze_missing_values(self.test_df)
        self.assertIsInstance(result, pd.DataFrame)
        self.assertGreater(len(result), 0)
        
        # Check columns
        self.assertIn('column', result.columns)
        self.assertIn('missing_count', result.columns)
        self.assertIn('missing_pct', result.columns)
        
        # Verify missing values calculation
        with_missing_col = result[result['column'] == 'with_missing']
        self.assertGreater(with_missing_col['missing_count'].iloc[0], 0)
        self.assertGreater(with_missing_col['missing_pct'].iloc[0], 0)
        
    def test_get_correlation_matrix(self):
        """Test calculating correlation matrix."""
        corr_matrix = get_correlation_matrix(self.test_df)
        self.assertIsInstance(corr_matrix, pd.DataFrame)
        
        numeric_cols = self.test_df.select_dtypes(include=[np.number]).columns
        self.assertEqual(len(corr_matrix), len(numeric_cols))
        self.assertEqual(len(corr_matrix.columns), len(numeric_cols))
        
    def test_detect_outliers_iqr(self):
        """Test detecting outliers using IQR method."""
        result = detect_outliers(self.test_df, columns=['outlier_col'], method='iqr')
        self.assertIsInstance(result, pd.DataFrame)
        self.assertGreater(len(result), 0)
        
        self.assertIn('outlier_count', result.columns)
        self.assertIn('outlier_pct', result.columns)
        
    def test_detect_outliers_zscore(self):
        """Test detecting outliers using Z-score method."""
        result = detect_outliers(self.test_df, columns=['outlier_col'], method='zscore', threshold=2)
        self.assertIsInstance(result, pd.DataFrame)
        self.assertGreater(len(result), 0)
        
        self.assertIn('outlier_count', result.columns)
        self.assertIn('outlier_pct', result.columns)
        
    def test_get_value_counts(self):
        """Test getting value counts for categorical column."""
        result = get_value_counts(self.test_df, 'categorical_col')
        self.assertIsInstance(result, pd.DataFrame)
        
        self.assertIn('value', result.columns)
        self.assertIn('count', result.columns)
        self.assertIn('percentage', result.columns)
        
        # Check if all values are present
        unique_vals = self.test_df['categorical_col'].unique()
        result_vals = result['value'].unique()
        
        for val in unique_vals:
            self.assertIn(str(val), result_vals)
            
    def test_no_numeric_columns_error(self):
        """Test handling data with no numeric columns."""
        non_numeric_df = pd.DataFrame({
            'text_col': ['a', 'b', 'c'],
            'date_col': pd.date_range('2024-01-01', periods=3)
        })
        
        result = get_summary_stats(non_numeric_df)
        self.assertIsInstance(result, pd.DataFrame)
        self.assertIn('Message', result.columns)
        
    def test_correlation_matrix_error(self):
        """Test handling data with insufficient numeric columns."""
        single_numeric_df = pd.DataFrame({
            'numeric_col': [1, 2, 3],
            'text_col': ['a', 'b', 'c']
        })
        
        result = get_correlation_matrix(single_numeric_df)
        self.assertIsInstance(result, pd.DataFrame)
        self.assertIn('Message', result.columns)


if __name__ == '__main__':
    unittest.main()
