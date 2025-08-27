from typing import Dict, List, Any, Optional
from datetime import datetime, date
from margin_calculator import MarginCalculator
import json

class MarginReportGenerator:
    def __init__(self, db_path: str = "margin_analyzer.db"):
        self.calculator = MarginCalculator(db_path)
    
    def generate_executive_summary(self, period_days: int = 90) -> Dict[str, Any]:
        """Generate executive summary of margin performance."""
        # Get product and category analysis
        product_analysis = self.calculator.analyze_product_margins(save_analysis=False)
        category_analysis = self.calculator.analyze_category_margins()
        
        # Generate summary metrics
        summary = {
            'report_type': 'Executive Margin Summary',
            'report_date': date.today().strftime('%Y-%m-%d'),
            'period_days': period_days,
            'key_metrics': {
                'overall_margin_pct': product_analysis['overall_margin_pct'],
                'total_revenue': product_analysis['total_revenue'],
                'total_profit': product_analysis['total_profit'],
                'products_analyzed': product_analysis['products_analyzed']
            },
            'performance_indicators': self._generate_performance_indicators(product_analysis, category_analysis),
            'top_performers': self._identify_top_performers(product_analysis),
            'poor_performers': self._identify_poor_performers(product_analysis),
            'category_summary': self._generate_category_summary(category_analysis),
            'recommendations': self._generate_margin_recommendations(product_analysis, category_analysis)
        }
        
        return summary
    
    def generate_product_margin_report(self, product_ids: Optional[List[int]] = None,
                                     period_days: int = 90, format_type: str = "text") -> str:
        """Generate detailed product margin report."""
        analysis = self.calculator.analyze_product_margins(product_ids, save_analysis=False)
        
        if format_type == "csv":
            return self._generate_product_csv_report(analysis)
        else:
            return self._generate_product_text_report(analysis)
    
    def generate_category_performance_report(self, format_type: str = "text") -> str:
        """Generate category performance report."""
        analysis = self.calculator.analyze_category_margins()
        
        if format_type == "csv":
            return self._generate_category_csv_report(analysis)
        else:
            return self._generate_category_text_report(analysis)
    
    def generate_trend_analysis_report(self, product_id: Optional[int] = None,
                                     category_id: Optional[int] = None,
                                     days_back: int = 90, format_type: str = "text") -> str:
        """Generate margin trend analysis report."""
        analysis = self.calculator.analyze_margin_trends(product_id, category_id, days_back)
        
        if "error" in analysis:
            return f"Trend Analysis Error: {analysis['error']}"
        
        if format_type == "csv":
            return self._generate_trend_csv_report(analysis)
        else:
            return self._generate_trend_text_report(analysis)
    
    def generate_customer_margin_report(self, customer_name: Optional[str] = None,
                                      period_days: int = 90, format_type: str = "text") -> str:
        """Generate customer margin analysis report."""
        analysis = self.calculator.analyze_customer_margins(customer_name, period_days)
        
        if format_type == "csv":
            return self._generate_customer_csv_report(analysis)
        else:
            return self._generate_customer_text_report(analysis)
    
    def generate_channel_analysis_report(self, period_days: int = 90, format_type: str = "text") -> str:
        """Generate sales channel margin analysis report."""
        analysis = self.calculator.analyze_channel_margins(period_days)
        
        if format_type == "csv":
            return self._generate_channel_csv_report(analysis)
        else:
            return self._generate_channel_text_report(analysis)
    
    def generate_pricing_scenario_report(self, product_id: int, scenarios: List[Dict] = None) -> str:
        """Generate pricing scenario analysis report."""
        if scenarios is None:
            # Generate default scenarios
            scenarios = [
                {'type': 'price_increase', 'price_change': 10.0, 'volume_change': -5.0},
                {'type': 'price_decrease', 'price_change': -10.0, 'volume_change': 15.0},
                {'type': 'cost_reduction', 'cost_change': -10.0, 'volume_change': 0.0}
            ]
        
        report = "PRICING SCENARIO ANALYSIS REPORT\n"
        report += "=" * 45 + "\n\n"
        
        for i, scenario_params in enumerate(scenarios, 1):
            scenario = self.calculator.generate_pricing_scenarios(
                product_id,
                scenario_params.get('type', 'PRICE_CHANGE').upper(),
                scenario_params.get('price_change', 0.0),
                scenario_params.get('cost_change', 0.0),
                scenario_params.get('volume_change', 0.0)
            )
            
            if 'error' in scenario:
                report += f"Scenario {i}: {scenario['error']}\n\n"
                continue
            
            report += f"SCENARIO {i}: {scenario_params.get('type', 'Price Change').title()}\n"
            report += "-" * 30 + "\n"
            report += f"Product: {scenario['product_name']} ({scenario['product_code']})\n\n"
            
            # Current vs New comparison
            current = scenario['current_scenario']
            new = scenario['new_scenario']
            
            report += f"CURRENT STATE:\n"
            report += f"  Price: ${current['price']:.2f}\n"
            report += f"  Cost: ${current['cost']:.2f}\n"
            report += f"  Margin: {current['margin_pct']:.1f}%\n"
            report += f"  Volume: {current['volume']:.0f} units\n"
            report += f"  Revenue: ${current['revenue']:,.2f}\n"
            report += f"  Profit: ${current['profit']:,.2f}\n\n"
            
            report += f"NEW SCENARIO:\n"
            report += f"  Price: ${new['price']:.2f}\n"
            report += f"  Cost: ${new['cost']:.2f}\n"
            report += f"  Margin: {new['margin_pct']:.1f}%\n"
            report += f"  Volume: {new['volume']:.0f} units\n"
            report += f"  Revenue: ${new['revenue']:,.2f}\n"
            report += f"  Profit: ${new['profit']:,.2f}\n\n"
            
            # Impact analysis
            impact = scenario['impact_analysis']
            report += f"IMPACT ANALYSIS:\n"
            report += f"  Revenue Impact: ${impact['revenue_impact']:,.2f}\n"
            report += f"  Profit Impact: ${impact['profit_impact']:,.2f}\n"
            report += f"  Margin Change: {impact['margin_change']:+.1f}%\n"
            report += f"  Recommendation: {impact['recommendation']}\n"
            
            report += "\n" + "=" * 45 + "\n\n"
        
        return report
    
    def _generate_performance_indicators(self, product_analysis: Dict, category_analysis: Dict) -> Dict[str, Any]:
        """Generate performance indicators."""
        overall_margin = product_analysis['overall_margin_pct']
        
        # Margin performance rating
        if overall_margin >= 40:
            margin_status = 'EXCELLENT'
        elif overall_margin >= 30:
            margin_status = 'GOOD'
        elif overall_margin >= 20:
            margin_status = 'FAIR'
        else:
            margin_status = 'POOR'
        
        # Product performance distribution
        products = product_analysis['product_analysis']
        on_target = len([p for p in products if p.get('margin_variance', 0) >= 0])
        below_target = len([p for p in products if p.get('margin_variance', 0) < 0])
        
        # Category performance
        categories = category_analysis['category_analysis']
        strong_categories = len([c for c in categories if c.get('margin_variance', 0) >= 0])
        
        return {
            'overall_margin_status': margin_status,
            'products_on_target': on_target,
            'products_below_target': below_target,
            'strong_categories': strong_categories,
            'weak_categories': len(categories) - strong_categories,
            'margin_consistency': 'HIGH' if product_analysis.get('summary_stats', {}).get('margin_std_dev', 0) < 10 else 'LOW'
        }
    
    def _identify_top_performers(self, product_analysis: Dict) -> List[Dict]:
        """Identify top performing products."""
        products = product_analysis['product_analysis']
        # Sort by margin performance and take top 5
        top_performers = sorted(products, key=lambda x: x['actual_margin_pct'], reverse=True)[:5]
        
        return [{
            'product_name': p['product_name'],
            'product_code': p['product_code'],
            'margin_pct': p['actual_margin_pct'],
            'revenue': p['period_revenue'],
            'performance_rating': p['performance_rating']['rating']
        } for p in top_performers]
    
    def _identify_poor_performers(self, product_analysis: Dict) -> List[Dict]:
        """Identify poor performing products."""
        products = product_analysis['product_analysis']
        # Find products significantly below target or with negative margins
        poor_performers = [p for p in products if p['actual_margin_pct'] < 10 or p.get('margin_variance', 0) < -10]
        poor_performers = sorted(poor_performers, key=lambda x: x['actual_margin_pct'])[:5]
        
        return [{
            'product_name': p['product_name'],
            'product_code': p['product_code'],
            'margin_pct': p['actual_margin_pct'],
            'target_margin_pct': p['target_margin_pct'],
            'variance': p.get('margin_variance', 0),
            'revenue': p['period_revenue']
        } for p in poor_performers]
    
    def _generate_category_summary(self, category_analysis: Dict) -> Dict[str, Any]:
        """Generate category performance summary."""
        categories = category_analysis['category_analysis']
        
        if not categories:
            return {}
        
        return {
            'best_category': max(categories, key=lambda x: x['actual_margin_pct']),
            'worst_category': min(categories, key=lambda x: x['actual_margin_pct']),
            'highest_revenue_category': max(categories, key=lambda x: x.get('total_revenue', 0))
        }
    
    def _generate_margin_recommendations(self, product_analysis: Dict, category_analysis: Dict) -> List[str]:
        """Generate actionable margin improvement recommendations."""
        recommendations = []
        
        overall_margin = product_analysis['overall_margin_pct']
        poor_performers = self._identify_poor_performers(product_analysis)
        
        # Overall margin recommendations
        if overall_margin < 25:
            recommendations.append("URGENT: Overall margin below 25% - implement immediate cost reduction or pricing review")
        elif overall_margin < 35:
            recommendations.append("Review product mix and focus on higher-margin offerings")
        
        # Product-specific recommendations
        if poor_performers:
            recommendations.append(f"Address {len(poor_performers)} underperforming products with margins below 10%")
        
        # Category recommendations
        categories = category_analysis.get('category_analysis', [])
        weak_categories = [c for c in categories if c.get('margin_variance', 0) < -5]
        if weak_categories:
            category_names = [c['category_name'] for c in weak_categories[:3]]
            recommendations.append(f"Focus improvement efforts on categories: {', '.join(category_names)}")
        
        # Standard recommendations if performance is good
        if not recommendations:
            recommendations.extend([
                "Margin performance is strong - consider premium pricing opportunities",
                "Evaluate cost optimization opportunities to further improve margins",
                "Monitor competitor pricing to maintain competitive advantage"
            ])
        
        return recommendations
    
    def _generate_product_text_report(self, analysis: Dict) -> str:
        """Generate text format product margin report."""
        report = "PRODUCT MARGIN ANALYSIS REPORT\n"
        report += "=" * 40 + "\n\n"
        
        report += f"Analysis Period: {analysis['period_start']} to {analysis['period_end']}\n"
        report += f"Products Analyzed: {analysis['products_analyzed']}\n"
        report += f"Total Revenue: ${analysis['total_revenue']:,.2f}\n"
        report += f"Total Profit: ${analysis['total_profit']:,.2f}\n"
        report += f"Overall Margin: {analysis['overall_margin_pct']:.2f}%\n\n"
        
        # Summary statistics
        stats = analysis.get('summary_stats', {})
        if stats:
            report += "SUMMARY STATISTICS:\n"
            report += "-" * 25 + "\n"
            report += f"Average Margin: {stats['average_margin']:.2f}%\n"
            report += f"Median Margin: {stats['median_margin']:.2f}%\n"
            report += f"Min Margin: {stats['min_margin']:.2f}%\n"
            report += f"Max Margin: {stats['max_margin']:.2f}%\n"
            report += f"Margin Std Dev: {stats['margin_std_dev']:.2f}%\n\n"
        
        report += "PRODUCT DETAILS (Top 15 by Margin):\n"
        report += "-" * 45 + "\n"
        
        products = analysis['product_analysis'][:15]
        for i, product in enumerate(products, 1):
            report += f"{i}. {product['product_name']} ({product['product_code']})\n"
            report += f"   Category: {product['category_name']}\n"
            report += f"   Target Margin: {product['target_margin_pct']:.1f}%\n"
            report += f"   Actual Margin: {product['actual_margin_pct']:.2f}%\n"
            report += f"   Variance: {product['margin_variance']:+.1f}%\n"
            report += f"   Revenue: ${product['period_revenue']:,.2f}\n"
            report += f"   Units Sold: {product['period_units']:,.0f}\n"
            report += f"   Performance: {product['performance_rating']['rating']}\n"
            report += "-" * 30 + "\n"
        
        return report
    
    def _generate_product_csv_report(self, analysis: Dict) -> str:
        """Generate CSV format product margin report."""
        csv = "product_code,product_name,category_name,target_margin_pct,actual_margin_pct,"
        csv += "margin_variance,period_revenue,period_cost,period_profit,period_units,"
        csv += "avg_selling_price,avg_cost_per_unit,performance_rating,transaction_count\n"
        
        for product in analysis['product_analysis']:
            csv += f"{product['product_code']},\"{product['product_name']}\","
            csv += f"\"{product['category_name']}\",{product['target_margin_pct']},"
            csv += f"{product['actual_margin_pct']:.2f},{product['margin_variance']:.2f},"
            csv += f"{product['period_revenue']:.2f},{product['period_cost']:.2f},"
            csv += f"{product['period_profit']:.2f},{product['period_units']:.2f},"
            csv += f"{product['avg_selling_price']:.2f},{product['avg_cost_per_unit']:.2f},"
            csv += f"{product['performance_rating']['rating']},{product['transaction_count']}\n"
        
        return csv
    
    def _generate_category_text_report(self, analysis: Dict) -> str:
        """Generate text format category performance report."""
        report = "CATEGORY MARGIN PERFORMANCE REPORT\n"
        report += "=" * 45 + "\n\n"
        
        report += f"Analysis Date: {analysis['analysis_date']}\n"
        report += f"Categories Analyzed: {analysis['categories_analyzed']}\n\n"
        
        report += "CATEGORY PERFORMANCE:\n"
        report += "-" * 30 + "\n"
        
        for i, category in enumerate(analysis['category_analysis'], 1):
            report += f"{i}. {category['category_name']} ({category['category_code']})\n"
            report += f"   Products: {category['product_count']}\n"
            report += f"   Target Margin: {category['target_margin_pct']:.1f}%\n"
            report += f"   Actual Margin: {category['actual_margin_pct']:.2f}%\n"
            report += f"   Variance: {category['margin_variance']:+.1f}%\n"
            report += f"   Revenue: ${category['total_revenue']:,.2f}\n"
            report += f"   Profit: ${category['total_profit']:,.2f}\n"
            report += f"   Transactions: {category['transaction_count']:,}\n"
            report += f"   Performance: {category['performance_rating']['rating']}\n"
            report += "-" * 30 + "\n"
        
        return report
    
    def _generate_category_csv_report(self, analysis: Dict) -> str:
        """Generate CSV format category performance report."""
        csv = "category_code,category_name,target_margin_pct,actual_margin_pct,margin_variance,"
        csv += "product_count,transaction_count,total_revenue,total_cost,total_profit,"
        csv += "avg_selling_price,avg_cost_per_unit,performance_rating\n"
        
        for category in analysis['category_analysis']:
            csv += f"{category['category_code']},\"{category['category_name']}\","
            csv += f"{category['target_margin_pct']},{category['actual_margin_pct']:.2f},"
            csv += f"{category['margin_variance']:.2f},{category['product_count']},"
            csv += f"{category['transaction_count']},{category['total_revenue']:.2f},"
            csv += f"{category['total_cost']:.2f},{category['total_profit']:.2f},"
            csv += f"{category['avg_selling_price']:.2f},{category['avg_cost_per_unit']:.2f},"
            csv += f"{category['performance_rating']['rating']}\n"
        
        return csv
    
    def _generate_trend_text_report(self, analysis: Dict) -> str:
        """Generate text format trend analysis report."""
        report = "MARGIN TREND ANALYSIS REPORT\n"
        report += "=" * 35 + "\n\n"
        
        report += f"Analysis Period: {analysis['period_days']} days\n"
        report += f"Data Points: {analysis['data_points']}\n"
        if analysis.get('product_id'):
            report += f"Product ID: {analysis['product_id']}\n"
        if analysis.get('category_id'):
            report += f"Category ID: {analysis['category_id']}\n"
        report += f"Trend Direction: {analysis['trend_direction']}\n\n"
        
        # Statistics
        stats = analysis['statistics']
        report += "TREND STATISTICS:\n"
        report += "-" * 20 + "\n"
        report += f"Current Margin: {stats['current_margin']:.2f}%\n"
        report += f"Average Margin: {stats['average_margin']:.2f}%\n"
        report += f"Min Margin: {stats['min_margin']:.2f}%\n"
        report += f"Max Margin: {stats['max_margin']:.2f}%\n"
        report += f"Volatility (Std Dev): {stats['margin_volatility']:.2f}%\n"
        
        if 'trend_change_percent' in stats:
            report += f"Trend Change: {stats['trend_change_percent']:+.1f}%\n"
        
        report += "\nWEEKLY MARGIN DATA:\n"
        report += "-" * 25 + "\n"
        
        for week in analysis['weekly_data'][:8]:  # Show last 8 weeks
            report += f"Week of {week['week_start']}: {week['margin_pct']:.2f}% "
            report += f"(Revenue: ${week['revenue']:,.2f}, Units: {week['units_sold']:,.0f})\n"
        
        return report
    
    def _generate_trend_csv_report(self, analysis: Dict) -> str:
        """Generate CSV format trend analysis report."""
        csv = "week_start,margin_pct,revenue,cost,units_sold\n"
        
        for week in analysis['weekly_data']:
            csv += f"{week['week_start']},{week['margin_pct']:.2f},"
            csv += f"{week['revenue']:.2f},{week['cost']:.2f},{week['units_sold']:.0f}\n"
        
        return csv
    
    def _generate_customer_text_report(self, analysis: Dict) -> str:
        """Generate text format customer margin report."""
        report = "CUSTOMER MARGIN ANALYSIS REPORT\n"
        report += "=" * 40 + "\n\n"
        
        report += f"Analysis Period: {analysis['period_days']} days\n"
        report += f"Customers Analyzed: {analysis['customers_analyzed']}\n\n"
        
        stats = analysis['summary_stats']
        report += "SUMMARY STATISTICS:\n"
        report += "-" * 25 + "\n"
        report += f"Average Customer Margin: {stats['avg_customer_margin']:.2f}%\n"
        report += f"Best Customer Margin: {stats['best_customer_margin']:.2f}%\n"
        report += f"Worst Customer Margin: {stats['worst_customer_margin']:.2f}%\n\n"
        
        report += "TOP CUSTOMERS BY MARGIN:\n"
        report += "-" * 30 + "\n"
        
        for i, customer in enumerate(analysis['customer_analysis'][:15], 1):
            report += f"{i}. {customer['customer_name']}\n"
            report += f"   Margin: {customer['margin_pct']:.2f}%\n"
            report += f"   Revenue: ${customer['total_revenue']:,.2f}\n"
            report += f"   Profit: ${customer['total_profit']:,.2f}\n"
            report += f"   Transactions: {customer['transaction_count']}\n"
            report += f"   Performance: {customer['performance_rating']}\n"
            report += "-" * 25 + "\n"
        
        return report
    
    def _generate_customer_csv_report(self, analysis: Dict) -> str:
        """Generate CSV format customer margin report."""
        csv = "customer_name,transaction_count,total_revenue,total_cost,total_profit,"
        csv += "margin_pct,total_units,avg_selling_price,avg_cost_per_unit,performance_rating\n"
        
        for customer in analysis['customer_analysis']:
            csv += f"\"{customer['customer_name']}\",{customer['transaction_count']},"
            csv += f"{customer['total_revenue']:.2f},{customer['total_cost']:.2f},"
            csv += f"{customer['total_profit']:.2f},{customer['margin_pct']:.2f},"
            csv += f"{customer['total_units']:.2f},{customer['avg_selling_price']:.2f},"
            csv += f"{customer['avg_cost_per_unit']:.2f},{customer['performance_rating']}\n"
        
        return csv
    
    def _generate_channel_text_report(self, analysis: Dict) -> str:
        """Generate text format channel analysis report."""
        report = "SALES CHANNEL MARGIN ANALYSIS REPORT\n"
        report += "=" * 45 + "\n\n"
        
        report += f"Analysis Period: {analysis['period_days']} days\n"
        report += f"Channels Analyzed: {analysis['channels_analyzed']}\n"
        report += f"Total Revenue: ${analysis['summary_stats']['total_revenue']:,.2f}\n\n"
        
        report += "CHANNEL PERFORMANCE:\n"
        report += "-" * 25 + "\n"
        
        for i, channel in enumerate(analysis['channel_analysis'], 1):
            report += f"{i}. {channel['channel']} Channel\n"
            report += f"   Revenue: ${channel['total_revenue']:,.2f} ({channel['revenue_percentage']:.1f}%)\n"
            report += f"   Margin: {channel['margin_pct']:.2f}%\n"
            report += f"   Profit: ${channel['total_profit']:,.2f}\n"
            report += f"   Transactions: {channel['transaction_count']:,}\n"
            report += f"   Avg Price: ${channel['avg_selling_price']:.2f}\n"
            report += f"   Units Sold: {channel['total_units']:,.0f}\n"
            report += "-" * 25 + "\n"
        
        return report
    
    def _generate_channel_csv_report(self, analysis: Dict) -> str:
        """Generate CSV format channel analysis report."""
        csv = "channel,transaction_count,total_revenue,total_cost,total_profit,"
        csv += "margin_pct,revenue_percentage,total_units,avg_selling_price,avg_cost_per_unit\n"
        
        for channel in analysis['channel_analysis']:
            csv += f"{channel['channel']},{channel['transaction_count']},"
            csv += f"{channel['total_revenue']:.2f},{channel['total_cost']:.2f},"
            csv += f"{channel['total_profit']:.2f},{channel['margin_pct']:.2f},"
            csv += f"{channel['revenue_percentage']:.2f},{channel['total_units']:.2f},"
            csv += f"{channel['avg_selling_price']:.2f},{channel['avg_cost_per_unit']:.2f}\n"
        
        return csv