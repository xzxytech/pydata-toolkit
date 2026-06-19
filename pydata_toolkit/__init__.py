"""PyData Toolkit - Lightweight data analysis toolkit."""

__version__ = "1.0.0"
__author__ = "xzxytech"

from .cleaner import auto_clean
from .analyzer import quick_analysis
from .visualizer import smart_plot
from .reporter import export_report

__all__ = ["auto_clean", "quick_analysis", "smart_plot", "export_report"]
