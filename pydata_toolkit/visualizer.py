"""Auto chart generation module."""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from pathlib import Path
from typing import Optional, List, Dict, Any

matplotlib.use('Agg')


def smart_plot(
    df: pd.DataFrame,
    output_dir: str = "./charts",
    max_cols: int = 10,
    figsize: tuple = (10, 6),
    style: str = "seaborn-v0_8-whitegrid",
) -> List[str]:
    """Auto-generate charts based on data types.
    
    Args:
        df: Input DataFrame
        output_dir: Directory to save charts
        max_cols: Maximum columns to plot
        figsize: Figure size
        style: Matplotlib style
        
    Returns:
        List of saved chart file paths
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    saved = []
    
    try:
        plt.style.use(style)
    except OSError:
        pass
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns[:max_cols]
    cat_cols = df.select_dtypes(include=['object', 'category']).columns[:max_cols]
    
    # Numeric columns: histogram + boxplot
    for col in numeric_cols:
        fig, axes = plt.subplots(1, 2, figsize=figsize)
        
        # Histogram
        axes[0].hist(df[col].dropna(), bins=30, color='#4a90d9', edgecolor='white', alpha=0.8)
        axes[0].set_title(f'{col} - Distribution')
        axes[0].set_xlabel(col)
        axes[0].set_ylabel('Frequency')
        
        # Boxplot
        axes[1].boxplot(df[col].dropna(), vert=True)
        axes[1].set_title(f'{col} - Box Plot')
        
        plt.tight_layout()
        path = f"{output_dir}/{col}_distribution.png"
        fig.savefig(path, dpi=100, bbox_inches='tight')
        plt.close(fig)
        saved.append(path)
    
    # Categorical columns: bar chart
    for col in cat_cols:
        value_counts = df[col].value_counts().head(15)
        
        fig, ax = plt.subplots(figsize=figsize)
        bars = ax.barh(range(len(value_counts)), value_counts.values, color='#4a90d9')
        ax.set_yticks(range(len(value_counts)))
        ax.set_yticklabels(value_counts.index)
        ax.set_title(f'{col} - Top Values')
        ax.set_xlabel('Count')
        
        # Add value labels
        for i, v in enumerate(value_counts.values):
            ax.text(v + 0.1, i, str(v), va='center')
        
        plt.tight_layout()
        path = f"{output_dir}/{col}_bar.png"
        fig.savefig(path, dpi=100, bbox_inches='tight')
        plt.close(fig)
        saved.append(path)
    
    # Correlation heatmap (if multiple numeric columns)
    if len(numeric_cols) > 1:
        fig, ax = plt.subplots(figsize=(max(8, len(numeric_cols)), max(6, len(numeric_cols) * 0.8)))
        corr = df[numeric_cols].corr()
        im = ax.imshow(corr, cmap='RdBu_r', vmin=-1, vmax=1)
        
        ax.set_xticks(range(len(corr.columns)))
        ax.set_yticks(range(len(corr.columns)))
        ax.set_xticklabels(corr.columns, rotation=45, ha='right')
        ax.set_yticklabels(corr.columns)
        
        # Add correlation values
        for i in range(len(corr)):
            for j in range(len(corr)):
                ax.text(j, i, f'{corr.iloc[i, j]:.2f}', ha='center', va='center',
                       color='white' if abs(corr.iloc[i, j]) > 0.5 else 'black')
        
        plt.colorbar(im)
        ax.set_title('Correlation Matrix')
        plt.tight_layout()
        path = f"{output_dir}/correlation_heatmap.png"
        fig.savefig(path, dpi=100, bbox_inches='tight')
        plt.close(fig)
        saved.append(path)
    
    # Time series plot (if datetime column exists)
    date_cols = df.select_dtypes(include=['datetime64']).columns
    if len(date_cols) > 0 and len(numeric_cols) > 0:
        date_col = date_cols[0]
        for num_col in numeric_cols[:3]:
            fig, ax = plt.subplots(figsize=figsize)
            ax.plot(df[date_col], df[num_col], color='#4a90d9', linewidth=1.5)
            ax.set_title(f'{num_col} over time')
            ax.set_xlabel(date_col)
            ax.set_ylabel(num_col)
            plt.xticks(rotation=45)
            plt.tight_layout()
            path = f"{output_dir}/{num_col}_timeseries.png"
            fig.savefig(path, dpi=100, bbox_inches='tight')
            plt.close(fig)
            saved.append(path)
    
    return saved


def plot_comparison(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
    column: str,
    labels: tuple = ("Before", "After"),
    output_path: str = "comparison.png",
) -> str:
    """Plot side-by-side comparison of a column in two DataFrames.
    
    Args:
        df1: First DataFrame
        df2: Second DataFrame
        column: Column to compare
        labels: Labels for the two datasets
        output_path: Output file path
        
    Returns:
        Path to saved chart
    """
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    if df1[column].dtype in ['float64', 'int64']:
        axes[0].hist(df1[column].dropna(), bins=30, color='#4a90d9', alpha=0.7)
        axes[0].set_title(f'{labels[0]} - {column}')
        axes[1].hist(df2[column].dropna(), bins=30, color='#e74c3c', alpha=0.7)
        axes[1].set_title(f'{labels[1]} - {column}')
    else:
        df1[column].value_counts().head(10).plot(kind='barh', ax=axes[0], color='#4a90d9')
        axes[0].set_title(f'{labels[0]} - {column}')
        df2[column].value_counts().head(10).plot(kind='barh', ax=axes[1], color='#e74c3c')
        axes[1].set_title(f'{labels[1]} - {column}')
    
    plt.tight_layout()
    fig.savefig(output_path, dpi=100, bbox_inches='tight')
    plt.close(fig)
    
    return output_path
