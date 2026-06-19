"""HTML/PDF report generation module."""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime


def export_report(
    df: pd.DataFrame,
    output_path: str = "report.html",
    title: str = "Data Analysis Report",
    include_charts: bool = True,
    chart_dir: str = "./charts",
) -> str:
    """Generate an HTML report from a DataFrame.
    
    Args:
        df: Input DataFrame
        output_path: Output file path
        title: Report title
        include_charts: Include chart images
        chart_dir: Directory with chart images
        
    Returns:
        Path to generated report
    """
    from .analyzer import quick_analysis
    from .visualizer import smart_plot
    
    # Generate analysis
    analysis = quick_analysis(df)
    
    # Generate charts if requested
    chart_files = []
    if include_charts:
        chart_files = smart_plot(df, output_dir=chart_dir)
    
    # Build HTML
    html = _build_html(title, df, analysis, chart_files, chart_dir)
    
    # Write file
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    return output_path


def _build_html(
    title: str,
    df: pd.DataFrame,
    analysis: Dict[str, Any],
    chart_files: list,
    chart_dir: str,
) -> str:
    """Build HTML report content."""
    
    # Summary stats table
    stats_rows = ""
    for col, stats in analysis.get("numeric_summary", {}).items():
        stats_rows += f"""
        <tr>
            <td>{col}</td>
            <td>{stats['mean']:.2f}</td>
            <td>{stats['median']:.2f}</td>
            <td>{stats['std']:.2f}</td>
            <td>{stats['min']:.2f}</td>
            <td>{stats['max']:.2f}</td>
            <td>{stats.get('outliers_count', 'N/A')}</td>
        </tr>"""
    
    # Missing values table
    missing_rows = ""
    for col, count in analysis.get("missing", {}).items():
        if count > 0:
            pct = analysis["missing_pct"][col]
            missing_rows += f"""
            <tr>
                <td>{col}</td>
                <td>{count}</td>
                <td>{pct:.1f}%</td>
            </tr>"""
    
    # Charts HTML
    charts_html = ""
    for chart_path in chart_files:
        chart_name = Path(chart_path).stem.replace('_', ' ').title()
        charts_html += f"""
        <div class="chart">
            <h3>{chart_name}</h3>
            <img src="{chart_path}" alt="{chart_name}">
        </div>"""
    
    # Categorical summary
    cat_rows = ""
    for col, stats in analysis.get("categorical_summary", {}).items():
        top_vals = ", ".join([f"{k} ({v})" for k, v in list(stats["top_values"].items())[:5]])
        cat_rows += f"""
        <tr>
            <td>{col}</td>
            <td>{stats['unique']}</td>
            <td>{top_vals}</td>
        </tr>"""
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f5f5f5; }}
        .container {{ background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
        th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #3498db; color: white; }}
        tr:hover {{ background: #f5f5f5; }}
        .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 20px 0; }}
        .stat-card {{ background: #ecf0f1; padding: 15px; border-radius: 8px; text-align: center; }}
        .stat-value {{ font-size: 24px; font-weight: bold; color: #2c3e50; }}
        .stat-label {{ color: #7f8c8d; font-size: 14px; }}
        .chart {{ margin: 20px 0; text-align: center; }}
        .chart img {{ max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        .footer {{ margin-top: 30px; padding-top: 15px; border-top: 1px solid #ddd; color: #7f8c8d; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{title}</h1>
        <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">{analysis['shape'][0]:,}</div>
                <div class="stat-label">Rows</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{analysis['shape'][1]}</div>
                <div class="stat-label">Columns</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{analysis['duplicates']}</div>
                <div class="stat-label">Duplicates</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{sum(analysis.get('missing', {}).values())}</div>
                <div class="stat-label">Missing Values</div>
            </div>
        </div>
        
        <h2>Numeric Summary</h2>
        <table>
            <tr>
                <th>Column</th><th>Mean</th><th>Median</th><th>Std Dev</th><th>Min</th><th>Max</th><th>Outliers</th>
            </tr>
            {stats_rows}
        </table>
        
        {"<h2>Categorical Summary</h2><table><tr><th>Column</th><th>Unique</th><th>Top Values</th></tr>" + cat_rows + "</table>" if cat_rows else ""}
        
        {"<h2>Missing Values</h2><table><tr><th>Column</th><th>Count</th><th>Percentage</th></tr>" + missing_rows + "</table>" if missing_rows else ""}
        
        {"<h2>Visualizations</h2>" + charts_html if charts_html else ""}
        
        <div class="footer">
            <p>Report generated by <strong>PyData Toolkit</strong> | <a href="https://github.com/xzxytech/pydata-toolkit">GitHub</a></p>
        </div>
    </div>
</body>
</html>"""
    
    return html
