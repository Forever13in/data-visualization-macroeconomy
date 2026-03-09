"""Visualization module for creating interactive Plotly charts."""
from typing import Dict, List, Optional, Tuple, Union
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


# Color palette for consistent styling
COLOR_PALETTE = [
    '#636EFA', '#EF553B', '#00CC96', '#AB63FA', '#FFA15A',
    '#19D3F3', '#FF6692', '#B6E880', '#FF97FF', '#FECB52'
]


def create_line_chart(df: pd.DataFrame, x: str, y: str, 
                      color: Optional[str] = None,
                      title: Optional[str] = None) -> go.Figure:
    """
    Create an interactive line chart.
    
    Args:
        df: pandas DataFrame
        x: Column name for x-axis
        y: Column name for y-axis
        color: Optional column for color grouping
        title: Chart title
        
    Returns:
        Plotly Figure object
    """
    fig = px.line(df, x=x, y=y, color=color, title=title,
                  color_discrete_sequence=COLOR_PALETTE)
    fig.update_layout(
        hovermode='x unified',
        template='plotly_white',
        title_font_size=16
    )
    return fig


def create_scatter_plot(df: pd.DataFrame, x: str, y: str,
                        color: Optional[str] = None,
                        size: Optional[str] = None,
                        title: Optional[str] = None) -> go.Figure:
    """
    Create an interactive scatter plot.
    
    Args:
        df: pandas DataFrame
        x: Column name for x-axis
        y: Column name for y-axis
        color: Optional column for color grouping
        size: Optional column for marker size
        title: Chart title
        
    Returns:
        Plotly Figure object
    """
    fig = px.scatter(df, x=x, y=y, color=color, size=size, title=title,
                     color_discrete_sequence=COLOR_PALETTE,
                     opacity=0.7)
    fig.update_layout(
        template='plotly_white',
        title_font_size=16
    )
    return fig


def create_bar_chart(df: pd.DataFrame, x: str, y: Optional[str] = None,
                     color: Optional[str] = None,
                     orientation: str = 'v',
                     title: Optional[str] = None) -> go.Figure:
    """
    Create an interactive bar chart.
    
    Args:
        df: pandas DataFrame
        x: Column name for x-axis (or y-axis if horizontal)
        y: Optional column for y-axis (count if None)
        color: Optional column for color grouping
        orientation: 'v' for vertical, 'h' for horizontal
        title: Chart title
        
    Returns:
        Plotly Figure object
    """
    if y is None:
        # Count plot
        fig = px.histogram(df, x=x, color=color, title=title,
                          color_discrete_sequence=COLOR_PALETTE)
    else:
        fig = px.bar(df, x=x, y=y, color=color, orientation=orientation,
                     title=title, color_discrete_sequence=COLOR_PALETTE)
    
    fig.update_layout(
        template='plotly_white',
        title_font_size=16
    )
    return fig


def create_histogram(df: pd.DataFrame, column: str,
                     nbins: int = 30,
                     color: Optional[str] = None,
                     title: Optional[str] = None) -> go.Figure:
    """
    Create an interactive histogram.
    
    Args:
        df: pandas DataFrame
        column: Column name to plot
        nbins: Number of bins
        color: Optional column for color grouping
        title: Chart title
        
    Returns:
        Plotly Figure object
    """
    fig = px.histogram(df, x=column, color=color, nbins=nbins,
                       title=title, color_discrete_sequence=COLOR_PALETTE,
                       marginal='box')
    fig.update_layout(
        template='plotly_white',
        title_font_size=16,
        bargap=0.05
    )
    return fig


def create_box_plot(df: pd.DataFrame, y: str,
                    x: Optional[str] = None,
                    color: Optional[str] = None,
                    title: Optional[str] = None) -> go.Figure:
    """
    Create an interactive box plot.
    
    Args:
        df: pandas DataFrame
        y: Column name for y-axis
        x: Optional column for x-axis grouping
        color: Optional column for color grouping
        title: Chart title
        
    Returns:
        Plotly Figure object
    """
    fig = px.box(df, x=x, y=y, color=color, title=title,
                 color_discrete_sequence=COLOR_PALETTE)
    fig.update_layout(
        template='plotly_white',
        title_font_size=16
    )
    return fig


def create_correlation_heatmap(corr_matrix: pd.DataFrame,
                               title: str = "Correlation Heatmap") -> go.Figure:
    """
    Create an interactive correlation heatmap.
    
    Args:
        corr_matrix: Correlation matrix DataFrame
        title: Chart title
        
    Returns:
        Plotly Figure object
    """
    fig = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.index,
        colorscale='RdBu',
        zmid=0,
        text=corr_matrix.values.round(2),
        texttemplate='%{text}',
        textfont={"size": 10},
        hoverongaps=False
    ))
    
    fig.update_layout(
        title=title,
        title_font_size=16,
        template='plotly_white',
        xaxis_showgrid=False,
        yaxis_showgrid=False,
        width=700,
        height=600
    )
    
    return fig


def create_pie_chart(df: pd.DataFrame, values: str, names: str,
                     title: Optional[str] = None) -> go.Figure:
    """
    Create an interactive pie chart.
    
    Args:
        df: pandas DataFrame
        values: Column name for values
        names: Column name for slice names
        title: Chart title
        
    Returns:
        Plotly Figure object
    """
    fig = px.pie(df, values=values, names=names, title=title,
                 color_discrete_sequence=COLOR_PALETTE)
    fig.update_layout(
        template='plotly_white',
        title_font_size=16
    )
    return fig


def create_chart(chart_type: str, df: pd.DataFrame, 
                 x: Optional[str] = None, y: Optional[str] = None,
                 **kwargs) -> go.Figure:
    """
    Router function to create charts by type.
    
    Args:
        chart_type: Type of chart ('line', 'scatter', 'bar', 'histogram', 'box', 'pie')
        df: pandas DataFrame
        x: Column name for x-axis
        y: Column name for y-axis
        **kwargs: Additional arguments passed to specific chart functions
        
    Returns:
        Plotly Figure object
    """
    chart_functions = {
        'line': create_line_chart,
        'scatter': create_scatter_plot,
        'bar': create_bar_chart,
        'histogram': create_histogram,
        'box': create_box_plot,
        'pie': create_pie_chart
    }
    
    if chart_type not in chart_functions:
        raise ValueError(f"Unknown chart type: {chart_type}. "
                        f"Available types: {list(chart_functions.keys())}")
    
    func = chart_functions[chart_type]
    
    # Build arguments based on chart type
    if chart_type == 'histogram':
        return func(df, column=x, **kwargs)
    elif chart_type == 'box':
        return func(df, y=y, x=x, **kwargs)
    elif chart_type == 'pie':
        return func(df, values=y, names=x, **kwargs)
    else:
        return func(df, x=x, y=y, **kwargs)
