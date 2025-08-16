import pandas as pd
import matplotlib.pyplot as plt
from abc import ABC, abstractmethod
from datetime import datetime
from data_loader import DataLoaderBase
import logging

# Clean Coding: Configure logging for consistent error handling and debugging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# OOP: Abstraction - Abstract base class for analysis modules
class AnalysisBase(ABC):
    """Abstract base class for analysis modules."""
    def __init__(self, data_loader: DataLoaderBase):
        self.data_loader = data_loader

    @abstractmethod
    def analyze(self, *args, **kwargs):
        pass

    @abstractmethod
    def visualize(self, data: pd.DataFrame, *args, **kwargs):
        pass

# OOP: Inheritance - MonthlySalesAnalysis inherits from AnalysisBase
class MonthlySalesAnalysis(AnalysisBase):
    """Class to perform monthly sales analysis."""
    # SOLID: Single Responsibility Principle - Handle monthly sales analysis
    def analyze(self, branch: str, start_month: str, end_month: str) -> pd.DataFrame:
        """Analyze monthly sales for a branch over a date range."""
        # Data Structure: DataFrame - Load and filter sales data
        start_date = pd.to_datetime(start_month)
        end_date = pd.to_datetime(end_month)
        current_date = datetime.now()  # Current date: July 26, 2025, 10:39 AM +0530

        # Validate date range against current date
        if start_date > current_date or end_date > current_date.replace(day=1):
            logging.error(f"Date range cannot exceed current month: {current_date.strftime('%Y-%m')}")
            return pd.DataFrame()
        if start_date > end_date:
            logging.error(f"Invalid date range: {start_month} to {end_month}")
            return pd.DataFrame()

        # Load sales data from Excel
        sales_df = self.data_loader.get_sales_data(branch).copy()
        if sales_df.empty:
            logging.info(f"No data found for branch: {branch}")
            return pd.DataFrame()

        # Filter by available dates and branch
        sales_df = sales_df[(sales_df['Date'] >= start_date) &
                            (sales_df['Date'] <= end_date) &
                            (sales_df['Branch'] == branch)]

        if sales_df.empty:
            logging.info(f"No sales data for {branch} in the given date range")
            return pd.DataFrame()

        # Aggregate monthly sales
        sales_df['Month'] = sales_df['Date'].dt.to_period('M')
        monthly_sales = sales_df.groupby('Month')['Amount'].sum().reset_index()
        monthly_sales['Month'] = monthly_sales['Month'].astype(str)

        # Debug: Log raw data to identify issues
        logging.info(f"Raw monthly sales data: {monthly_sales.to_string(index=False)}")

        # Determine the latest complete month
        latest_complete_month = str(
            pd.Timestamp(current_date).replace(day=1, hour=0, minute=0, second=0, microsecond=0).to_period('M') - pd.tseries.offsets.MonthEnd(1))
        logging.info(f"Latest complete month: {latest_complete_month}")

        # Filter out incomplete months (e.g., July 2025 is incomplete)
        monthly_sales = monthly_sales[monthly_sales['Month'] <= latest_complete_month]

        # Validate last month data completeness
        if not monthly_sales.empty:
            last_month = monthly_sales['Month'].iloc[-1]
            last_month_data = sales_df[sales_df['Date'].dt.to_period('M') == pd.to_datetime(last_month).to_period('M')]
            days_in_last_month = (last_month_data['Date'].max() - last_month_data['Date'].min()).days + 1
            expected_days = pd.Period(last_month).days_in_month
            logging.info(f"Last month {last_month}: {days_in_last_month} days out of {expected_days} expected")
            if days_in_last_month < expected_days * 0.9:  # Threshold of 90% data
                logging.warning(f"Last month {last_month} is incomplete (only {days_in_last_month} days), excluding")
                monthly_sales = monthly_sales[:-1]

        # Format table with borders and white text
        table = ["\033[37m"]  # Set white text
        table += ["+" + "-" * 12 + "+" + "-" * 15 + "+"]
        table += [f"| {'Month':^10} | {'Total Sales (LKR)':^13} |"]
        table += ["+" + "-" * 12 + "+" + "-" * 15 + "+"]
        for _, row in monthly_sales.iterrows():
            table += [f"| {row['Month']:^10} | {row['Amount']:^13.2f} |"]
        table += ["+" + "-" * 12 + "+" + "-" * 15 + "+"]
        table += ["\033[0m"]  # Reset text color
        table_output = "\n".join(table)
        logging.info(f"\nMonthly Sales for {branch} ({start_month} to {end_date.strftime('%Y-%m')})")
        print(table_output)

        # Clean Coding: Modularity - Separate visualization logic
        self.visualize(monthly_sales, branch, start_month, end_date.strftime('%Y-%m'))
        return monthly_sales

    # SOLID: Single Responsibility Principle - Handle visualization separately
    def visualize(self, data: pd.DataFrame, branch: str, start_month: str, end_month: str):
        """Visualize monthly sales data."""
        if data.empty:
            return

        plt.figure(figsize=(10, 6))
        plt.bar(data['Month'], data['Amount'], color='skyblue')
        plt.xlabel('Month')
        plt.ylabel('Total Sales (LKR)')
        plt.title(f'Monthly Sales for {branch} ({start_month} to {end_month})')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()