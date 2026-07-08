import pandas as pd
import numpy as np

# 1. Sales Data
np.random.seed(42)
n_sales = 1000
sales_df = pd.DataFrame({
    'date': pd.date_range(start='2023-01-01', periods=n_sales),
    'product_category': np.random.choice(['Electronics', 'Clothing', 'Home', 'Beauty'], n_sales),
    'region': np.random.choice(['North', 'South', 'East', 'West'], n_sales),
    'price': np.random.uniform(10.0, 500.0, n_sales).round(2),
    'units_sold': np.random.randint(1, 20, n_sales),
    'discount': np.random.uniform(0, 0.3, n_sales).round(2),
})
sales_df['total_revenue'] = (sales_df['price'] * sales_df['units_sold'] * (1 - sales_df['discount'])).round(2)

# Introduce some missing values and outliers for cleaning demo
sales_df.loc[10:20, 'price'] = np.nan
sales_df.loc[50:60, 'product_category'] = np.nan
sales_df.loc[100, 'total_revenue'] = 999999.99 # outlier

sales_df.to_csv('sample_sales_data.csv', index=False)

# 2. Churn Data
n_churn = 1500
churn_df = pd.DataFrame({
    'customer_id': range(1, n_churn + 1),
    'age': np.random.randint(18, 70, n_churn),
    'tenure_months': np.random.randint(1, 72, n_churn),
    'monthly_charges': np.random.uniform(20.0, 120.0, n_churn).round(2),
    'contract_type': np.random.choice(['Month-to-month', 'One year', 'Two year'], n_churn),
    'support_calls': np.random.randint(0, 10, n_churn),
})

# Churn logic based on features
prob = (
    (churn_df['contract_type'] == 'Month-to-month') * 0.4 + 
    (churn_df['support_calls'] > 5) * 0.3 + 
    (churn_df['monthly_charges'] > 80) * 0.2
)
churn_df['churn'] = (np.random.rand(n_churn) < prob).astype(int)

churn_df.to_csv('sample_churn_data.csv', index=False)

print("Generated sample datasets.")
