#!/usr/bin/env python3
"""
Gross Margin Analyzer CLI
A command-line interface for analyzing product and service gross margins.
"""

import argparse
import sys
from datetime import datetime, date, timedelta
from margin_calculator import MarginCalculator
from margin_reports import MarginReportGenerator
import json

def main():
    parser = argparse.ArgumentParser(
        description="Analyze gross margins by product, service, and category",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze product margins for last 90 days
  python margin_cli.py analyze --type product --period 90
  
  # Analyze specific products
  python margin_cli.py analyze --type product --product-ids 1 2 3
  
  # Generate category performance report
  python margin_cli.py report --type category --format csv --output category_report.csv
  
  # Analyze customer margins
  python margin_cli.py analyze --type customer
  
  # Generate pricing scenarios
  python margin_cli.py scenario --product-id 1 --price-change 10.0 --volume-change -5.0
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Perform margin analysis')
    analyze_parser.add_argument('--type', required=True,
                              choices=['product', 'category', 'customer', 'channel', 'trends'],
                              help='Analysis type')
    analyze_parser.add_argument('--period', type=int, default=90,
                              help='Analysis period in days')
    analyze_parser.add_argument('--product-ids', nargs='*', type=int,
                              help='Specific product IDs to analyze')
    analyze_parser.add_argument('--category-ids', nargs='*', type=int,
                              help='Specific category IDs to analyze')
    analyze_parser.add_argument('--customer-name', help='Specific customer name')
    analyze_parser.add_argument('--start-date', help='Start date (YYYY-MM-DD)')
    analyze_parser.add_argument('--end-date', help='End date (YYYY-MM-DD)')
    analyze_parser.add_argument('--save', action='store_true', help='Save analysis results')
    analyze_parser.add_argument('--db-path', default='margin_analyzer.db', help='Database path')
    
    # Report command
    report_parser = subparsers.add_parser('report', help='Generate margin reports')
    report_parser.add_argument('--type', required=True,
                             choices=['executive', 'product', 'category', 'trend', 'customer', 'channel'],
                             help='Report type')
    report_parser.add_argument('--format', choices=['text', 'csv'], default='text',
                             help='Output format')
    report_parser.add_argument('--output', help='Output file path')
    report_parser.add_argument('--period', type=int, default=90, help='Analysis period in days')
    report_parser.add_argument('--product-ids', nargs='*', type=int,
                             help='Specific product IDs for product report')
    report_parser.add_argument('--product-id', type=int, help='Specific product ID for trend report')
    report_parser.add_argument('--category-id', type=int, help='Specific category ID for trend report')
    report_parser.add_argument('--customer-name', help='Specific customer for customer report')
    report_parser.add_argument('--db-path', default='margin_analyzer.db', help='Database path')
    
    # Scenario analysis command
    scenario_parser = subparsers.add_parser('scenario', help='Pricing scenario analysis')
    scenario_parser.add_argument('--product-id', type=int, required=True, help='Product ID')
    scenario_parser.add_argument('--price-change', type=float, default=0.0,
                               help='Price change percentage')
    scenario_parser.add_argument('--cost-change', type=float, default=0.0,
                               help='Cost change percentage')
    scenario_parser.add_argument('--volume-change', type=float, default=0.0,
                               help='Volume change percentage')
    scenario_parser.add_argument('--multiple-scenarios', action='store_true',
                               help='Generate multiple scenario variants')
    scenario_parser.add_argument('--db-path', default='margin_analyzer.db', help='Database path')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List database contents')
    list_parser.add_argument('--type', required=True,
                           choices=['products', 'categories', 'transactions', 'customers'],
                           help='What to list')
    list_parser.add_argument('--limit', type=int, default=20, help='Maximum number of records')
    list_parser.add_argument('--category-id', type=int, help='Filter by category ID')
    list_parser.add_argument('--db-path', default='margin_analyzer.db', help='Database path')
    
    # Dashboard command
    dashboard_parser = subparsers.add_parser('dashboard', help='Generate margin dashboard')
    dashboard_parser.add_argument('--period', type=int, default=90, help='Analysis period in days')
    dashboard_parser.add_argument('--output', help='Output file path (JSON format)')
    dashboard_parser.add_argument('--db-path', default='margin_analyzer.db', help='Database path')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    try:
        if args.command == 'analyze':
            run_margin_analysis(args)
        elif args.command == 'report':
            generate_report(args)
        elif args.command == 'scenario':
            run_scenario_analysis(args)
        elif args.command == 'list':
            list_data(args)
        elif args.command == 'dashboard':
            generate_dashboard(args)
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

def run_margin_analysis(args):
    """Run margin analysis with specified parameters."""
    calculator = MarginCalculator(args.db_path)
    
    print(f"Running {args.type} margin analysis...")
    
    if args.type == 'product':
        if args.product_ids:
            print(f"Analyzing products: {args.product_ids}")
        
        result = calculator.analyze_product_margins(
            product_ids=args.product_ids,
            period_start=args.start_date,
            period_end=args.end_date,
            save_analysis=args.save
        )
        
        print(f"\nPRODUCT MARGIN ANALYSIS RESULTS:")
        print("-" * 40)
        print(f"Products Analyzed: {result['products_analyzed']}")
        print(f"Period: {result['period_start']} to {result['period_end']}")
        print(f"Total Revenue: ${result['total_revenue']:,.2f}")
        print(f"Total Profit: ${result['total_profit']:,.2f}")
        print(f"Overall Margin: {result['overall_margin_pct']:.2f}%")
        
        # Show top and bottom performers
        products = result['product_analysis']
        if products:
            print(f"\nTOP 5 PERFORMERS:")
            for i, product in enumerate(products[:5], 1):
                print(f"{i}. {product['product_name']}: {product['actual_margin_pct']:.1f}% margin")
            
            print(f"\nBOTTOM 5 PERFORMERS:")
            bottom_products = sorted(products, key=lambda x: x['actual_margin_pct'])[:5]
            for i, product in enumerate(bottom_products, 1):
                print(f"{i}. {product['product_name']}: {product['actual_margin_pct']:.1f}% margin")
    
    elif args.type == 'category':
        result = calculator.analyze_category_margins(
            category_ids=args.category_ids,
            period_start=args.start_date,
            period_end=args.end_date
        )
        
        print(f"\nCATEGORY MARGIN ANALYSIS RESULTS:")
        print("-" * 45)
        print(f"Categories Analyzed: {result['categories_analyzed']}")
        
        for category in result['category_analysis']:
            print(f"\n{category['category_name']}:")
            print(f"  Target Margin: {category['target_margin_pct']:.1f}%")
            print(f"  Actual Margin: {category['actual_margin_pct']:.2f}%")
            print(f"  Variance: {category['margin_variance']:+.1f}%")
            print(f"  Revenue: ${category['total_revenue']:,.2f}")
            print(f"  Performance: {category['performance_rating']['rating']}")
    
    elif args.type == 'customer':
        result = calculator.analyze_customer_margins(
            customer_name=args.customer_name,
            period_days=args.period
        )
        
        print(f"\nCUSTOMER MARGIN ANALYSIS RESULTS:")
        print("-" * 45)
        print(f"Customers Analyzed: {result['customers_analyzed']}")
        summary = result['summary_stats']
        print(f"Average Customer Margin: {summary['avg_customer_margin']:.2f}%")
        print(f"Best Customer Margin: {summary['best_customer_margin']:.2f}%")
        print(f"Worst Customer Margin: {summary['worst_customer_margin']:.2f}%")
        
        print(f"\nTOP 10 CUSTOMERS BY MARGIN:")
        for i, customer in enumerate(result['customer_analysis'][:10], 1):
            print(f"{i}. {customer['customer_name']}: {customer['margin_pct']:.1f}% "
                  f"(${customer['total_revenue']:,.0f} revenue)")
    
    elif args.type == 'channel':
        result = calculator.analyze_channel_margins(period_days=args.period)
        
        print(f"\nCHANNEL MARGIN ANALYSIS RESULTS:")
        print("-" * 40)
        print(f"Channels Analyzed: {result['channels_analyzed']}")
        
        for channel in result['channel_analysis']:
            print(f"\n{channel['channel']} Channel:")
            print(f"  Margin: {channel['margin_pct']:.2f}%")
            print(f"  Revenue: ${channel['total_revenue']:,.2f} ({channel['revenue_percentage']:.1f}%)")
            print(f"  Transactions: {channel['transaction_count']:,}")
    
    elif args.type == 'trends':
        result = calculator.analyze_margin_trends(
            product_id=args.product_ids[0] if args.product_ids else None,
            category_id=args.category_ids[0] if args.category_ids else None,
            days_back=args.period
        )
        
        if 'error' in result:
            print(f"Trend Analysis Error: {result['error']}")
            return
        
        print(f"\nMARGIN TREND ANALYSIS RESULTS:")
        print("-" * 40)
        print(f"Period: {result['period_days']} days")
        print(f"Data Points: {result['data_points']}")
        print(f"Trend Direction: {result['trend_direction']}")
        
        stats = result['statistics']
        print(f"\nTrend Statistics:")
        print(f"  Current Margin: {stats['current_margin']:.2f}%")
        print(f"  Average Margin: {stats['average_margin']:.2f}%")
        print(f"  Volatility: {stats['margin_volatility']:.2f}%")
        if 'trend_change_percent' in stats:
            print(f"  Recent Change: {stats['trend_change_percent']:+.1f}%")

def generate_report(args):
    """Generate specified report type."""
    report_gen = MarginReportGenerator(args.db_path)
    
    print(f"Generating {args.type} report in {args.format} format...")
    
    if args.type == 'executive':
        if args.format == 'csv':
            print("Executive report is only available in text format")
            return
        summary = report_gen.generate_executive_summary(args.period)
        report_content = format_executive_summary(summary)
    
    elif args.type == 'product':
        report_content = report_gen.generate_product_margin_report(
            args.product_ids, args.period, args.format)
    
    elif args.type == 'category':
        report_content = report_gen.generate_category_performance_report(args.format)
    
    elif args.type == 'trend':
        report_content = report_gen.generate_trend_analysis_report(
            args.product_id, args.category_id, args.period, args.format)
    
    elif args.type == 'customer':
        report_content = report_gen.generate_customer_margin_report(
            args.customer_name, args.period, args.format)
    
    elif args.type == 'channel':
        report_content = report_gen.generate_channel_analysis_report(
            args.period, args.format)
    
    if args.output:
        with open(args.output, 'w') as f:
            f.write(report_content)
        print(f"Report saved to: {args.output}")
    else:
        print("\n" + report_content)

def run_scenario_analysis(args):
    """Run pricing scenario analysis."""
    calculator = MarginCalculator(args.db_path)
    report_gen = MarginReportGenerator(args.db_path)
    
    print(f"Running pricing scenario analysis for product {args.product_id}...")
    
    if args.multiple_scenarios:
        # Generate multiple scenarios
        scenarios = [
            {'type': 'price_increase', 'price_change': 10.0, 'volume_change': -5.0},
            {'type': 'price_decrease', 'price_change': -10.0, 'volume_change': 15.0},
            {'type': 'cost_reduction', 'cost_change': -10.0, 'volume_change': 0.0},
            {'type': 'custom', 'price_change': args.price_change, 'cost_change': args.cost_change, 'volume_change': args.volume_change}
        ]
        
        report = report_gen.generate_pricing_scenario_report(args.product_id, scenarios)
        print(report)
    
    else:
        # Single scenario
        scenario = calculator.generate_pricing_scenarios(
            args.product_id,
            "PRICE_CHANGE",
            args.price_change,
            args.cost_change,
            args.volume_change
        )
        
        if 'error' in scenario:
            print(f"Scenario Error: {scenario['error']}")
            return
        
        print(f"\nPRICING SCENARIO ANALYSIS:")
        print("-" * 35)
        print(f"Product: {scenario['product_name']} ({scenario['product_code']})")
        print(f"Scenario Date: {scenario['scenario_date']}")
        
        current = scenario['current_scenario']
        new = scenario['new_scenario']
        
        print(f"\nCURRENT STATE:")
        print(f"  Price: ${current['price']:.2f}")
        print(f"  Cost: ${current['cost']:.2f}")
        print(f"  Margin: {current['margin_pct']:.1f}%")
        print(f"  Monthly Volume: {current['volume']:.0f} units")
        print(f"  Monthly Revenue: ${current['revenue']:,.2f}")
        print(f"  Monthly Profit: ${current['profit']:,.2f}")
        
        print(f"\nSCENARIO PROJECTION:")
        print(f"  Price: ${new['price']:.2f} ({args.price_change:+.1f}%)")
        print(f"  Cost: ${new['cost']:.2f} ({args.cost_change:+.1f}%)")
        print(f"  Margin: {new['margin_pct']:.1f}%")
        print(f"  Monthly Volume: {new['volume']:.0f} units ({args.volume_change:+.1f}%)")
        print(f"  Monthly Revenue: ${new['revenue']:,.2f}")
        print(f"  Monthly Profit: ${new['profit']:,.2f}")
        
        impact = scenario['impact_analysis']
        print(f"\nIMPACT ANALYSIS:")
        print(f"  Revenue Impact: ${impact['revenue_impact']:,.2f}")
        print(f"  Profit Impact: ${impact['profit_impact']:,.2f}")
        print(f"  Margin Change: {impact['margin_change']:+.1f}%")
        print(f"  Recommendation: {impact['recommendation']}")

def list_data(args):
    """List database contents."""
    calculator = MarginCalculator(args.db_path)
    
    if args.type == 'products':
        products = calculator.db.get_product_margins()
        if args.category_id:
            products = [p for p in products if p.get('category_id') == args.category_id]
        
        print(f"\nPRODUCTS ({len(products)} total):")
        print("-" * 50)
        for product in products[:args.limit]:
            print(f"ID: {product['id']} - {product['product_name']} ({product['product_code']})")
            print(f"  Category: {product['category_name']}")
            print(f"  Type: {product['product_type']}")
            print(f"  List Price: ${product.get('list_price', 0):.2f}")
            print(f"  Standard Cost: ${product.get('standard_cost', 0):.2f}")
            if product.get('actual_margin_pct') is not None:
                print(f"  Actual Margin: {product['actual_margin_pct']:.1f}%")
    
    elif args.type == 'categories':
        categories = calculator.db.get_category_performance()
        print(f"\nCATEGORIES ({len(categories)} total):")
        print("-" * 40)
        for category in categories[:args.limit]:
            print(f"ID: {category['id']} - {category['category_name']} ({category['category_code']})")
            print(f"  Target Margin: {category['margin_target']:.1f}%")
            print(f"  Products: {category['product_count']}")
            if category.get('actual_margin_pct') is not None:
                print(f"  Actual Margin: {category['actual_margin_pct']:.1f}%")
            if category.get('total_revenue'):
                print(f"  Revenue: ${category['total_revenue']:,.2f}")
    
    elif args.type == 'transactions':
        end_date = date.today().strftime('%Y-%m-%d')
        start_date = (date.today() - timedelta(days=30)).strftime('%Y-%m-%d')
        transactions = calculator.db.get_sales_transactions(start_date, end_date, limit=args.limit)
        
        print(f"\nRECENT TRANSACTIONS ({len(transactions)} from last 30 days):")
        print("-" * 60)
        for transaction in transactions:
            print(f"Date: {transaction['transaction_date']} - {transaction['product_name']}")
            print(f"  Customer: {transaction['customer_name']}")
            print(f"  Quantity: {transaction['quantity']:,.2f} @ ${transaction['unit_price']:.2f}")
            print(f"  Revenue: ${transaction['net_revenue']:,.2f}")
            print(f"  Margin: {transaction['gross_margin_pct']:.1f}%")
    
    elif args.type == 'customers':
        # Get unique customers from recent transactions
        transactions = calculator.db.get_sales_transactions(
            (date.today() - timedelta(days=90)).strftime('%Y-%m-%d'),
            date.today().strftime('%Y-%m-%d')
        )
        
        customers = {}
        for transaction in transactions:
            customer = transaction['customer_name']
            if customer not in customers:
                customers[customer] = {
                    'name': customer,
                    'transaction_count': 0,
                    'total_revenue': 0,
                    'total_profit': 0
                }
            customers[customer]['transaction_count'] += 1
            customers[customer]['total_revenue'] += transaction['net_revenue']
            customers[customer]['total_profit'] += transaction['gross_profit']
        
        # Sort by revenue
        customer_list = sorted(customers.values(), key=lambda x: x['total_revenue'], reverse=True)
        
        print(f"\nCUSTOMERS ({len(customer_list)} with recent activity):")
        print("-" * 50)
        for customer in customer_list[:args.limit]:
            margin = (customer['total_profit'] / customer['total_revenue'] * 100) if customer['total_revenue'] > 0 else 0
            print(f"{customer['name']}")
            print(f"  Transactions: {customer['transaction_count']}")
            print(f"  Revenue (90 days): ${customer['total_revenue']:,.2f}")
            print(f"  Margin: {margin:.1f}%")

def generate_dashboard(args):
    """Generate margin analysis dashboard."""
    report_gen = MarginReportGenerator(args.db_path)
    
    print("Generating margin analysis dashboard...")
    
    summary = report_gen.generate_executive_summary(args.period)
    
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        print(f"Dashboard data saved to: {args.output}")
    else:
        print_dashboard_summary(summary)

def format_executive_summary(summary: Dict) -> str:
    """Format executive summary for display."""
    report = "EXECUTIVE MARGIN SUMMARY\n"
    report += "=" * 35 + "\n\n"
    
    report += f"Report Date: {summary['report_date']}\n"
    report += f"Period: {summary['period_days']} days\n\n"
    
    report += "KEY METRICS:\n"
    report += "-" * 15 + "\n"
    metrics = summary["key_metrics"]
    report += f"Overall Margin: {metrics['overall_margin_pct']:.2f}%\n"
    report += f"Total Revenue: ${metrics['total_revenue']:,.2f}\n"
    report += f"Total Profit: ${metrics['total_profit']:,.2f}\n"
    report += f"Products Analyzed: {metrics['products_analyzed']}\n\n"
    
    report += "PERFORMANCE INDICATORS:\n"
    report += "-" * 25 + "\n"
    indicators = summary["performance_indicators"]
    report += f"Overall Status: {indicators['overall_margin_status']}\n"
    report += f"Products On Target: {indicators['products_on_target']}\n"
    report += f"Products Below Target: {indicators['products_below_target']}\n"
    report += f"Strong Categories: {indicators['strong_categories']}\n"
    report += f"Margin Consistency: {indicators['margin_consistency']}\n\n"
    
    report += "TOP PERFORMERS:\n"
    report += "-" * 18 + "\n"
    for performer in summary["top_performers"]:
        report += f"- {performer['product_name']}: {performer['margin_pct']:.1f}%\n"
    
    report += "\nPOOR PERFORMERS:\n"
    report += "-" * 18 + "\n"
    for performer in summary["poor_performers"]:
        report += f"- {performer['product_name']}: {performer['margin_pct']:.1f}% "
        report += f"(Target: {performer['target_margin_pct']:.1f}%)\n"
    
    report += "\nRECOMMENDATIONS:\n"
    report += "-" * 18 + "\n"
    for i, rec in enumerate(summary["recommendations"], 1):
        report += f"{i}. {rec}\n"
    
    return report

def print_dashboard_summary(summary: Dict):
    """Print dashboard summary to console."""
    print("\nMARGIN ANALYSIS DASHBOARD")
    print("=" * 35)
    
    print(f"\nReport Date: {summary['report_date']}")
    print(f"Analysis Period: {summary['period_days']} days")
    
    # Key metrics
    metrics = summary["key_metrics"]
    print("\nKEY METRICS:")
    print("-" * 15)
    print(f"Overall Margin: {metrics['overall_margin_pct']:.2f}%")
    print(f"Total Revenue: ${metrics['total_revenue']:,.2f}")
    print(f"Total Profit: ${metrics['total_profit']:,.2f}")
    print(f"Products Analyzed: {metrics['products_analyzed']}")
    
    # Performance indicators
    indicators = summary["performance_indicators"]
    print(f"\nPERFORMANCE STATUS: {indicators['overall_margin_status']}")
    print(f"Products Meeting Targets: {indicators['products_on_target']}/{indicators['products_on_target'] + indicators['products_below_target']}")
    
    # Top performers
    if summary["top_performers"]:
        print(f"\nTOP PERFORMERS:")
        for performer in summary["top_performers"][:3]:
            print(f"- {performer['product_name']}: {performer['margin_pct']:.1f}%")
    
    # Poor performers
    if summary["poor_performers"]:
        print(f"\nNEEDS ATTENTION:")
        for performer in summary["poor_performers"][:3]:
            print(f"- {performer['product_name']}: {performer['margin_pct']:.1f}% margin")
    
    # Category summary
    category_summary = summary.get("category_summary", {})
    if category_summary and 'best_category' in category_summary:
        best_cat = category_summary['best_category']
        print(f"\nBEST CATEGORY: {best_cat['category_name']} ({best_cat['actual_margin_pct']:.1f}%)")

if __name__ == "__main__":
    main()