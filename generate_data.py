"""Generate the simulated Coffee Point dataset used by the app and notebook.

Creates data/Coffee_Point_Data.xlsx with three sheets: Orders (100 orders over
100 days), Inventory (15 products) and Customers (20 customers). The random seed
is fixed, so the output is the same every run.
"""

from pathlib import Path

import numpy as np
import pandas as pd

# Simulate order history
np.random.seed(42)
order_data = {
    "Order_ID": np.arange(1, 101),
    "Order_Date": pd.date_range(start="2024-9-30", periods=100, freq="D"),
    "Customer_ID": np.random.randint(1, 21, 100),
    "Product_ID": np.random.randint(1, 16, 100),
    "Quantity": np.random.randint(1, 10, 100),
    "Price": np.random.uniform(5, 50, 100),
}
orders = pd.DataFrame(order_data)

# Simulate inventory data
inventory_data = {
    "Product_ID": np.arange(1, 16),
    "Product_Name": [f"Product_{i}" for i in range(1, 16)],
    "Category": np.random.choice(["Coffee", "Tea", "Cakes"], 15),
    "Stock": np.random.randint(10, 100, 15),
}
inventory = pd.DataFrame(inventory_data)

# Simulate customer data
customer_data = {
    "Customer_ID": np.arange(1, 21),
    "Last_Purchase_Date": pd.date_range(start="2024-9-30", periods=20, freq="15D"),
    "Total_Spent": np.random.uniform(100, 1000, 20),
}
customers = pd.DataFrame(customer_data)

# Save to an Excel file with multiple sheets
file_path = Path(__file__).parent / "data" / "Coffee_Point_Data.xlsx"
with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
    orders.to_excel(writer, sheet_name='Orders', index=False)
    inventory.to_excel(writer, sheet_name='Inventory', index=False)
    customers.to_excel(writer, sheet_name='Customers', index=False)

print(f"Data has been saved to {file_path}.")
