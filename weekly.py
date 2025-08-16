import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from data_loader import DataLoaderBase
from monthly import AnalysisBase
import logging

# Clean Coding: Configure logging for consistent error handling
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# OOP: Inheritance - WeeklySalesAnalysis inherits from AnalysisBase
class WeeklySalesAnalysis(AnalysisBase):
    """Class to perform weekly sales analysis across all branches."""
    # SOLID: Single Responsibility Principle - Handle weekly sales analysis
    def __init__(self, data_loader: DataLoaderBase):
        super().__init__(data_loader)
        self.logger = logging.getLogger(__name__)

    # Clean Coding: Meaningful Names - Descriptive method name
    def analyze(self, month: str) -> pd.DataFrame:
        """Analyze weekly sales across all branches for a specific month."""
        # Data Structure: DataFrame - Load and filter sales data
        try:
            target_date = pd.to_datetime(month, format='%Y-%m')
        except ValueError:
            self.logger.error(f"Invalid month format: {month}. Expected YYYY-MM.")
            return pd.DataFrame()

        # Calculate start and end dates of the month
        start_date = target_date.replace(day=1)
        try:
            end_date = start_date + pd.offsets.MonthEnd(0)
        except Exception as e:
            self.logger.error(f"Error calculating month end for {month}: {e}")
            return pd.DataFrame()

        # Load sales data
        sales_data = self.data_loader.get_sales_data()
        self.logger.debug(f"sales_data type: {type(sales_data)}")

        # Handle different types of sales_data
        if sales_data is None:
            self.logger.error("Sales data is None")
            return pd.DataFrame()

        if isinstance(sales_data, pd.DataFrame):
            self.logger.info("Received a single DataFrame, processing as is")
            all_sales = sales_data.copy()
        elif isinstance(sales_data, dict):
            if not sales_data or not any(isinstance(df, pd.DataFrame) and not df.empty for df in sales_data.values()):
                self.logger.info(f"No valid sales data found for {month}")
                return pd.DataFrame()
            try:
                all_sales = pd.concat(
                    [df for df in sales_data.values() if isinstance(df, pd.DataFrame) and not df.empty]).copy()
            except Exception as e:
                self.logger.error(f"Error concatenating sales data: {e}")
                return pd.DataFrame()
        else:
            self.logger.error(f"Invalid sales data: Expected a dictionary or DataFrame, got {type(sales_data)}")
            return pd.DataFrame()

        if all_sales.empty:
            self.logger.info(f"No sales data available after processing for {month}")
            return pd.DataFrame()

        # Filter by date range
        try:
            all_sales = all_sales[(all_sales['Date'] >= start_date) & (all_sales['Date'] <= end_date)].copy()
        except KeyError as e:
            self.logger.error(f"Missing 'Date' column in sales data: {e}")
            return pd.DataFrame()

        if all_sales.empty:
            self.logger.info(f"No sales data for {month}")
            return pd.DataFrame()

        # Group by week and calculate total sales
        try:
            all_sales['Week'] = all_sales['Date'].dt.isocalendar().week
            weekly_sales = all_sales.groupby('Week')['Amount'].sum().reset_index()
        except Exception as e:
            self.logger.error(f"Error grouping sales data by week: {e}")
            return pd.DataFrame()

        # Format table with borders and white text
        table = self._format_table(weekly_sales)
        self.logger.info(f"\nWeekly Sales Across All Branches in {month}")
        print(f"\033[37m\nWeekly Sales Across All Branches in {month}\033[0m")
        print(f"\033[37m\n{table}\033[0m")

        # Clean Coding: Modularity - Separate visualization logic
        self.visualize(weekly_sales, month)
        return weekly_sales

    # Clean Coding: Meaningful Names - Descriptive method name
    def _format_table(self, df: pd.DataFrame) -> str:
        """Format DataFrame as a table with borders for logging."""
        if df.empty:
            return "No data available"

        # Format table with borders and white text
        table = ["+" + "-" * 6 + "+" + "-" * 11 + "+"]
        table += [f"| {'Week':^4} | {'Amount':^9} |"]
        table += ["+" + "-" * 6 + "+" + "-" * 11 + "+"]
        for _, row in df.iterrows():
            table += [f"| {int(row['Week']):^4} | {int(row['Amount']):^9} |"]
        table += ["+" + "-" * 6 + "+" + "-" * 11 + "+"]
        return "\n".join(table)

    # SOLID: Single Responsibility Principle - Handle visualization separately
    def visualize(self, data: pd.DataFrame, month: str):
        """Visualize weekly sales data using a bar chart."""
        if data.empty:
            self.logger.info(f"No data to visualize for {month}")
            return

        try:
            plt.figure(figsize=(10, 6))
            plt.bar(data['Week'], data['Amount'], color='navy')
            plt.xlabel('Week Number')
            plt.ylabel('Total Sales (LKR)')
            plt.title(f'Weekly Sales Across All Branches in {month}')
            plt.grid(True, axis='y', linestyle='--', alpha=0.7)
            plt.tight_layout()
            plt.show()
        except Exception as e:
            self.logger.error(f"Failed to visualize weekly sales for {month}: {e}")