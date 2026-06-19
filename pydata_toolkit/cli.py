"""Command-line interface module."""

import argparse
import sys
import pandas as pd
from pathlib import Path


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="pydata",
        description="PyData Toolkit - Lightweight data analysis CLI",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Analyze a data file")
    analyze_parser.add_argument("file", help="Input file path (CSV/Excel)")
    analyze_parser.add_argument("--output", "-o", help="Output file path")
    analyze_parser.add_argument("--format", "-f", choices=["json", "html", "text"], default="text", help="Output format")
    
    # Clean command
    clean_parser = subparsers.add_parser("clean", help="Clean a data file")
    clean_parser.add_argument("file", help="Input file path")
    clean_parser.add_argument("--output", "-o", required=True, help="Output file path")
    clean_parser.add_argument("--dedup", action="store_true", help="Remove duplicates")
    clean_parser.add_argument("--fill", choices=["auto", "mean", "median", "mode", "ffill", "drop"], default="auto", help="Fill method for missing values")
    
    # Report command
    report_parser = subparsers.add_parser("report", help="Generate HTML report")
    report_parser.add_argument("file", help="Input file path")
    report_parser.add_argument("--output", "-o", default="report.html", help="Output HTML path")
    report_parser.add_argument("--title", "-t", default="Data Analysis Report", help="Report title")
    report_parser.add_argument("--no-charts", action="store_true", help="Skip chart generation")
    
    # Charts command
    charts_parser = subparsers.add_parser("charts", help="Generate charts")
    charts_parser.add_argument("file", help="Input file path")
    charts_parser.add_argument("--output-dir", "-o", default="./charts", help="Output directory")
    
    # Batch command
    batch_parser = subparsers.add_parser("batch", help="Batch process Excel/CSV files")
    batch_parser.add_argument("directory", help="Input directory")
    batch_parser.add_argument("--output", "-o", required=True, help="Output directory")
    batch_parser.add_argument("--action", choices=["clean", "analyze", "report"], default="clean", help="Action to perform")
    
    args = parser.parse_args()
    
    if args.command is None:
        parser.print_help()
        sys.exit(1)
    
    # Load data helper
    def load_file(path):
        p = Path(path)
        if p.suffix in ['.xlsx', '.xls']:
            return pd.read_excel(path)
        elif p.suffix == '.csv':
            return pd.read_csv(path)
        elif p.suffix == '.json':
            return pd.read_json(path)
        else:
            print(f"Unsupported file format: {p.suffix}")
            sys.exit(1)
    
    if args.command == "analyze":
        from .analyzer import quick_analysis
        df = load_file(args.file)
        result = quick_analysis(df)
        
        if args.format == "json":
            import json
            output = json.dumps(result, indent=2, default=str)
        elif args.format == "html":
            from .reporter import export_report
            output_path = args.output or "report.html"
            export_report(df, output_path)
            print(f"Report saved to {output_path}")
            return
        else:
            output = _format_text(result)
        
        if args.output:
            with open(args.output, 'w') as f:
                f.write(output)
            print(f"Analysis saved to {args.output}")
        else:
            print(output)
    
    elif args.command == "clean":
        from .cleaner import auto_clean
        df = load_file(args.file)
        cleaned = auto_clean(df, drop_duplicates=args.dedup, fill_method=args.fill, verbose=True)
        cleaned.to_csv(args.output, index=False)
        print(f"Cleaned data saved to {args.output}")
    
    elif args.command == "report":
        from .reporter import export_report
        df = load_file(args.file)
        export_report(df, args.output, title=args.title, include_charts=not args.no_charts)
        print(f"Report saved to {args.output}")
    
    elif args.command == "charts":
        from .visualizer import smart_plot
        df = load_file(args.file)
        saved = smart_plot(df, output_dir=args.output_dir)
        print(f"Generated {len(saved)} charts in {args.output_dir}")
    
    elif args.command == "batch":
        _batch_process(args.directory, args.output, args.action)


def _format_text(result):
    """Format analysis result as text."""
    lines = []
    lines.append(f"Shape: {result['shape'][0]} rows × {result['shape'][1]} columns")
    lines.append(f"Duplicates: {result['duplicates']}")
    lines.append("")
    
    if result.get("numeric_summary"):
        lines.append("Numeric Columns:")
        for col, stats in result["numeric_summary"].items():
            lines.append(f"  {col}: mean={stats['mean']:.2f}, median={stats['median']:.2f}, std={stats['std']:.2f}")
    
    if result.get("categorical_summary"):
        lines.append("\nCategorical Columns:")
        for col, stats in result["categorical_summary"].items():
            lines.append(f"  {col}: {stats['unique']} unique values")
    
    return "\n".join(lines)


def _batch_process(input_dir, output_dir, action):
    """Batch process files in a directory."""
    from .cleaner import auto_clean
    from .analyzer import quick_analysis
    from .reporter import export_report
    
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    files = list(Path(input_dir).glob("*.csv")) + list(Path(input_dir).glob("*.xlsx"))
    
    print(f"Found {len(files)} files to process")
    
    for f in files:
        print(f"Processing {f.name}...")
        try:
            if f.suffix == '.csv':
                df = pd.read_csv(f)
            else:
                df = pd.read_excel(f)
            
            if action == "clean":
                cleaned = auto_clean(df)
                cleaned.to_csv(f"{output_dir}/{f.stem}_cleaned.csv", index=False)
            elif action == "analyze":
                result = quick_analysis(df)
                import json
                with open(f"{output_dir}/{f.stem}_analysis.json", 'w') as out:
                    json.dump(result, out, indent=2, default=str)
            elif action == "report":
                export_report(df, f"{output_dir}/{f.stem}_report.html")
            
            print(f"  ✓ Done")
        except Exception as e:
            print(f"  ✗ Error: {e}")


if __name__ == "__main__":
    main()
