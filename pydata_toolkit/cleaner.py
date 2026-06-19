"""Data cleaning and preprocessing module."""

import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Any


def auto_clean(
    df: pd.DataFrame,
    drop_duplicates: bool = True,
    fill_method: str = "auto",
    standardize_columns: bool = True,
    fix_types: bool = True,
    verbose: bool = False,
) -> pd.DataFrame:
    """Auto-clean a DataFrame: fix missing values, duplicates, and type issues.
    
    Args:
        df: Input DataFrame
        drop_duplicates: Remove duplicate rows
        fill_method: How to fill missing values ('auto', 'mean', 'median', 'mode', 'ffill', 'drop')
        standardize_columns: Convert column names to snake_case
        fix_types: Attempt to fix data types (e.g., strings that should be numbers)
        verbose: Print cleaning summary
        
    Returns:
        Cleaned DataFrame
    """
    result = df.copy()
    stats = {"rows_original": len(result), "duplicates_removed": 0, "nulls_filled": 0, "types_fixed": 0}
    
    # 1. Standardize column names
    if standardize_columns:
        result.columns = [_standardize_col(c) for c in result.columns]
    
    # 2. Remove duplicates
    if drop_duplicates:
        before = len(result)
        result = result.drop_duplicates()
        stats["duplicates_removed"] = before - len(result)
    
    # 3. Fix data types
    if fix_types:
        for col in result.columns:
            result[col], fixed = _try_fix_type(result[col])
            if fixed:
                stats["types_fixed"] += 1
    
    # 4. Fill missing values
    for col in result.columns:
        null_count = result[col].isnull().sum()
        if null_count > 0:
            result[col] = _fill_missing(result[col], fill_method)
            stats["nulls_filled"] += null_count
    
    if verbose:
        print(f"Cleaning summary:")
        print(f"  Rows: {stats['rows_original']} → {len(result)}")
        print(f"  Duplicates removed: {stats['duplicates_removed']}")
        print(f"  Nulls filled: {stats['nulls_filled']}")
        print(f"  Types fixed: {stats['types_fixed']}")
    
    return result


def _standardize_col(name: str) -> str:
    """Convert column name to snake_case."""
    import re
    s = str(name).strip()
    s = re.sub(r'[\s\-]+', '_', s)
    s = re.sub(r'([a-z])([A-Z])', r'\1_\2', s)
    s = re.sub(r'[^a-zA-Z0-9_]', '', s)
    return s.lower().strip('_')


def _try_fix_type(series: pd.Series) -> tuple:
    """Try to convert string columns to numeric if possible."""
    if series.dtype == object:
        # Try numeric conversion
        numeric = pd.to_numeric(series, errors='coerce')
        if numeric.notna().sum() > len(series) * 0.5:
            return numeric, True
    return series, False


def _fill_missing(series: pd.Series, method: str) -> pd.Series:
    """Fill missing values based on method."""
    if method == "auto":
        if series.dtype in ['float64', 'int64']:
            return series.fillna(series.median())
        else:
            return series.fillna(series.mode().iloc[0] if not series.mode().empty else "Unknown")
    elif method == "mean":
        return series.fillna(series.mean())
    elif method == "median":
        return series.fillna(series.median())
    elif method == "mode":
        return series.fillna(series.mode().iloc[0] if not series.mode().empty else "Unknown")
    elif method == "ffill":
        return series.fillna(method='ffill')
    elif method == "drop":
        return series.dropna()
    return series


def remove_outliers(
    df: pd.DataFrame,
    columns: Optional[List[str]] = None,
    method: str = "iqr",
    threshold: float = 1.5,
) -> pd.DataFrame:
    """Remove outliers from specified columns.
    
    Args:
        df: Input DataFrame
        columns: Columns to check (default: all numeric)
        method: 'iqr' or 'zscore'
        threshold: IQR multiplier or z-score threshold
        
    Returns:
        DataFrame with outliers removed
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
            mask = (result[col] >= q1 - threshold * iqr) & (result[col] <= q3 + threshold * iqr)
        elif method == "zscore":
            z = np.abs((result[col] - result[col].mean()) / result[col].std())
            mask = z <= threshold
        else:
            raise ValueError(f"Unknown method: {method}")
        
        result = result[mask]
    
    return result


def standardize_text(
    df: pd.DataFrame,
    columns: Optional[List[str]] = None,
    lower: bool = True,
    strip: bool = True,
    remove_special: bool = False,
) -> pd.DataFrame:
    """Standardize text columns.
    
    Args:
        df: Input DataFrame
        columns: Text columns to standardize (default: all object columns)
        lower: Convert to lowercase
        strip: Strip whitespace
        remove_special: Remove special characters
        
    Returns:
        DataFrame with standardized text
    """
    result = df.copy()
    
    if columns is None:
        columns = result.select_dtypes(include=['object']).columns.tolist()
    
    for col in columns:
        if col not in result.columns:
            continue
        if lower:
            result[col] = result[col].str.lower()
        if strip:
            result[col] = result[col].str.strip()
        if remove_special:
            result[col] = result[col].str.replace(r'[^a-zA-Z0-9\s]', '', regex=True)
    
    return result
