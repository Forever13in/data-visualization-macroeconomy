"""Tests for visualization.py module."""
import unittest
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from src.visualization import (
    create_line_chart,
    create_scatter_plot,
    create_bar_chart,
    create_histogram,
    create_box_plot,
    create_pie_chart,
    create_correlation_heatmap,
    create_chart
)


class TestVisualization(unittest.TestCase):
    """Tests for data visualization functionality."""
    
    def setUp(self):
        """Create test data."""
        np.random.seed(42)
        self.test_df = pd.DataFrame({
            'x_col': np.random.rand(100),
            'y_col': np.random.rand(100),
            'category_col': np.random.choice(['A', 'B', 'C'], 100),
            'size_col': np.random.rand(100) * 100,
            'date_col': pd.date_range('2024-01-01', periods=100),
            'value_col': np.random.randint(1, 10, 100)
        })
        
    def test_create_line_chart(self):
        """Test line chart creation."""
        fig = create_line_chart(self.test_df, 'date_col', 'y_col', 'category_col', title="Line Chart Test")
        self.assertIsInstance(fig, go.Figure)
        
    def test_create_scatter_plot(self):
        """Test scatter plot creation."""
        fig = create_scatter_plot(self.test_df, 'x_col', 'y_col', 'category_col', 'size_col', title="Scatter Plot Test")
        self.assertIsInstance(fig, go.Figure)
        
    def test_create_bar_chart(self):
        """Test bar chart creation."""
        fig = create_bar_chart(self.test_df, 'category_col', 'value_col', title="Bar Chart Test")
        self.assertIsInstance(fig, go.Figure)
        
        # Test vertical and horizontal orientations
        fig_v = create_bar_chart(self.test_df, 'category_col', 'value_col', orientation='v')
        fig_h = create_bar_chart(self.test_df, 'category_col', 'value_col', orientation='h')
        self.assertIsInstance(fig_v, go.Figure)
        self.assertIsInstance(fig_h, go.Figure)
        
    def test_create_histogram(self):
        """Test histogram creation."""
        fig = create_histogram(self.test_df, 'value_col', nbins=10, color='category_col', title="Histogram Test")
        self.assertIsInstance(fig, go.Figure)
        
    def test_create_box_plot(self):
        """Test box plot creation."""
        fig = create_box_plot(self.test_df, 'value_col', 'category_col', title="Box Plot Test")
        self.assertIsInstance(fig, go.Figure)
        
    def test_create_pie_chart(self):
        """Test pie chart creation."""
        fig = create_pie_chart(self.test_df.groupby('category_col')['value_col'].sum().reset_index(), 
                             'category_col', 'value_col', title="Pie Chart Test")
        self.assertIsInstance(fig, go.Figure)
        
    def test_create_correlation_heatmap(self):
        """Test correlation heatmap creation."""
        numeric_df = self.test_df.select_dtypes(include=[np.number])
        corr_matrix = numeric_df.corr()
        fig = create_correlation_heatmap(corr_matrix, title="Correlation Heatmap Test")
        self.assertIsInstance(fig, go.Figure)
        
    def test_create_chart_router(self):
        """Test chart type router function."""
        # Test all chart types
        for chart_type in ['line', 'scatter', 'bar', 'histogram', 'box', 'pie']:
            try:
                if chart_type == 'histogram':
                    fig = create_chart(chart_type, self.test_df, x='value_col')
                elif chart_type == 'box':
                    fig = create_chart(chart_type, self.test_df, y='value_col', x='category_col')
                elif chart_type == 'pie':
                    data = self.test_df.groupby('category_col')['value_col'].sum().reset_index()
                    fig = create_chart(chart_type, data, x='category_col', y='value_col')
                else:
                    fig = create_chart(chart_type, self.test_df, x='x_col', y='y_col')
                    
                self.assertIsInstance(fig, go.Figure)
                
            except Exception as e:
                self.fail(f"Failed to create {chart_type} chart: {str(e)}")
                
    def test_invalid_chart_type(self):
        """Test invalid chart type raises error."""
        with self.assertRaises(ValueError):
            create_chart('invalid_type', self.test_df, x='x_col', y='y_col')


if __name__ == '__main__':
    unittest.main()
