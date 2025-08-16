import pandas as pd
from abc import ABC, abstractmethod
import logging
from typing import Dict, Optional

# Clean Coding: Configure logging for consistent error handling
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# OOP (Abstraction): Abstract base class for data loaders
# SOLID (DIP): Define interface for data loaders to ensure high-level modules depend on abstractions
class DataLoaderBase(ABC):
    """Abstract base class for data loaders."""
    @abstractmethod
    def get_product_data(self) -> pd.DataFrame:
        pass

    @abstractmethod
    def get_stock_data(self) -> pd.DataFrame:
        pass

    @abstractmethod
    def get_sales_data(self, branch: Optional[str] = None) -> Dict[str, pd.DataFrame]:
        pass

# OOP (Inheritance): ExcelDataLoader inherits from DataLoaderBase
# SOLID (OCP): Extensible for new data loader types without modifying this class
# Effectiveness of SOLID: OCP allows adding new data loader types (e.g., CSV, SQL) easily
class ExcelDataLoader(DataLoaderBase):
    """Concrete class for loading data from Excel files."""
    def __init__(self, file_path: str):
        # OOP (Encapsulation): Encapsulate data and methods
        # Data Structure (Path): Store file path for data loading
        self.file_path = file_path
        self.product_data = pd.DataFrame()
        self.stock_data = pd.DataFrame()
        # Data Structure (Dictionary): Store sales data by branch
        self.sales_data: Dict[str, pd.DataFrame] = {}
        self.load_data()

    # Clean Coding: Modular method with clear error handling
    def load_data(self):
        """Load data from Excel file into DataFrames."""
        try:
            # Data Structure (DataFrame): Use pandas DataFrame for product data
            self.product_data = pd.read_excel(self.file_path, sheet_name="Product Data")
            self.product_data['Date'] = pd.to_datetime(self.product_data['Date'])
            self.product_data = self.product_data.drop_duplicates().dropna()
            logging.info("Loaded Product Data sheet")

            # Data Structure (DataFrame): Use pandas DataFrame for stock data
            self.stock_data = pd.read_excel(self.file_path, sheet_name="Stock Management")
            self.stock_data['Month'] = pd.to_datetime(self.stock_data['Month'], format='%B %Y')
            self.stock_data = self.stock_data.drop_duplicates().dropna()
            logging.info("Loaded Stock Management sheet")

            # Data Structure (List): List of branches for iteration
            xl = pd.ExcelFile(self.file_path)
            sheet_names = xl.sheet_names
            branches = [
                "Jaffna", "Kilinochchi", "Vavuniya", "Mannar", "Puttalam",
                "Colombo", "Kandy", "Galle", "Trincomalee", "Batticaloa"
            ]

            for branch in branches:
                sheet_name = f"Sampath Food City {branch} "
                sheet_name_alt = f"Sampath Food City {branch}"
                if sheet_name in sheet_names:
                    df = pd.read_excel(self.file_path, sheet_name=sheet_name)
                    df['Date'] = pd.to_datetime(df['Date'])
                    df = df.drop_duplicates().dropna()
                    self.sales_data[branch] = df
                    logging.info(f"Loaded sheet for {branch}")
                elif sheet_name_alt in sheet_names:
                    df = pd.read_excel(self.file_path, sheet_name=sheet_name_alt)
                    df['Date'] = pd.to_datetime(df['Date'])
                    df = df.drop_duplicates().dropna()
                    self.sales_data[branch] = df
                    logging.info(f"Loaded sheet for {branch} (without trailing space)")
                else:
                    logging.warning(f"Sheet for {branch} not found")

        except Exception as e:
            logging.error(f"Error loading data: {str(e)}")
            raise

    def get_product_data(self) -> pd.DataFrame:
        """Return product data DataFrame."""
        return self.product_data

    def get_stock_data(self) -> pd.DataFrame:
        """Return stock data DataFrame."""
        return self.stock_data

    def get_sales_data(self, branch: Optional[str] = None) -> Dict[str, pd.DataFrame]:
        """Return sales data for a specific branch or all branches as a dictionary."""
        # Data Structure (Dictionary): Return branch-specific or all sales data
        if branch:
            return {branch: self.sales_data.get(branch, pd.DataFrame())}
        return self.sales_data

# Design Pattern (Factory): Factory to create data loader instances
class DataLoaderFactory:
    """Factory to create data loader instances."""
    @staticmethod
    def create_loader(file_path: str, source_type: str = "excel") -> DataLoaderBase:
        # SOLID (OCP): Extensible for new data source types
        # Effectiveness of SOLID: OCP allows adding new data loaders without modifying this code
        if source_type.lower() == "excel":
            return ExcelDataLoader(file_path)
        raise ValueError(f"Unsupported source type: {source_type}")