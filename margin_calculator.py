from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, date, timedelta
import sqlite3
from margin_database import MarginDatabase
import statistics

class MarginCalculator:
    def __init__(self, db_path: str = "margin_analyzer.db"):
        self.db = MarginDatabase(db_path)
    
    def analyze_product_margins(self, product_ids: Optional[List[int]] = None,
                              period_start: Optional[str] = None,
                              period_end: Optional[str] = None,
                              save_analysis: bool = True) -> Dict[str, Any]:
        """
        Analyze gross margins for products over a specified period.
        
        Args:
            product_ids: List of product IDs to analyze (None for all)
            period_start: Start date for analysis (YYYY-MM-DD)
            period_end: End date for analysis (YYYY-MM-DD)
            save_analysis: Whether to save analysis results
        
        Returns:
            Dictionary containing margin analysis results
        """
        if period_end is None:
            period_end = date.today().strftime('%Y-%m-%d')
        if period_start is None:
            period_start = (date.today() - timedelta(days=90)).strftime('%Y-%m-%d')
        
        # Get product margin data
        products = self.db.get_product_margins(product_ids)
        
        # Get sales transactions for the period
        transactions = self.db.get_sales_transactions(period_start, period_end, product_ids)
        
        # Analyze each product
        product_analysis = []
        total_revenue = 0
        total_cost = 0
        total_profit = 0
        
        for product in products:
            product_id = product['id']
            
            # Filter transactions for this product
            product_transactions = [t for t in transactions if t['id'] in [st_id for st_id in self._get_product_transaction_ids(product_id, period_start, period_end)]]
            
            if not product_transactions:
                continue
            
            # Calculate period metrics
            period_revenue = sum(t['net_revenue'] for t in product_transactions)
            period_cost = sum(t['total_cost'] for t in product_transactions)
            period_profit = period_revenue - period_cost
            period_margin = (period_profit / period_revenue * 100) if period_revenue > 0 else 0
            period_units = sum(t['quantity'] for t in product_transactions)
            
            # Calculate variance from target
            target_margin = product['target_margin_pct'] or 0
            margin_variance = period_margin - target_margin
            
            # Performance rating
            performance = self._rate_margin_performance(period_margin, target_margin)
            
            product_analysis.append({
                'product_id': product_id,
                'product_code': product['product_code'],
                'product_name': product['product_name'],
                'category_name': product['category_name'],
                'product_type': product['product_type'],
                'target_margin_pct': target_margin,
                'standard_margin_pct': product['standard_margin_pct'],
                'actual_margin_pct': period_margin,
                'margin_variance': margin_variance,
                'performance_rating': performance,
                'period_revenue': period_revenue,
                'period_cost': period_cost,
                'period_profit': period_profit,
                'period_units': period_units,
                'avg_selling_price': period_revenue / period_units if period_units > 0 else 0,
                'avg_cost_per_unit': period_cost / period_units if period_units > 0 else 0,
                'transaction_count': len(product_transactions)
            })
            
            total_revenue += period_revenue
            total_cost += period_cost
            total_profit += period_profit
        
        # Calculate overall metrics
        overall_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
        
        # Sort by margin performance
        product_analysis.sort(key=lambda x: x['actual_margin_pct'], reverse=True)
        
        analysis_result = {
            'analysis_date': date.today().strftime('%Y-%m-%d'),
            'period_start': period_start,
            'period_end': period_end,
            'products_analyzed': len(product_analysis),
            'total_revenue': total_revenue,
            'total_cost': total_cost,
            'total_profit': total_profit,
            'overall_margin_pct': overall_margin,
            'product_analysis': product_analysis,
            'summary_stats': self._calculate_summary_stats(product_analysis)
        }
        
        if save_analysis:
            # Save overall analysis
            self.db.save_margin_analysis({
                'analysis_date': date.today().strftime('%Y-%m-%d'),
                'analysis_type': 'PRODUCT',
                'period_start': period_start,
                'period_end': period_end,
                'total_revenue': total_revenue,
                'total_cost': total_cost,
                'gross_profit': total_profit,
                'gross_margin_pct': overall_margin,
                'margin_variance_pct': 0  # Could calculate vs company target
            })
        
        return analysis_result
    
    def analyze_category_margins(self, category_ids: Optional[List[int]] = None,
                               period_start: Optional[str] = None,
                               period_end: Optional[str] = None) -> Dict[str, Any]:
        """Analyze margins by product category."""
        if period_end is None:
            period_end = date.today().strftime('%Y-%m-%d')
        if period_start is None:
            period_start = (date.today() - timedelta(days=90)).strftime('%Y-%m-%d')
        
        # Get category performance data
        categories = self.db.get_category_performance(category_ids)
        
        category_analysis = []
        
        for category in categories:
            if category['total_revenue'] and category['total_revenue'] > 0:
                # Calculate variance from target
                target_margin = category['margin_target'] or 0
                actual_margin = category['actual_margin_pct'] or 0
                variance = actual_margin - target_margin
                
                # Performance rating
                performance = self._rate_margin_performance(actual_margin, target_margin)
                
                category_analysis.append({
                    'category_id': category['id'],
                    'category_code': category['category_code'],
                    'category_name': category['category_name'],
                    'target_margin_pct': target_margin,
                    'actual_margin_pct': actual_margin,
                    'margin_variance': variance,
                    'performance_rating': performance,
                    'product_count': category['product_count'],
                    'transaction_count': category['transaction_count'],
                    'total_revenue': category['total_revenue'],
                    'total_cost': category['total_cost'],
                    'total_profit': category['total_profit'],
                    'total_units_sold': category['total_units_sold'],
                    'avg_selling_price': category['avg_selling_price'],
                    'avg_cost_per_unit': category['avg_cost_per_unit']
                })
        
        # Sort by margin performance
        category_analysis.sort(key=lambda x: x['actual_margin_pct'], reverse=True)
        
        return {
            'analysis_date': date.today().strftime('%Y-%m-%d'),
            'period_start': period_start,
            'period_end': period_end,
            'categories_analyzed': len(category_analysis),
            'category_analysis': category_analysis,
            'summary_stats': self._calculate_summary_stats(category_analysis, 'category')
        }
    
    def analyze_margin_trends(self, product_id: Optional[int] = None,
                            category_id: Optional[int] = None,
                            days_back: int = 90) -> Dict[str, Any]:
        """Analyze margin trends over time."""
        trend_data = self.db.get_margin_trends(product_id, category_id, days_back)
        
        if not trend_data:
            return {'error': 'No trend data available for specified parameters'}
        
        # Group data by time periods (weekly)
        weekly_trends = self._aggregate_trends_by_week(trend_data)
        
        # Calculate trend statistics
        margin_values = [t['margin_pct'] for t in weekly_trends]
        revenue_values = [t['revenue'] for t in weekly_trends]
        
        if not margin_values:
            return {'error': 'Insufficient data for trend analysis'}
        
        trend_analysis = {
            'analysis_date': date.today().strftime('%Y-%m-%d'),
            'period_days': days_back,
            'data_points': len(weekly_trends),
            'product_id': product_id,
            'category_id': category_id,
            'statistics': {
                'current_margin': margin_values[0] if margin_values else 0,
                'average_margin': round(statistics.mean(margin_values), 2),
                'min_margin': round(min(margin_values), 2),
                'max_margin': round(max(margin_values), 2),
                'margin_volatility': round(statistics.stdev(margin_values), 2) if len(margin_values) > 1 else 0
            },
            'trend_direction': 'STABLE',
            'weekly_data': weekly_trends
        }
        
        # Determine trend direction
        if len(margin_values) >= 4:
            recent_avg = statistics.mean(margin_values[:2])  # Last 2 weeks
            older_avg = statistics.mean(margin_values[-2:])  # First 2 weeks
            
            change_pct = ((recent_avg - older_avg) / older_avg * 100) if older_avg > 0 else 0
            
            if change_pct > 5:
                trend_analysis['trend_direction'] = 'IMPROVING'
            elif change_pct < -5:
                trend_analysis['trend_direction'] = 'DECLINING'
            
            trend_analysis['statistics']['trend_change_percent'] = round(change_pct, 2)
        
        return trend_analysis
    
    def analyze_customer_margins(self, customer_name: Optional[str] = None,
                               period_days: int = 90) -> Dict[str, Any]:
        """Analyze margins by customer."""
        period_start = (date.today() - timedelta(days=period_days)).strftime('%Y-%m-%d')
        period_end = date.today().strftime('%Y-%m-%d')
        
        transactions = self.db.get_sales_transactions(period_start, period_end)
        
        if customer_name:
            transactions = [t for t in transactions if t['customer_name'] == customer_name]
        
        # Group by customer
        customer_data = {}
        for transaction in transactions:
            customer = transaction['customer_name']
            if customer not in customer_data:
                customer_data[customer] = {
                    'customer_name': customer,
                    'transactions': [],
                    'total_revenue': 0,
                    'total_cost': 0,
                    'total_profit': 0,
                    'total_units': 0
                }
            
            customer_data[customer]['transactions'].append(transaction)
            customer_data[customer]['total_revenue'] += transaction['net_revenue']
            customer_data[customer]['total_cost'] += transaction['total_cost']
            customer_data[customer]['total_profit'] += transaction['gross_profit']
            customer_data[customer]['total_units'] += transaction['quantity']
        
        # Calculate customer analysis
        customer_analysis = []
        for customer, data in customer_data.items():
            if data['total_revenue'] > 0:
                margin_pct = (data['total_profit'] / data['total_revenue']) * 100
                avg_price = data['total_revenue'] / data['total_units'] if data['total_units'] > 0 else 0
                avg_cost = data['total_cost'] / data['total_units'] if data['total_units'] > 0 else 0
                
                customer_analysis.append({
                    'customer_name': customer,
                    'transaction_count': len(data['transactions']),
                    'total_revenue': data['total_revenue'],
                    'total_cost': data['total_cost'],
                    'total_profit': data['total_profit'],
                    'margin_pct': margin_pct,
                    'total_units': data['total_units'],
                    'avg_selling_price': avg_price,
                    'avg_cost_per_unit': avg_cost,
                    'performance_rating': self._rate_customer_margin_performance(margin_pct)
                })
        
        # Sort by margin percentage
        customer_analysis.sort(key=lambda x: x['margin_pct'], reverse=True)
        
        return {
            'analysis_date': date.today().strftime('%Y-%m-%d'),
            'period_days': period_days,
            'customers_analyzed': len(customer_analysis),
            'customer_analysis': customer_analysis[:20],  # Top 20 customers
            'summary_stats': {
                'avg_customer_margin': round(statistics.mean([c['margin_pct'] for c in customer_analysis]), 2) if customer_analysis else 0,
                'best_customer_margin': max([c['margin_pct'] for c in customer_analysis]) if customer_analysis else 0,
                'worst_customer_margin': min([c['margin_pct'] for c in customer_analysis]) if customer_analysis else 0
            }
        }
    
    def analyze_channel_margins(self, period_days: int = 90) -> Dict[str, Any]:
        """Analyze margins by sales channel."""
        period_start = (date.today() - timedelta(days=period_days)).strftime('%Y-%m-%d')
        period_end = date.today().strftime('%Y-%m-%d')
        
        transactions = self.db.get_sales_transactions(period_start, period_end)
        
        # Group by channel
        channel_data = {}
        for transaction in transactions:
            channel = transaction['channel']
            if channel not in channel_data:
                channel_data[channel] = {
                    'channel': channel,
                    'total_revenue': 0,
                    'total_cost': 0,
                    'total_profit': 0,
                    'total_units': 0,
                    'transaction_count': 0
                }
            
            channel_data[channel]['total_revenue'] += transaction['net_revenue']
            channel_data[channel]['total_cost'] += transaction['total_cost']
            channel_data[channel]['total_profit'] += transaction['gross_profit']
            channel_data[channel]['total_units'] += transaction['quantity']
            channel_data[channel]['transaction_count'] += 1
        
        # Calculate channel analysis
        channel_analysis = []
        for channel, data in channel_data.items():
            if data['total_revenue'] > 0:
                margin_pct = (data['total_profit'] / data['total_revenue']) * 100
                
                channel_analysis.append({
                    'channel': channel,
                    'transaction_count': data['transaction_count'],
                    'total_revenue': data['total_revenue'],
                    'total_cost': data['total_cost'],
                    'total_profit': data['total_profit'],
                    'margin_pct': margin_pct,
                    'total_units': data['total_units'],
                    'avg_selling_price': data['total_revenue'] / data['total_units'] if data['total_units'] > 0 else 0,
                    'avg_cost_per_unit': data['total_cost'] / data['total_units'] if data['total_units'] > 0 else 0,
                    'revenue_percentage': 0  # Will calculate after sorting
                })
        
        # Calculate revenue percentages
        total_revenue = sum(c['total_revenue'] for c in channel_analysis)
        for channel in channel_analysis:
            channel['revenue_percentage'] = (channel['total_revenue'] / total_revenue * 100) if total_revenue > 0 else 0
        
        # Sort by revenue
        channel_analysis.sort(key=lambda x: x['total_revenue'], reverse=True)
        
        return {
            'analysis_date': date.today().strftime('%Y-%m-%d'),
            'period_days': period_days,
            'channels_analyzed': len(channel_analysis),
            'channel_analysis': channel_analysis,
            'summary_stats': {
                'total_revenue': total_revenue,
                'avg_channel_margin': round(statistics.mean([c['margin_pct'] for c in channel_analysis]), 2) if channel_analysis else 0
            }
        }
    
    def generate_pricing_scenarios(self, product_id: int, scenario_type: str = "PRICE_CHANGE",
                                 price_change_pct: float = 10.0,
                                 cost_change_pct: float = 0.0,
                                 volume_change_pct: float = 0.0) -> Dict[str, Any]:
        """Generate what-if pricing scenarios."""
        # Get current product data
        products = self.db.get_product_margins([product_id])
        if not products:
            return {'error': 'Product not found'}
        
        product = products[0]
        
        # Current metrics
        current_price = product['list_price'] or 0
        current_cost = product['standard_cost'] or 0
        current_margin = product['standard_margin_pct'] or 0
        
        # Get recent sales volume (last 30 days)
        recent_transactions = self.db.get_sales_transactions(
            (date.today() - timedelta(days=30)).strftime('%Y-%m-%d'),
            date.today().strftime('%Y-%m-%d'),
            [product_id]
        )
        current_volume = sum(t['quantity'] for t in recent_transactions) if recent_transactions else 100
        
        # Calculate scenario values
        scenario_price = current_price * (1 + price_change_pct / 100)
        scenario_cost = current_cost * (1 + cost_change_pct / 100)
        scenario_volume = current_volume * (1 + volume_change_pct / 100)
        
        scenario_margin = ((scenario_price - scenario_cost) / scenario_price * 100) if scenario_price > 0 else 0
        
        # Calculate financial impact
        current_revenue = current_price * current_volume
        current_total_cost = current_cost * current_volume
        current_profit = current_revenue - current_total_cost
        
        scenario_revenue = scenario_price * scenario_volume
        scenario_total_cost = scenario_cost * scenario_volume
        scenario_profit = scenario_revenue - scenario_total_cost
        
        profit_impact = scenario_profit - current_profit
        revenue_impact = scenario_revenue - current_revenue
        
        return {
            'product_id': product_id,
            'product_name': product['product_name'],
            'product_code': product['product_code'],
            'scenario_type': scenario_type,
            'scenario_date': date.today().strftime('%Y-%m-%d'),
            'changes': {
                'price_change_pct': price_change_pct,
                'cost_change_pct': cost_change_pct,
                'volume_change_pct': volume_change_pct
            },
            'current_scenario': {
                'price': current_price,
                'cost': current_cost,
                'margin_pct': current_margin,
                'volume': current_volume,
                'revenue': current_revenue,
                'profit': current_profit
            },
            'new_scenario': {
                'price': scenario_price,
                'cost': scenario_cost,
                'margin_pct': scenario_margin,
                'volume': scenario_volume,
                'revenue': scenario_revenue,
                'profit': scenario_profit
            },
            'impact_analysis': {
                'revenue_impact': revenue_impact,
                'profit_impact': profit_impact,
                'margin_change': scenario_margin - current_margin,
                'break_even_volume': self._calculate_break_even_volume(current_price, current_cost, scenario_price, scenario_cost),
                'recommendation': self._generate_scenario_recommendation(profit_impact, scenario_margin, current_margin)
            }
        }
    
    def _get_product_transaction_ids(self, product_id: int, start_date: str, end_date: str) -> List[int]:
        """Get transaction IDs for a product in a date range."""
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id FROM sales_transactions
                WHERE product_id = ? AND transaction_date BETWEEN ? AND ?
            """, (product_id, start_date, end_date))
            return [row[0] for row in cursor.fetchall()]
    
    def _rate_margin_performance(self, actual_margin: float, target_margin: float) -> Dict[str, Any]:
        """Rate margin performance against target."""
        if target_margin <= 0:
            return {'rating': 'UNKNOWN', 'score': 50}
        
        variance_pct = ((actual_margin - target_margin) / target_margin) * 100
        
        if variance_pct >= 10:
            rating = 'EXCELLENT'
            score = 90 + min(10, variance_pct - 10)
        elif variance_pct >= 0:
            rating = 'GOOD'
            score = 80 + variance_pct
        elif variance_pct >= -10:
            rating = 'FAIR'
            score = 70 + (variance_pct + 10)
        elif variance_pct >= -25:
            rating = 'POOR'
            score = 50 + (variance_pct + 25) * 20 / 15
        else:
            rating = 'CRITICAL'
            score = max(0, 50 + (variance_pct + 25))
        
        return {
            'rating': rating,
            'score': round(min(100, max(0, score)), 1),
            'variance_pct': round(variance_pct, 2)
        }
    
    def _rate_customer_margin_performance(self, margin_pct: float) -> str:
        """Rate customer margin performance."""
        if margin_pct >= 50:
            return 'EXCELLENT'
        elif margin_pct >= 35:
            return 'GOOD'
        elif margin_pct >= 20:
            return 'FAIR'
        elif margin_pct >= 10:
            return 'POOR'
        else:
            return 'CRITICAL'
    
    def _calculate_summary_stats(self, analysis_data: List[Dict], analysis_type: str = 'product') -> Dict[str, Any]:
        """Calculate summary statistics for analysis."""
        if not analysis_data:
            return {}
        
        margins = [item['actual_margin_pct'] for item in analysis_data]
        revenues = [item.get('total_revenue', item.get('period_revenue', 0)) for item in analysis_data]
        
        return {
            'average_margin': round(statistics.mean(margins), 2),
            'median_margin': round(statistics.median(margins), 2),
            'min_margin': round(min(margins), 2),
            'max_margin': round(max(margins), 2),
            'margin_std_dev': round(statistics.stdev(margins), 2) if len(margins) > 1 else 0,
            'total_revenue': sum(revenues),
            'items_above_target': len([item for item in analysis_data if item.get('margin_variance', 0) > 0]),
            'items_below_target': len([item for item in analysis_data if item.get('margin_variance', 0) <= 0])
        }
    
    def _aggregate_trends_by_week(self, trend_data: List[Dict]) -> List[Dict]:
        """Aggregate daily trend data into weekly periods."""
        if not trend_data:
            return []
        
        # Group by week
        weekly_data = {}
        for item in trend_data:
            trend_date = datetime.strptime(item['trend_date'], '%Y-%m-%d').date()
            week_start = trend_date - timedelta(days=trend_date.weekday())
            week_key = week_start.strftime('%Y-%m-%d')
            
            if week_key not in weekly_data:
                weekly_data[week_key] = {
                    'week_start': week_key,
                    'revenue': 0,
                    'cost': 0,
                    'units_sold': 0
                }
            
            weekly_data[week_key]['revenue'] += item['revenue']
            weekly_data[week_key]['cost'] += item['cost']
            weekly_data[week_key]['units_sold'] += item['units_sold']
        
        # Calculate weekly margins
        weekly_trends = []
        for week_data in weekly_data.values():
            margin_pct = ((week_data['revenue'] - week_data['cost']) / week_data['revenue'] * 100) if week_data['revenue'] > 0 else 0
            weekly_trends.append({
                'week_start': week_data['week_start'],
                'revenue': week_data['revenue'],
                'cost': week_data['cost'],
                'margin_pct': round(margin_pct, 2),
                'units_sold': week_data['units_sold']
            })
        
        # Sort by week (most recent first)
        weekly_trends.sort(key=lambda x: x['week_start'], reverse=True)
        return weekly_trends
    
    def _calculate_break_even_volume(self, current_price: float, current_cost: float,
                                   new_price: float, new_cost: float) -> Optional[float]:
        """Calculate break-even volume for price/cost changes."""
        if new_price <= new_cost:
            return None  # No break-even possible if no profit margin
        
        # Break-even is where new scenario profit equals current profit
        current_unit_profit = current_price - current_cost
        new_unit_profit = new_price - new_cost
        
        if current_unit_profit <= 0 or new_unit_profit <= 0:
            return None
        
        # Assuming we need to maintain the same total profit
        # current_volume * current_unit_profit = new_volume * new_unit_profit
        # new_volume = (current_volume * current_unit_profit) / new_unit_profit
        
        return 100 * (current_unit_profit / new_unit_profit)  # Using 100 as baseline volume
    
    def _generate_scenario_recommendation(self, profit_impact: float, new_margin: float, current_margin: float) -> str:
        """Generate recommendation for pricing scenario."""
        if profit_impact > 0 and new_margin > current_margin:
            return "RECOMMEND: Positive profit impact with improved margin"
        elif profit_impact > 0 and new_margin < current_margin:
            return "CONSIDER: Positive profit impact but lower margin"
        elif profit_impact < 0 and new_margin > current_margin:
            return "EVALUATE: Higher margin but negative profit impact"
        else:
            return "NOT RECOMMENDED: Negative profit impact and lower margin"