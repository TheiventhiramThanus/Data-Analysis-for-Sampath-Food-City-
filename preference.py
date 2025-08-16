import pandas as pd
import matplotlib.pyplot as plt
import logging
from datetime import datetime
from data_loader import ExcelDataLoader

# Clean Coding: Configure logging for consistent error handling
logging.basicConfig(level=logging.INFO)

# OOP: Encapsulation - Encapsulate product preference analysis logic
class ProductPreferenceAnalysis:
    def __init__(self, data_loader):
        self.data_loader = data_loader

    # Clean Coding: Meaningful Names - Descriptive method name
    def analyze(self, branch, month):
        """Analyze product preferences for a branch in a specific month."""
        # Data Structure: DataFrame - Load and filter sales data
        target_date = pd.to_datetime(month)
        start_date = target_date.replace(day=1)
        end_date = (start_date + pd.offsets.MonthEnd(0))

        # Get sales data for the branch
        sales_df = self.data_loader.get_sales_data(branch)
        if sales_df.empty:
            logging.info(f"No data found for branch: {branch}")
            return

        # Filter by month
        sales_df = sales_df[(sales_df['Date'] >= start_date) & (sales_df['Date'] <= end_date)]

        # Group by product and sum quantities
        product_sales = sales_df.groupby('Product')['Quantity'].sum().reset_index()

        # Format table with borders and white text
        table = ["\033[37m"]  # Set white text
        table += ["+" + "-" * 17 + "+" + "-" * 12 + "+"]
        table += [f"| {'Product':^15} | {'Quantity Sold':^10} |"]
        table += ["+" + "-" * 17 + "+" + "-" * 12 + "+"]
        for _, row in product_sales.iterrows():
            table += [f"| {row['Product'][:15]:<15} | {row['Quantity']:^10} |"]
        table += ["+" + "-" * 17 + "+" + "-" * 12 + "+"]
        table += ["\033[0m"]  # Reset text color
        table_output = "\n".join(table)
        logging.info(f"\nProduct Preferences for {branch} in {month}")
        print(f"\033[37m\nProduct Preferences for {branch} in {month}\033[0m")
        print(table_output)

        # Clean Coding: Modularity - Separate visualization logic
        plt.figure(figsize=(12, 6))
        plt.bar(product_sales['Product'], product_sales['Quantity'], color='lightgreen')
        plt.xlabel('Product')
        plt.ylabel('Quantity Sold')
        plt.title(f'Product Preferences for {branch} in {month}')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.show()