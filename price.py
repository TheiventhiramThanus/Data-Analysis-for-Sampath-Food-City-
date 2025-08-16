import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from data_loader import ExcelDataLoader

# OOP: Encapsulation - Encapsulate product sales analysis logic
class ProductSalesAnalysis:
    def __init__(self, data_loader):
        self.data_loader = data_loader

    # Clean Coding: Meaningful Names - Descriptive method name
    def analyze(self, product, start_month, end_month):
        """Analyze average price for a product over a date range."""
        # Data Structure: DataFrame - Load and filter product data
        start_date = pd.to_datetime(start_month)
        end_date = pd.to_datetime(end_month)

        # Get product data
        product_df = self.data_loader.get_product_data()
        product_df = product_df[product_df['Product'] == product]
        if product_df.empty:
            print(f"\033[37mNo data found for product: {product}\033[0m")
            return

        # Filter by date range
        product_df = product_df[(product_df['Date'] >= start_date) & (product_df['Date'] <= end_date)]

        # Group by month and calculate average price
        product_df['Month'] = product_df['Date'].dt.to_period('M')
        avg_prices = product_df.groupby('Month')['Unit Price (LKR)'].mean().reset_index()
        avg_prices['Month'] = avg_prices['Month'].astype(str)

        # Format table with borders and white text
        table = ["\033[37m"]  # Set white text
        table += ["+" + "-" * 12 + "+" + "-" * 15 + "+"]
        table += [f"| {'Month':^10} | {'Avg Price (LKR)':^13} |"]
        table += ["+" + "-" * 12 + "+" + "-" * 15 + "+"]
        for _, row in avg_prices.iterrows():
            table += [f"| {row['Month']:^10} | {row['Unit Price (LKR)']:^13.2f} |"]
        table += ["+" + "-" * 12 + "+" + "-" * 15 + "+"]
        table += ["\033[0m"]  # Reset text color
        table_output = "\n".join(table)
        print(f"\033[37m\nAverage Price for {product} ({start_month} to {end_month})\033[0m")
        print(table_output)

        # Clean Coding: Modularity - Separate visualization logic
        plt.figure(figsize=(10, 6))
        plt.plot(avg_prices['Month'], avg_prices['Unit Price (LKR)'], color='coral', marker='o')
        plt.xlabel('Month')
        plt.ylabel('Average Price (LKR)')
        plt.title(f'Average Price of {product} Across Branches')
        plt.xticks(rotation=45)
        plt.grid(True)
        plt.tight_layout()
        plt.show()

if __name__ == "__main__":
    # Data Structure: Path - Load Excel file
    loader = ExcelDataLoader("food_city.xlsx")
    analysis = ProductSalesAnalysis(loader)
    analysis.analyze("Sugar", "2024-05", "2024-08")