import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from data_loader import DataLoaderBase
import logging
from monthly import AnalysisBase

# Clean Coding: Configure logging for consistent error handling
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# OOP: Inheritance - SalesDistributionPercentage inherits from AnalysisBase
class SalesDistributionPercentage(AnalysisBase):
    """Class to perform sales distribution percentage analysis."""
    # SOLID: Single Responsibility Principle - Handle sales distribution analysis
    # Clean Coding: Meaningful Names - Descriptive method name and docstring
    def analyze(self, branch: str, start_month: str, end_month: str) -> pd.DataFrame:
        """Analyze sales distribution percentage for a branch over a date range."""
        # Data Structure: Dictionary - Store month data
        start_date = pd.to_datetime(start_month)
        end_date = pd.to_datetime(end_month)
        current_date = datetime.now()  # Current date: July 26, 2025, 10:50 AM +0530

        # Validate date range against current date
        if start_date > current_date or end_date > current_date.replace(day=1):
            logging.error(f"Date range cannot exceed current month: {current_date.strftime('%Y-%m')}")
            return pd.DataFrame()
        if start_date > end_date:
            logging.error(f"Invalid date range: {start_month} to {end_month}")
            return pd.DataFrame()

        # Determine latest complete month
        latest_complete_month = pd.Timestamp(current_date).replace(day=1, hour=0, minute=0, second=0, microsecond=0).to_period('M') - pd.tseries.offsets.MonthEnd(1)
        end_date = min(end_date, latest_complete_month.to_timestamp().replace(day=1))

        # Data Structure: DataFrame - Load and filter stock and sales data
        stock_df = self.data_loader.get_stock_data().copy()
        sales_df = self.data_loader.get_sales_data(branch).copy()
        if stock_df.empty or sales_df.empty:
            logging.info(f"No data found for branch: {branch}")
            return pd.DataFrame()

        # Convert dates to monthly periods for consistent filtering
        stock_df['Month'] = stock_df['Month'].dt.to_period('M')
        sales_df['Month'] = sales_df['Date'].dt.to_period('M')
        start_period = start_date.to_period('M')
        end_period = end_date.to_period('M')

        stock_df = stock_df[(stock_df['Branch'] == branch) & (stock_df['Month'] >= start_period) & (stock_df['Month'] <= end_period)]
        sales_df = sales_df[(sales_df['Branch'] == branch) & (sales_df['Month'] >= start_period) & (sales_df['Month'] <= end_period)]

        if stock_df.empty or sales_df.empty:
            logging.info(f"No relevant data for {branch} in the given date range")
            return pd.DataFrame()

        sales_by_product = sales_df.groupby(['Product', 'Branch'])['Quantity'].sum().reset_index()
        sales_by_product = sales_by_product.rename(columns={'Quantity': 'Sales Quantity'})
        stock_by_product = stock_df.groupby(['Product', 'Branch'])['StockQuantity'].sum().reset_index()
        stock_by_product = stock_by_product.rename(columns={'StockQuantity': 'Stock Quantity'})

        merged_df = pd.merge(sales_by_product, stock_by_product, on=['Product', 'Branch'], how='inner')
        merged_df['Percentages'] = (merged_df['Sales Quantity'] / merged_df['Stock Quantity']) * 100

        result_df = merged_df[['Product', 'Stock Quantity', 'Sales Quantity', 'Percentages']]
        result_df = result_df.rename(columns={'Product': 'Products'})

        # Format table with borders and white text
        table = ["\033[37m"]  # Set white text
        table += ["+" + "-" * 17 + "+" + "-" * 12 + "+" + "-" * 12 + "+" + "-" * 12 + "+"]
        table += [f"| {'Products':^15} | {'Stock Qty':^10} | {'Sales Qty':^10} | {'% of Stock':^10} |"]
        table += ["+" + "-" * 17 + "+" + "-" * 12 + "+" + "-" * 12 + "+" + "-" * 12 + "+"]
        for _, row in result_df.iterrows():
            table += [f"| {row['Products'][:15]:<15} | {row['Stock Quantity']:^10.0f} | {row['Sales Quantity']:^10.0f} | {row['Percentages']:^10.2f} |"]
        table += ["+" + "-" * 17 + "+" + "-" * 12 + "+" + "-" * 12 + "+" + "-" * 12 + "+"]
        table += ["\033[0m"]  # Reset text color
        table_output = "\n".join(table)
        logging.info(f"\nSales Distribution Percentage for {branch} ({start_month} to {end_date.strftime('%Y-%m')})")
        print(table_output)

        # Clean Coding: Modularity - Separate visualization logic
        self.visualize(result_df, branch, start_month, end_date.strftime('%Y-%m'))
        return result_df

    # SOLID: Single Responsibility Principle - Handle visualization separately
    # Clean Coding: Meaningful Names - Descriptive method name
    def visualize(self, data: pd.DataFrame, branch: str, start_month: str, end_month: str):
        """Visualize sales distribution percentage data."""
        if data.empty:
            return

        plt.figure(figsize=(12, 6))
        bars = plt.bar(data['Products'], data['Percentages'], color='blue')
        for bar in bars:
            yval = bar.get_height()
            plt.text(bar.get_x() + bar.get_width() / 2, yval + 1, f'{yval:.2f}%',
                    ha='center', va='bottom', fontsize=10)
        plt.xlabel('Products')
        plt.ylabel('Sales as % of Stock')
        plt.title(f'Sales Distribution Percentage for {branch} ({start_month} to {end_month})')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.show()