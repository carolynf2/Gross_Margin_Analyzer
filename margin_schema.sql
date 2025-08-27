-- Gross Margin Analyzer Database Schema

-- Table to store product categories
CREATE TABLE product_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    parent_category_id INTEGER,
    margin_target DECIMAL(5,2), -- Target margin percentage for this category
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT 1,
    FOREIGN KEY (parent_category_id) REFERENCES product_categories(id)
);

-- Table to store products and services
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    category_id INTEGER NOT NULL,
    product_type VARCHAR(20) NOT NULL, -- 'PRODUCT', 'SERVICE'
    unit_of_measure VARCHAR(20) DEFAULT 'EACH', -- 'EACH', 'HOUR', 'LB', 'KG', etc.
    standard_cost DECIMAL(15,4), -- Standard/budgeted cost per unit
    list_price DECIMAL(15,2), -- Standard selling price
    minimum_price DECIMAL(15,2), -- Minimum allowable selling price
    target_margin_pct DECIMAL(5,2), -- Target gross margin percentage
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES product_categories(id)
);

-- Table to store cost components (materials, labor, overhead)
CREATE TABLE cost_components (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    component_type VARCHAR(20) NOT NULL, -- 'MATERIAL', 'LABOR', 'OVERHEAD', 'OTHER'
    component_name VARCHAR(100) NOT NULL,
    cost_per_unit DECIMAL(15,4) NOT NULL,
    percentage_of_total DECIMAL(5,2), -- What % of total cost this represents
    is_variable BOOLEAN DEFAULT 1, -- Variable vs fixed cost
    effective_date DATE NOT NULL,
    end_date DATE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Table to store sales transactions
CREATE TABLE sales_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_number VARCHAR(50) UNIQUE NOT NULL,
    product_id INTEGER NOT NULL,
    transaction_date DATE NOT NULL,
    customer_id INTEGER,
    customer_name VARCHAR(200),
    sales_rep VARCHAR(100),
    channel VARCHAR(50), -- 'DIRECT', 'RETAIL', 'WHOLESALE', 'ONLINE', etc.
    region VARCHAR(50),
    quantity DECIMAL(15,4) NOT NULL,
    unit_price DECIMAL(15,4) NOT NULL,
    total_revenue DECIMAL(15,2) NOT NULL,
    discount_amount DECIMAL(15,2) DEFAULT 0.00,
    net_revenue DECIMAL(15,2) NOT NULL,
    actual_cost_per_unit DECIMAL(15,4), -- Actual cost at time of sale
    total_cost DECIMAL(15,2), -- Total cost for this transaction
    gross_profit DECIMAL(15,2), -- Revenue - Cost
    gross_margin_pct DECIMAL(8,4), -- (Gross Profit / Revenue) * 100
    currency VARCHAR(3) DEFAULT 'USD',
    exchange_rate DECIMAL(10,6) DEFAULT 1.000000,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Table to store actual costs by transaction (for accuracy)
CREATE TABLE transaction_costs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id INTEGER NOT NULL,
    cost_component_id INTEGER NOT NULL,
    actual_cost_per_unit DECIMAL(15,4) NOT NULL,
    total_cost DECIMAL(15,2) NOT NULL,
    cost_date DATE NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (transaction_id) REFERENCES sales_transactions(id),
    FOREIGN KEY (cost_component_id) REFERENCES cost_components(id)
);

-- Table to store margin analysis results
CREATE TABLE margin_analysis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_date DATE NOT NULL,
    analysis_type VARCHAR(20) NOT NULL, -- 'PRODUCT', 'CATEGORY', 'PERIOD', 'CUSTOMER'
    analysis_period_start DATE,
    analysis_period_end DATE,
    product_id INTEGER,
    category_id INTEGER,
    customer_name VARCHAR(200),
    channel VARCHAR(50),
    region VARCHAR(50),
    total_revenue DECIMAL(15,2) NOT NULL,
    total_cost DECIMAL(15,2) NOT NULL,
    gross_profit DECIMAL(15,2) NOT NULL,
    gross_margin_pct DECIMAL(8,4) NOT NULL,
    units_sold DECIMAL(15,4),
    avg_selling_price DECIMAL(15,4),
    avg_cost_per_unit DECIMAL(15,4),
    margin_variance_pct DECIMAL(8,4), -- Actual vs target margin
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id),
    FOREIGN KEY (category_id) REFERENCES product_categories(id)
);

-- Table to store margin trends and comparisons
CREATE TABLE margin_trends (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trend_date DATE NOT NULL,
    product_id INTEGER,
    category_id INTEGER,
    period_type VARCHAR(20) NOT NULL, -- 'DAILY', 'WEEKLY', 'MONTHLY', 'QUARTERLY'
    revenue DECIMAL(15,2) NOT NULL,
    cost DECIMAL(15,2) NOT NULL,
    gross_profit DECIMAL(15,2) NOT NULL,
    margin_pct DECIMAL(8,4) NOT NULL,
    units_sold DECIMAL(15,4),
    trend_direction VARCHAR(20), -- 'IMPROVING', 'DECLINING', 'STABLE'
    variance_from_target DECIMAL(8,4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id),
    FOREIGN KEY (category_id) REFERENCES product_categories(id)
);

-- Table to store pricing scenarios and what-if analysis
CREATE TABLE pricing_scenarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scenario_name VARCHAR(100) NOT NULL,
    product_id INTEGER NOT NULL,
    scenario_type VARCHAR(20) NOT NULL, -- 'PRICE_CHANGE', 'COST_CHANGE', 'VOLUME_CHANGE'
    current_price DECIMAL(15,4),
    scenario_price DECIMAL(15,4),
    current_cost DECIMAL(15,4),
    scenario_cost DECIMAL(15,4),
    current_volume DECIMAL(15,4),
    scenario_volume DECIMAL(15,4),
    current_margin_pct DECIMAL(8,4),
    scenario_margin_pct DECIMAL(8,4),
    impact_analysis TEXT,
    created_date DATE NOT NULL,
    created_by VARCHAR(100),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Indexes for performance optimization
CREATE INDEX idx_sales_transactions_product ON sales_transactions(product_id);
CREATE INDEX idx_sales_transactions_date ON sales_transactions(transaction_date);
CREATE INDEX idx_sales_transactions_customer ON sales_transactions(customer_name);
CREATE INDEX idx_sales_transactions_channel ON sales_transactions(channel);
CREATE INDEX idx_cost_components_product ON cost_components(product_id);
CREATE INDEX idx_cost_components_effective_date ON cost_components(effective_date);
CREATE INDEX idx_transaction_costs_transaction ON transaction_costs(transaction_id);
CREATE INDEX idx_margin_analysis_date ON margin_analysis(analysis_date);
CREATE INDEX idx_margin_analysis_product ON margin_analysis(product_id);
CREATE INDEX idx_margin_analysis_category ON margin_analysis(category_id);
CREATE INDEX idx_margin_trends_date ON margin_trends(trend_date);
CREATE INDEX idx_products_category ON products(category_id);

-- Insert default product categories
INSERT INTO product_categories (category_code, name, description, margin_target) VALUES
('HARDWARE', 'Hardware Products', 'Physical hardware and equipment', 35.0),
('SOFTWARE', 'Software Products', 'Software licenses and applications', 75.0),
('SERVICES', 'Professional Services', 'Consulting and professional services', 60.0),
('SUPPORT', 'Support Services', 'Technical support and maintenance', 65.0),
('TRAINING', 'Training Services', 'Education and training programs', 70.0);

-- Create views for common queries
CREATE VIEW v_product_margins AS
SELECT 
    p.id,
    p.product_code,
    p.name as product_name,
    pc.name as category_name,
    p.product_type,
    p.list_price,
    p.standard_cost,
    p.target_margin_pct,
    CASE 
        WHEN p.list_price > 0 THEN ((p.list_price - p.standard_cost) / p.list_price) * 100
        ELSE 0
    END as standard_margin_pct,
    COUNT(st.id) as sales_count,
    SUM(st.net_revenue) as total_revenue,
    SUM(st.total_cost) as total_cost,
    SUM(st.gross_profit) as total_profit,
    CASE 
        WHEN SUM(st.net_revenue) > 0 THEN (SUM(st.gross_profit) / SUM(st.net_revenue)) * 100
        ELSE 0
    END as actual_margin_pct,
    AVG(st.unit_price) as avg_selling_price,
    AVG(st.actual_cost_per_unit) as avg_actual_cost
FROM products p
JOIN product_categories pc ON p.category_id = pc.id
LEFT JOIN sales_transactions st ON p.id = st.product_id
WHERE p.is_active = 1
GROUP BY p.id, p.product_code, p.name, pc.name, p.product_type, 
         p.list_price, p.standard_cost, p.target_margin_pct;

CREATE VIEW v_category_performance AS
SELECT 
    pc.id,
    pc.category_code,
    pc.name as category_name,
    pc.margin_target,
    COUNT(DISTINCT p.id) as product_count,
    COUNT(st.id) as transaction_count,
    SUM(st.net_revenue) as total_revenue,
    SUM(st.total_cost) as total_cost,
    SUM(st.gross_profit) as total_profit,
    CASE 
        WHEN SUM(st.net_revenue) > 0 THEN (SUM(st.gross_profit) / SUM(st.net_revenue)) * 100
        ELSE 0
    END as actual_margin_pct,
    SUM(st.quantity) as total_units_sold,
    AVG(st.unit_price) as avg_selling_price,
    AVG(st.actual_cost_per_unit) as avg_cost_per_unit
FROM product_categories pc
LEFT JOIN products p ON pc.id = p.category_id AND p.is_active = 1
LEFT JOIN sales_transactions st ON p.id = st.product_id
GROUP BY pc.id, pc.category_code, pc.name, pc.margin_target;

CREATE VIEW v_sales_summary AS
SELECT 
    st.id,
    st.transaction_number,
    st.transaction_date,
    p.product_code,
    p.name as product_name,
    pc.name as category_name,
    st.customer_name,
    st.channel,
    st.region,
    st.quantity,
    st.unit_price,
    st.net_revenue,
    st.total_cost,
    st.gross_profit,
    st.gross_margin_pct,
    p.target_margin_pct,
    st.gross_margin_pct - p.target_margin_pct as margin_variance,
    CASE 
        WHEN st.gross_margin_pct >= p.target_margin_pct THEN 'ON_TARGET'
        WHEN st.gross_margin_pct >= p.target_margin_pct * 0.9 THEN 'BELOW_TARGET'
        ELSE 'POOR'
    END as margin_performance
FROM sales_transactions st
JOIN products p ON st.product_id = p.id
JOIN product_categories pc ON p.category_id = pc.id
ORDER BY st.transaction_date DESC;