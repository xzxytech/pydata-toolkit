# PyData Toolkit 🐍📊

A lightweight Python toolkit for data analysis, cleaning, and visualization. No heavy dependencies — just pandas and matplotlib.

## Features

- **Auto Clean** — Detect and fix common data issues (missing values, duplicates, type mismatches)
- **Quick Analysis** — One-function statistical summaries with outlier detection
- **Smart Visualization** — Auto-generate charts based on data types
- **Export Reports** — Generate HTML/PDF reports from DataFrames
- **Excel Magic** — Batch process Excel files with a single command

## Installation

```bash
pip install pydata-toolkit
```

Or from source:
```bash
git clone https://github.com/xzxytech/pydata-toolkit.git
cd pydata-toolkit
pip install -e .
```

## Quick Start

```python
from pydata_toolkit import auto_clean, quick_analysis, smart_plot, export_report

import pandas as pd
df = pd.read_csv("your_data.csv")

# Auto-clean: fix missing values, remove duplicates, standardize columns
df_clean = auto_clean(df)

# Quick analysis: stats, outliers, correlations
report = quick_analysis(df_clean)

# Smart visualization: auto-detect column types and plot
smart_plot(df_clean, output_dir="./charts")

# Export HTML report
export_report(df_clean, "report.html")
```

## CLI Usage

```bash
# Analyze a CSV file
pydata analyze data.csv

# Clean and export
pydata clean data.csv --output cleaned.csv

# Generate report
pydata report data.csv --format html

# Batch process Excel files
pydata batch ./excels/ --output ./results/
```

## Modules

| Module | Description |
|--------|-------------|
| `cleaner` | Data cleaning and preprocessing |
| `analyzer` | Statistical analysis and outlier detection |
| `visualizer` | Auto chart generation |
| `reporter` | HTML/PDF report generation |
| `excel_ops` | Excel batch processing |
| `cli` | Command-line interface |

## Requirements

- Python 3.8+
- pandas >= 1.5.0
- matplotlib >= 3.5.0
- openpyxl >= 3.0.0 (for Excel support)

## License

MIT License

## Author

**xzxytech** — Python developer & data analyst

- GitHub: [@xzxytech](https://github.com/xzxytech)
- Ko-fi: [xzxytech](https://ko-fi.com/xzxytech)
- Fiverr: [xzxtech](https://www.fiverr.com/xzxtech)

## Contributing

PRs welcome! Check the [Issues](https://github.com/xzxytech/pydata-toolkit/issues) for open tasks.

## Support

If you find this useful, consider [buying me a coffee](https://ko-fi.com/xzxytech) ☕
