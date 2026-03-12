"""Tests for data_processor.py module."""
import unittest
import pandas as pd
from src.data_processor import (
    load_tax_data,
    load_gdp_data,
    load_cpi_data,
    load_cpi_main,
    parse_chinese_date,
    get_dataset_by_name,
    get_available_processed_datasets
)


class TestDataProcessor(unittest.TestCase):
    """Tests for data processing functionality."""
    
    def test_parse_chinese_date(self):
        """Test parsing Chinese date format."""
        date_str = "2024年12月"
        result = parse_chinese_date(date_str)
        self.assertIsInstance(result, pd.Timestamp)
        self.assertEqual(result.year, 2024)
        self.assertEqual(result.month, 12)
        self.assertEqual(result.day, 1)
        
    def test_parse_chinese_date_invalid(self):
        """Test parsing invalid date string returns None."""
        date_str = "无效日期"
        result = parse_chinese_date(date_str)
        self.assertIsNone(result)
        
    def test_load_tax_data(self):
        """Test loading and processing tax data."""
        df = load_tax_data()
        self.assertIsInstance(df, pd.DataFrame)
        self.assertGreater(len(df), 0)
        
        # Check required columns
        self.assertIn('date', df.columns)
        self.assertIn('tax_revenue', df.columns)
        self.assertIn('tax_growth', df.columns)
        
        # Check date format
        self.assertTrue(pd.api.types.is_datetime64_dtype(df['date']))
        
        # Check numeric columns
        self.assertTrue(pd.api.types.is_numeric_dtype(df['tax_revenue']))
        self.assertTrue(pd.api.types.is_numeric_dtype(df['tax_growth']))
        
        # Check data is sorted
        self.assertTrue(df['date'].is_monotonic_increasing)
        
    def test_load_gdp_data(self):
        """Test loading and processing GDP data."""
        df = load_gdp_data()
        self.assertIsInstance(df, pd.DataFrame)
        self.assertGreater(len(df), 0)
        
        # Check required columns
        self.assertIn('province', df.columns)
        self.assertIn('year', df.columns)
        self.assertIn('gdp', df.columns)
        
        # Check numeric columns
        self.assertTrue(pd.api.types.is_numeric_dtype(df['year']))
        self.assertTrue(pd.api.types.is_numeric_dtype(df['gdp']))
        
        # Check year range
        years = df['year'].unique()
        self.assertGreaterEqual(min(years), 2006)
        self.assertLessEqual(max(years), 2025)
        
    def test_load_cpi_data(self):
        """Test loading and processing CPI data."""
        df = load_cpi_data()
        self.assertIsInstance(df, pd.DataFrame)
        self.assertGreater(len(df), 0)
        
        # Check required columns
        self.assertIn('cpi_type', df.columns)
        self.assertIn('date', df.columns)
        self.assertIn('cpi', df.columns)
        
        # Check date format
        self.assertTrue(pd.api.types.is_datetime64_dtype(df['date']))
        
        # Check numeric columns
        self.assertTrue(pd.api.types.is_numeric_dtype(df['cpi']))
        
    def test_load_cpi_main(self):
        """Test loading and processing main CPI data."""
        df = load_cpi_main()
        self.assertIsInstance(df, pd.DataFrame)
        self.assertGreater(len(df), 0)
        
        # Check required columns
        self.assertIn('date', df.columns)
        self.assertIn('cpi', df.columns)
        
        # Check date format
        self.assertTrue(pd.api.types.is_datetime64_dtype(df['date']))
        
        # Check numeric columns
        self.assertTrue(pd.api.types.is_numeric_dtype(df['cpi']))
        
    def test_get_dataset_by_name(self):
        """Test getting dataset by name with type detection."""
        # Test tax dataset
        df, dtype = get_dataset_by_name("tax_per_mon_2012A.csv")
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(dtype, 'tax')
        
        # Test GDP dataset
        df, dtype = get_dataset_by_name("gdp_per_province.csv")
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(dtype, 'gdp')
        
        # Test CPI dataset
        df, dtype = get_dataset_by_name("cpi_per_mon_2012A.csv")
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(dtype, 'cpi_main')
        
    def test_get_available_processed_datasets(self):
        """Test getting available processed datasets."""
        datasets = get_available_processed_datasets()
        self.assertIsInstance(datasets, list)
        self.assertEqual(len(datasets), 3)
        
        # Check all required datasets are present
        expected = [
            ('tax_per_mon_2012A.csv', '财政税收月度数据'),
            ('gdp_per_province.csv', '省级GDP数据'),
            ('cpi_per_mon_2012A.csv', 'CPI月度数据')
        ]
        
        for dataset in expected:
            self.assertIn(dataset, datasets)


if __name__ == '__main__':
    unittest.main()
