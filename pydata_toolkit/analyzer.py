"""Statistical analysis and outlier detection module."""

import pandas as pd
import numpy as np
from typing import Optional, Dict, Any, List


def quick_analysis(
    df: pd.DataFrame,
    include_correlations: bool = True,
    detect_outliers: bool = True,
    top_n: int = 5,
) -> Dict[str, Any]:
    """Quick statistical analysis of a DataFrame.
    
    Args:
        df: Input DataFrame
        include_correlations: Include correlation matrix
        detect_outliers: Detect outliers in numeric columns
        top_n: Number of top values to show for categorical columns
        
    Returns:
        Dictionary with analysis results
    """
    result = {
        "shape": df.shape,
        "dtypes": df.dtypes.to_dict(),
        "missing": df.isnull().sum().to_dict(),
        "missing_pct": (df.isnull().sum() / len(df) * 100).to_dict(),
        "numeric_summary": {},
        "categorical_summary": {},
        "duplicates": df.duplicated().sum(),
    }
    
    # Numeric columns analysis
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        stats = {
            "mean": float(df[col].mean()),
            "median": float(df[col].median()),
            "std": float(df[col].std()),
            "min": float(df[col].min()),
            "max": float(df[col].max()),
            "q25": float(df[col].quantile(0.25)),
            "q75": float(df[col].quantile(0.75)),
            "skew": float(df[col].skew()),
            "kurtosis": float(df[col].kurtosis()),
        }
        
        if detect_outliers:
            q1, q3 = stats["q25"], stats["q75"]
            iqr = q3 - q1
            outlier_mask = (df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)
            stats["outliers_count"] = int(outlier_mask.sum())
            stats["outliers_pct"] = float(outlier_mask.sum() / len(df) * 100)
        
        result["numeric_summary"][col] = stats
    
    # Categorical columns analysis
    cat_cols = df.select_dtypes(include=['object', 'category']).columns
    for col in cat_cols:
        value_counts = df[col].value_counts()
        result["categorical_summary"][col] = {
            "unique": int(df[col].nunique()),
            "top_values": value_counts.head(top_n).to_dict(),
            "most_common": str(value_counts.index[0]) if len(value_counts) > 0 else None,
        }
    
    # Correlations
    if include_correlations and len(numeric_cols) > 1:
        corr_matrix = df[numeric_cols].corr()
        # Find strong correlations
        strong_corr = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i + 1, len(corr_matrix.columns)):
                val = corr_matrix.iloc[i, j]
                if abs(val) > 0.7:
                    strong_corr.append({
                        "col1": corr_matrix.columns[i],
                        "col2": corr_matrix.columns[j],
                        "correlation": round(float(val), 3),
                    })
        result["correlations"] = {
            "matrix": corr_matrix.to_dict(),
            "strong_correlations": strong_corr,
        }
    
    return result


def detect_anomalies(
    df: pd.DataFrame,
    columns: Optional[List[str]] = None,
    method: str = "iqr",
    threshold: float = 1.5,
) -> pd.DataFrame:
    """Detect anomalies and return flagged rows.
    
    Args:
        df: Input DataFrame
        columns: Columns to check (default: all numeric)
        method: 'iqr', 'zscore', or 'isolation_forest'
        threshold: Detection threshold
        
    Returns:
        DataFrame with anomaly flags
    """
    result = df.copy()
    
    if columns is None:
        columns = result.select_dtypes(include=[np.number]).columns.tolist()
    
    for col in columns:
        if col not in result.columns:
            continue
        
        if method == "iqr":
            q1 = result[col].quantile(0.25)
            q3 = result[col].quantile(0.75)
            iqr = q3 - q1
            result[f"{col}_anomaly"] = (
                (result[col] < q1 - threshold * iqr) | 
                (result[col] > q3 + threshold * iqr)
            )
        elif method == "zscore":
            z = np.abs((result[col] - result[col].mean()) / result[col].std())
            result[f"{col}_anomaly"] = z > threshold
    
    return result


def profile_column(series: pd.Series) -> Dict[str, Any]:
    """Detailed profile of a single column.
    
    Args:
        series: Input Series
        
    Returns:
        Dictionary with column profile
    """
    profile = {
        "name": series.name,
        "dtype": str(series.dtype),
        "count": len(series),
        "null_count": int(series.isnull().sum()),
        "null_pct": float(series.isnull().sum() / len(series) * 100),
        "unique_count": int(series.nunique()),
        "unique_pct": float(series.nunique() / len(series) * 100),
    }
    
    if series.dtype in ['float64', 'int64']:
        profile.update({
            "mean": float(series.mean()),
            "median": float(series.median()),
            "std": float(series.std()),
            "min": float(series.min()),
            "max": float(series.max()),
            "distribution": "normal" if abs(series.skew()) < 0.5 else "skewed",
        })
    else:
        value_counts = series.value_counts()
        profile.update({
            "top_values": value_counts.head(10).to_dict(),
            "avg_length": float(series.astype(str).str.len().mean()),
        })
    
    return profile


def compare_dataframes(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
    key_column: Optional[str] = None,
) -> Dict[str, Any]:
    """Compare two DataFrames and find differences.
    
    Args:
        df1: First DataFrame
        df2: Second DataFrame
        key_column: Column to use as key for row matching
        
    Returns:
        Dictionary with comparison results
    """
    result = {
        "shape_diff": {
            "df1": df1.shape,
            "df2": df2.shape,
        },
        "column_diff": {
            "only_in_df1": list(set(df1.columns) - set(df2.columns)),
            "only_in_df2": list(set(df2.columns) - set(df1.columns)),
            "common": list(set(df1.columns) & set(df2.columns)),
        },
        "row_count_diff": len(df2) - len(df1),
    }
    
    # Compare common columns
    common_cols = list(set(df1.columns) & set(df2.columns))
    type_changes = {}
    for col in common_cols:
        if df1[col].dtype != df2[col].dtype:
            type_changes[col] = {"df1": str(df1[col].dtype), "df2": str(df2[col].dtype)}
    result["type_changes"] = type_changes
    
    return result
