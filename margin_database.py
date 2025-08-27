import sqlite3
import os
import json
from datetime import datetime, date, timedelta
from typing import Dict, List, Any, Optional
import random

class MarginDatabase:
    def __init__(self, db_path: str = "margin_analyzer.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with schema and sample data."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Check if database is already initialized
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='products'")
            if not cursor.fetchone():
                # Read and execute schema only if tables don't exist
                with open('margin_schema.sql', 'r') as f:
                    schema = f.read()
                conn.executescript(schema)
            
            # Insert sample data if tables are empty
            self._insert_sample_data(conn)
    
    def _insert_sample_data(self, conn: sqlite3.Connection):
        """Insert comprehensive sample data into the database."""
        cursor = conn.cursor()
        
        # Check if data already exists
        cursor.execute("SELECT COUNT(*) FROM products")
        if cursor.fetchone()[0] > 0:
            return
        
        # Insert sample products
        products = [
            # Hardware Products
            ("HW001", "Enterprise Server Model X1", "High-performance server for enterprise applications", 1, "PRODUCT", "EACH", 2500.00, 4000.00, 3200.00, 37.5),
            ("HW002", "Network Switch 24-Port", "Managed network switch with 24 ports", 1, "PRODUCT", "EACH", 800.00, 1400.00, 1000.00, 42.9),
            ("HW003", "Workstation Pro", "Professional workstation for CAD/design work", 1, "PRODUCT", "EACH", 1800.00, 3200.00, 2400.00, 43.8),
            ("HW004", "Storage Array 10TB", "Enterprise storage solution", 1, "PRODUCT", "EACH", 3200.00, 5500.00, 4200.00, 41.8),
            ("HW005", "Tablet Device", "Rugged tablet for field operations", 1, "PRODUCT", "EACH", 350.00, 800.00, 600.00, 56.3),
            
            # Software Products
            ("SW001", "Enterprise Database License", "Database software license per user", 2, "PRODUCT", "EACH", 150.00, 800.00, 500.00, 81.3),
            ("SW002", "Analytics Platform", "Business intelligence and analytics suite", 2, "PRODUCT", "EACH", 200.00, 1200.00, 800.00, 83.3),
            ("SW003", "Security Suite", "Comprehensive security software package", 2, "PRODUCT", "EACH", 80.00, 500.00, 300.00, 84.0),
            ("SW004", "Project Management Tool", "Enterprise project management software", 2, "PRODUCT", "EACH", 50.00, 400.00, 250.00, 87.5),
            ("SW005", "Mobile App License", "Custom mobile application license", 2, "PRODUCT", "EACH", 25.00, 200.00, 120.00, 87.5),
            
            # Professional Services
            ("SV001", "System Integration", "Custom system integration services", 3, "SERVICE", "HOUR", 85.00, 150.00, 120.00, 43.3),
            ("SV002", "Data Migration", "Data migration and conversion services", 3, "SERVICE", "HOUR", 75.00, 140.00, 110.00, 46.4),
            ("SV003", "Custom Development", "Custom software development services", 3, "SERVICE", "HOUR", 90.00, 160.00, 130.00, 43.8),
            ("SV004", "Business Consulting", "Strategic business consulting", 3, "SERVICE", "HOUR", 120.00, 200.00, 160.00, 40.0),
            ("SV005", "Project Management", "Project management services", 3, "SERVICE", "HOUR", 95.00, 160.00, 130.00, 40.6),
            
            # Support Services
            ("SP001", "Premium Support", "24/7 premium technical support", 4, "SERVICE", "HOUR", 40.00, 120.00, 80.00, 66.7),
            ("SP002", "Maintenance Contract", "Annual maintenance and support", 4, "SERVICE", "EACH", 500.00, 1200.00, 900.00, 58.3),
            ("SP003", "On-Site Support", "On-site technical support services", 4, "SERVICE", "HOUR", 60.00, 150.00, 100.00, 60.0),
            ("SP004", "Remote Monitoring", "Remote system monitoring service", 4, "SERVICE", "EACH", 100.00, 300.00, 200.00, 66.7),
            
            # Training Services
            ("TR001", "Basic Training Course", "Fundamental software training", 5, "SERVICE", "HOUR", 45.00, 100.00, 75.00, 55.0),
            ("TR002", "Advanced Certification", "Advanced certification program", 5, "SERVICE", "HOUR", 60.00, 140.00, 100.00, 57.1),
            ("TR003", "Custom Training Program", "Tailored training for specific needs", 5, "SERVICE", "HOUR", 70.00, 150.00, 120.00, 53.3),
            ("TR004", "Online Training License", "Online training platform access", 5, "SERVICE", "EACH", 20.00, 80.00, 50.00, 75.0)
        ]
        
        cursor.executemany(
            """INSERT INTO products (product_code, name, description, category_id, product_type, 
               unit_of_measure, standard_cost, list_price, minimum_price, target_margin_pct) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            products
        )
        
        # Insert cost components for each product
        cost_components = []
        product_id = 1
        
        for product in products:
            product_code = product[0]
            standard_cost = product[6]
            
            if product[4] == "PRODUCT":  # Physical products
                # Material costs (60-70% of total cost)
                material_cost = standard_cost * random.uniform(0.60, 0.70)
                cost_components.append((product_id, "MATERIAL", "Raw Materials", material_cost, 
                                      (material_cost/standard_cost)*100, True, "2024-01-01", None, "Primary materials"))
                
                # Labor costs (20-25% of total cost)
                labor_cost = standard_cost * random.uniform(0.20, 0.25)
                cost_components.append((product_id, "LABOR", "Manufacturing Labor", labor_cost,
                                      (labor_cost/standard_cost)*100, True, "2024-01-01", None, "Direct labor"))
                
                # Overhead (10-15% of total cost)
                overhead_cost = standard_cost - material_cost - labor_cost
                cost_components.append((product_id, "OVERHEAD", "Manufacturing Overhead", overhead_cost,
                                      (overhead_cost/standard_cost)*100, False, "2024-01-01", None, "Factory overhead"))
            
            else:  # Services
                # Labor costs (70-80% of total cost for services)
                labor_cost = standard_cost * random.uniform(0.70, 0.80)
                cost_components.append((product_id, "LABOR", "Professional Labor", labor_cost,
                                      (labor_cost/standard_cost)*100, True, "2024-01-01", None, "Consultant/specialist time"))
                
                # Overhead (20-30% of total cost for services)
                overhead_cost = standard_cost - labor_cost
                cost_components.append((product_id, "OVERHEAD", "Service Overhead", overhead_cost,
                                      (overhead_cost/standard_cost)*100, False, "2024-01-01", None, "Administrative overhead"))
            
            product_id += 1
        
        cursor.executemany(
            """INSERT INTO cost_components (product_id, component_type, component_name, 
               cost_per_unit, percentage_of_total, is_variable, effective_date, end_date, notes) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            cost_components
        )
        
        # Generate sales transactions for the last 12 months
        base_date = date.today() - timedelta(days=365)
        transactions = []
        transaction_costs = []
        
        customers = [
            "Acme Corporation", "Beta Industries", "Gamma Solutions", "Delta Enterprises",
            "Epsilon Technologies", "Zeta Systems", "Eta Consulting", "Theta Manufacturing",
            "Iota Services", "Kappa Distribution", "Lambda Healthcare", "Mu Financial",
            "Nu Energy", "Xi Retail", "Omicron Logistics", "Pi Government", "Rho Education",
            "Sigma Aerospace", "Tau Automotive", "Upsilon Telecom"
        ]
        
        channels = ["DIRECT", "RETAIL", "WHOLESALE", "ONLINE", "PARTNER"]
        regions = ["North", "South", "East", "West", "Central"]
        sales_reps = ["Alice Johnson", "Bob Smith", "Carol Davis", "David Wilson", "Eve Brown"]
        
        transaction_counter = 1
        
        for product_id in range(1, 24):  # 23 products
            # Get product details
            cursor.execute("SELECT standard_cost, list_price, minimum_price, target_margin_pct FROM products WHERE id = ?", (product_id,))
            product_data = cursor.fetchone()
            standard_cost, list_price, min_price, target_margin = product_data
            
            # Generate 20-50 transactions per product over 12 months
            num_transactions = random.randint(20, 50)
            
            for _ in range(num_transactions):
                # Random transaction date in last 365 days
                transaction_date = base_date + timedelta(days=random.randint(0, 364))
                
                # Random pricing - sometimes below list, sometimes discounted
                price_factor = random.uniform(0.75, 1.1)
                unit_price = max(min_price, list_price * price_factor)
                
                # Random quantity
                if product_id <= 5:  # Hardware - lower quantities
                    quantity = random.randint(1, 20)
                elif product_id <= 10:  # Software - medium quantities
                    quantity = random.randint(5, 100)
                else:  # Services - hours or contracts
                    quantity = random.randint(10, 500)
                
                # Calculate revenue
                total_revenue = unit_price * quantity
                discount = total_revenue * random.uniform(0, 0.15)  # 0-15% discount
                net_revenue = total_revenue - discount
                
                # Calculate actual cost (varies from standard)
                cost_variance = random.uniform(0.85, 1.15)  # ±15% from standard
                actual_cost_per_unit = standard_cost * cost_variance
                total_cost = actual_cost_per_unit * quantity
                
                # Calculate margin
                gross_profit = net_revenue - total_cost
                gross_margin_pct = (gross_profit / net_revenue * 100) if net_revenue > 0 else 0
                
                # Create transaction record
                transactions.append((
                    f"TXN{transaction_counter:06d}",
                    product_id,
                    transaction_date.strftime('%Y-%m-%d'),
                    random.choice(customers),
                    random.choice(sales_reps),
                    random.choice(channels),
                    random.choice(regions),
                    quantity,
                    unit_price,
                    total_revenue,
                    discount,
                    net_revenue,
                    actual_cost_per_unit,
                    total_cost,
                    gross_profit,
                    gross_margin_pct
                ))
                
                # Create corresponding cost records
                cursor.execute("SELECT id, cost_per_unit FROM cost_components WHERE product_id = ?", (product_id,))
                cost_comps = cursor.fetchall()
                
                for cost_comp_id, base_cost in cost_comps:
                    actual_comp_cost = base_cost * cost_variance
                    total_comp_cost = actual_comp_cost * quantity
                    
                    transaction_costs.append((
                        transaction_counter,
                        cost_comp_id,
                        actual_comp_cost,
                        total_comp_cost,
                        transaction_date.strftime('%Y-%m-%d')
                    ))
                
                transaction_counter += 1
        
        cursor.executemany(
            """INSERT INTO sales_transactions 
               (transaction_number, product_id, transaction_date, customer_name, sales_rep, 
                channel, region, quantity, unit_price, total_revenue, discount_amount, 
                net_revenue, actual_cost_per_unit, total_cost, gross_profit, gross_margin_pct) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            transactions
        )
        
        cursor.executemany(
            """INSERT INTO transaction_costs 
               (transaction_id, cost_component_id, actual_cost_per_unit, total_cost, cost_date) 
               VALUES (?, ?, ?, ?, ?)""",
            transaction_costs
        )
        
        # Generate some pricing scenarios
        scenarios = []
        scenario_counter = 1
        
        for product_id in range(1, 11):  # First 10 products
            cursor.execute("SELECT list_price, standard_cost FROM products WHERE id = ?", (product_id,))
            current_price, current_cost = cursor.fetchone()
            current_margin = ((current_price - current_cost) / current_price) * 100
            
            # Price increase scenario
            new_price = current_price * 1.1  # 10% increase
            new_margin = ((new_price - current_cost) / new_price) * 100
            
            scenarios.append((
                f"Price Increase Scenario {scenario_counter}",
                product_id,
                "PRICE_CHANGE",
                current_price,
                new_price,
                current_cost,
                current_cost,
                100,  # current volume assumption
                90,   # expected volume decrease due to price increase
                current_margin,
                new_margin,
                "Analyze impact of 10% price increase with expected 10% volume decrease",
                date.today().strftime('%Y-%m-%d'),
                "Pricing Team"
            ))
            scenario_counter += 1
            
            # Cost reduction scenario
            new_cost = current_cost * 0.9  # 10% cost reduction
            new_margin_cost = ((current_price - new_cost) / current_price) * 100
            
            scenarios.append((
                f"Cost Reduction Scenario {scenario_counter}",
                product_id,
                "COST_CHANGE",
                current_price,
                current_price,
                current_cost,
                new_cost,
                100,
                100,
                current_margin,
                new_margin_cost,
                "Analyze impact of 10% cost reduction through process improvements",
                date.today().strftime('%Y-%m-%d'),
                "Operations Team"
            ))
            scenario_counter += 1
        
        cursor.executemany(
            """INSERT INTO pricing_scenarios 
               (scenario_name, product_id, scenario_type, current_price, scenario_price,
                current_cost, scenario_cost, current_volume, scenario_volume,
                current_margin_pct, scenario_margin_pct, impact_analysis,
                created_date, created_by) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            scenarios
        )
        
        conn.commit()
    
    def get_product_margins(self, product_ids: Optional[List[int]] = None, 
                           include_inactive: bool = False) -> List[Dict[str, Any]]:
        """Get margin analysis for products."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            base_query = "SELECT * FROM v_product_margins"
            conditions = []
            params = []
            
            if product_ids:
                placeholders = ','.join('?' for _ in product_ids)
                conditions.append(f"id IN ({placeholders})")
                params.extend(product_ids)
            
            if conditions:
                query = f"{base_query} WHERE {' AND '.join(conditions)}"
            else:
                query = base_query
            
            query += " ORDER BY actual_margin_pct DESC"
            
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_category_performance(self, category_ids: Optional[List[int]] = None) -> List[Dict[str, Any]]:
        """Get margin performance by category."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if category_ids:
                placeholders = ','.join('?' for _ in category_ids)
                query = f"SELECT * FROM v_category_performance WHERE id IN ({placeholders}) ORDER BY actual_margin_pct DESC"
                cursor.execute(query, category_ids)
            else:
                query = "SELECT * FROM v_category_performance ORDER BY actual_margin_pct DESC"
                cursor.execute(query)
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_sales_transactions(self, start_date: Optional[str] = None, end_date: Optional[str] = None,
                             product_ids: Optional[List[int]] = None, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get sales transaction details."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            base_query = "SELECT * FROM v_sales_summary"
            conditions = []
            params = []
            
            if start_date:
                conditions.append("transaction_date >= ?")
                params.append(start_date)
            
            if end_date:
                conditions.append("transaction_date <= ?")
                params.append(end_date)
            
            if product_ids:
                # Need to get product IDs from the view
                placeholders = ','.join('?' for _ in product_ids)
                conditions.append(f"id IN (SELECT id FROM products WHERE id IN ({placeholders}))")
                params.extend(product_ids)
            
            if conditions:
                query = f"{base_query} WHERE {' AND '.join(conditions)}"
            else:
                query = base_query
            
            if limit:
                query += f" LIMIT {limit}"
            
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_margin_trends(self, product_id: Optional[int] = None, category_id: Optional[int] = None,
                         days_back: int = 90) -> List[Dict[str, Any]]:
        """Get margin trend data."""
        cutoff_date = (date.today() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get aggregated transaction data for trends
            base_query = """
                SELECT 
                    DATE(st.transaction_date) as trend_date,
                    st.product_id,
                    p.category_id,
                    SUM(st.net_revenue) as revenue,
                    SUM(st.total_cost) as cost,
                    SUM(st.gross_profit) as gross_profit,
                    (SUM(st.gross_profit) / SUM(st.net_revenue)) * 100 as margin_pct,
                    SUM(st.quantity) as units_sold
                FROM sales_transactions st
                JOIN products p ON st.product_id = p.id
                WHERE st.transaction_date >= ?
            """
            
            params = [cutoff_date]
            
            if product_id:
                base_query += " AND st.product_id = ?"
                params.append(product_id)
            
            if category_id:
                base_query += " AND p.category_id = ?"
                params.append(category_id)
            
            base_query += " GROUP BY DATE(st.transaction_date), st.product_id, p.category_id"
            base_query += " ORDER BY trend_date DESC"
            
            cursor.execute(base_query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_pricing_scenarios(self, product_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get pricing scenario analysis."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if product_id:
                query = """
                    SELECT ps.*, p.name as product_name, p.product_code
                    FROM pricing_scenarios ps
                    JOIN products p ON ps.product_id = p.id
                    WHERE ps.product_id = ?
                    ORDER BY ps.created_date DESC
                """
                cursor.execute(query, (product_id,))
            else:
                query = """
                    SELECT ps.*, p.name as product_name, p.product_code
                    FROM pricing_scenarios ps
                    JOIN products p ON ps.product_id = p.id
                    ORDER BY ps.created_date DESC
                """
                cursor.execute(query)
            
            return [dict(row) for row in cursor.fetchall()]
    
    def save_margin_analysis(self, analysis_data: Dict[str, Any]) -> int:
        """Save margin analysis results."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO margin_analysis 
                (analysis_date, analysis_type, analysis_period_start, analysis_period_end,
                 product_id, category_id, customer_name, channel, region,
                 total_revenue, total_cost, gross_profit, gross_margin_pct,
                 units_sold, avg_selling_price, avg_cost_per_unit, margin_variance_pct)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                analysis_data["analysis_date"],
                analysis_data["analysis_type"],
                analysis_data.get("period_start"),
                analysis_data.get("period_end"),
                analysis_data.get("product_id"),
                analysis_data.get("category_id"),
                analysis_data.get("customer_name"),
                analysis_data.get("channel"),
                analysis_data.get("region"),
                analysis_data["total_revenue"],
                analysis_data["total_cost"],
                analysis_data["gross_profit"],
                analysis_data["gross_margin_pct"],
                analysis_data.get("units_sold"),
                analysis_data.get("avg_selling_price"),
                analysis_data.get("avg_cost_per_unit"),
                analysis_data.get("margin_variance_pct")
            ))
            
            conn.commit()
            return cursor.lastrowid