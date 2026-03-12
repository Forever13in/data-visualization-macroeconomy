"""Tests for data_loader.py module."""
import os
import unittest
from pathlib import Path
import pandas as pd
from src.data_loader import (
    validate_file,
    get_available_datasets,
    get_dataset_info,
    load_dataset_by_name
)
from src.data_processor import load_tax_data


class TestDataLoader(unittest.TestCase):
    """Tests for data loading functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.data_dir = Path(__file__).parent.parent / "data"
        self.valid_csv = self.data_dir / "tax_per_mon_2012A.csv"
        self.invalid_file = self.data_dir / "invalid.txt"
        
    def test_validate_file_valid_csv(self):
        """Test validating a valid CSV file."""
        is_valid, message = validate_file(str(self.valid_csv))
        self.assertTrue(is_valid)
        self.assertEqual(message, "Valid CSV file")
        
    def test_validate_file_invalid_extension(self):
        """Test validating a file with invalid extension."""
        with open(self.invalid_file, 'w', encoding='utf-8') as f:
            f.write("test,data\n1,2\n")
            
        is_valid, message = validate_file(str(self.invalid_file))
        self.assertFalse(is_valid)
        self.assertEqual(message, "File must be a CSV file")
        
    def test_validate_file_empty(self):
        """Test validating an empty file."""
        empty_file = self.data_dir / "empty.csv"
        open(empty_file, 'w').close()
        
        is_valid, message = validate_file(str(empty_file))
        self.assertFalse(is_valid)
        self.assertEqual(message, "File is empty")
        
    def test_get_available_datasets(self):
        """Test getting available datasets from data directory."""
        datasets = get_available_datasets()
        self.assertIsInstance(datasets, list)
        self.assertGreater(len(datasets), 0)
        self.assertIn("tax_per_mon_2012A.csv", datasets)
        self.assertIn("gdp_per_province.csv", datasets)
        self.assertIn("cpi_per_mon_2012A.csv", datasets)
        
    def test_get_dataset_info(self):
        """Test getting dataset metadata."""
        df = load_tax_data()
        info = get_dataset_info(df)
        
        self.assertIsInstance(info, dict)
        self.assertIn('rows', info)
        self.assertIn('columns', info)
        self.assertIn('column_names', info)
        self.assertIn('column_types', info)
        self.assertGreater(info['rows'], 0)
        self.assertGreater(info['columns'], 0)
        
    def test_load_dataset_by_name(self):
        """Test loading dataset by name."""
        df = load_dataset_by_name("tax_per_mon_2012A.csv")
        self.assertIsInstance(df, pd.DataFrame)
        self.assertGreater(len(df), 0)
        
    def tearDown(self):
        """Clean up test files."""
        if self.invalid_file.exists():
            os.remove(self.invalid_file)
            
        empty_file = self.data_dir / "empty.csv"
        if empty_file.exists():
            os.remove(empty_file)


if __name__ == '__main__':
    unittest.main()
