"""Tests for pydata-toolkit."""

import pytest
import pandas as pd
import numpy as np
import tempfile
import os


@pytest.fixture
def sample_df():
    """Create a sample DataFrame for testing."""
    np.random.seed(42)
    return pd.DataFrame({
        'name': ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve', 'Alice', 'Bob'],
        'age': [25, 30, 35, 28, 32, 25, 30],
        'salary': [50000, 60000, 70000, 55000, 65000, 50000, 60000],
        'department': ['Engineering', 'Marketing', 'Engineering', 'Sales', 'Marketing', 'Engineering', 'Marketing'],
        'score': [85.5, 90.2, 78.9, 92.1, 88.5, 85.5, 90.2],
        'missing_col': [1, 2, None, 4, None, 1, 2],
    })


@pytest.fixture
def messy_df():
    """Create a messy DataFrame with data quality issues."""
    return pd.DataFrame({
        ' First Name ': ['Alice', 'Bob', None, 'Diana', 'alice'],
        'Last-Name': ['Smith', 'Jones', 'Brown', None, 'smith'],
        'age': ['25', 'thirty', '35', '28', '32'],
        'salary': ['$50,000', '$60,000', 'N/A', '$55,000', '$65,000'],
        'date': ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04', '2024-01-05'],
    })


class TestCleaner:
    """Test cleaning functions."""
    
    def test_auto_clean_basic(self, sample_df):
        from pydata_toolkit.cleaner import auto_clean
        result = auto_clean(sample_df)
        assert len(result) <= len(sample_df)  # Duplicates removed
        assert result.isnull().sum().sum() == 0  # No missing values
    
    def test_auto_clean_no_dedup(self, sample_df):
        from pydata_toolkit.cleaner import auto_clean
        result = auto_clean(sample_df, drop_duplicates=False)
        assert len(result) == len(sample_df)
    
    def test_auto_clean_column_names(self, messy_df):
        from pydata_toolkit.cleaner import auto_clean
        result = auto_clean(messy_df)
        for col in result.columns:
            assert col == col.strip()
            assert ' ' not in col or '_' in col
    
    def test_remove_outliers(self):
        from pydata_toolkit.cleaner import remove_outliers
        df = pd.DataFrame({'values': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 1000]})
        result = remove_outliers(df, columns=['values'])
        assert 1000 not in result['values'].values
    
    def test_standardize_text(self):
        from pydata_toolkit.cleaner import standardize_text
        df = pd.DataFrame({'name': ['  Alice ', ' BOB', 'charlie  ']})
        result = standardize_text(df)
        assert result['name'].iloc[0] == 'alice'
        assert result['name'].iloc[1] == 'bob'


class TestAnalyzer:
    """Test analysis functions."""
    
    def test_quick_analysis(self, sample_df):
        from pydata_toolkit.analyzer import quick_analysis
        result = quick_analysis(sample_df)
        assert 'shape' in result
        assert 'numeric_summary' in result
        assert 'categorical_summary' in result
        assert result['shape'] == sample_df.shape
    
    def test_quick_analysis_correlations(self, sample_df):
        from pydata_toolkit.analyzer import quick_analysis
        result = quick_analysis(sample_df, include_correlations=True)
        assert 'correlations' in result
        assert 'matrix' in result['correlations']
    
    def test_detect_anomalies(self, sample_df):
        from pydata_toolkit.analyzer import detect_anomalies
        result = detect_anomalies(sample_df, columns=['age', 'salary'])
        assert 'age_anomaly' in result.columns
        assert 'salary_anomaly' in result.columns
    
    def test_profile_column(self, sample_df):
        from pydata_toolkit.analyzer import profile_column
        result = profile_column(sample_df['age'])
        assert result['name'] == 'age'
        assert 'mean' in result
        assert 'median' in result
    
    def test_compare_dataframes(self, sample_df):
        from pydata_toolkit.analyzer import compare_dataframes
        df2 = sample_df.copy()
        df2['new_col'] = 'test'
        result = compare_dataframes(sample_df, df2)
        assert 'new_col' in result['column_diff']['only_in_df2']


class TestVisualizer:
    """Test visualization functions."""
    
    def test_smart_plot(self, sample_df):
        from pydata_toolkit.visualizer import smart_plot
        with tempfile.TemporaryDirectory() as tmpdir:
            saved = smart_plot(sample_df, output_dir=tmpdir)
            assert len(saved) > 0
            for path in saved:
                assert os.path.exists(path)
    
    def test_plot_comparison(self, sample_df):
        from pydata_toolkit.visualizer import plot_comparison
        with tempfile.TemporaryDirectory() as tmpdir:
            df2 = sample_df.copy()
            df2['age'] = df2['age'] + 5
            path = plot_comparison(sample_df, df2, 'age', output_path=f"{tmpdir}/comp.png")
            assert os.path.exists(path)


class TestReporter:
    """Test report generation."""
    
    def test_export_report(self, sample_df):
        from pydata_toolkit.reporter import export_report
        with tempfile.TemporaryDirectory() as tmpdir:
            path = export_report(sample_df, f"{tmpdir}/report.html", include_charts=False)
            assert os.path.exists(path)
            with open(path) as f:
                content = f.read()
            assert 'Data Analysis Report' in content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
