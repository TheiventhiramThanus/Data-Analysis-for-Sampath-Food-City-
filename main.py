
import pandas as pd
from abc import ABC, abstractmethod
from data_loader import ExcelDataLoader, DataLoaderBase
from monthly import MonthlySalesAnalysis
from preference import ProductPreferenceAnalysis
from price import ProductSalesAnalysis
from distribution import SalesDistributionPercentage
from weekly import WeeklySalesAnalysis
import logging

# Clean Coding: Configure logging for consistent error handling and debugging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Design Pattern: Command - Abstract base class for analysis commands
class AnalysisCommand(ABC):
    """Abstract base class for analysis commands."""
    @abstractmethod
    def execute(self):
        pass

# Design Pattern: Command - Concrete command for monthly sales analysis
class MonthlySalesCommand(AnalysisCommand):
    """Command to execute monthly sales analysis."""
    # OOP: Encapsulation - Encapsulate command parameters
    def __init__(self, data_loader: DataLoaderBase, branch: str, start_month: str, end_month: str):
        self.data_loader = data_loader
        self.branch = branch
        self.start_month = start_month
        self.end_month = end_month

    # SOLID: Single Responsibility Principle - Execute only monthly sales analysis
    def execute(self):
        logging.info("Running Monthly Sales Analysis...")
        analysis = MonthlySalesAnalysis(self.data_loader)
        analysis.analyze(self.branch, self.start_month, self.end_month)

# Design Pattern: Command - Concrete command for product preference analysis
class ProductPreferenceCommand(AnalysisCommand):
    """Command to execute product preference analysis."""
    # OOP: Encapsulation - Encapsulate command parameters
    def __init__(self, data_loader: DataLoaderBase, branch: str, month: str):
        self.data_loader = data_loader
        self.branch = branch
        self.month = month

    # SOLID: Single Responsibility Principle - Execute only product preference analysis
    def execute(self):
        logging.info("Running Product Preference Analysis...")
        analysis = ProductPreferenceAnalysis(self.data_loader)
        analysis.analyze(self.branch, self.month)

# Design Pattern: Command - Concrete command for product sales analysis
class ProductSalesCommand(AnalysisCommand):
    """Command to execute product sales analysis."""
    # OOP: Encapsulation - Encapsulate command parameters
    def __init__(self, data_loader: DataLoaderBase, product: str, start_month: str, end_month: str):
        self.data_loader = data_loader
        self.product = product
        self.start_month = start_month
        self.end_month = end_month

    # SOLID: Single Responsibility Principle - Execute only product sales analysis
    def execute(self):
        logging.info("Running Product Sales Analysis...")
        analysis = ProductSalesAnalysis(self.data_loader)
        analysis.analyze(self.product, self.start_month, self.end_month)

# Design Pattern: Command - Concrete command for sales distribution analysis
class SalesDistributionCommand(AnalysisCommand):
    """Command to execute sales distribution percentage analysis."""
    # OOP: Encapsulation - Encapsulate command parameters
    def __init__(self, data_loader: DataLoaderBase, branch: str, start_month: str, end_month: str):
        self.data_loader = data_loader
        self.branch = branch
        self.start_month = start_month
        self.end_month = end_month

    # SOLID: Single Responsibility Principle - Execute only sales distribution analysis
    def execute(self):
        logging.info("Running Sales Distribution Percentage Analysis...")
        analysis = SalesDistributionPercentage(self.data_loader)
        analysis.analyze(self.branch, self.start_month, self.end_month)

# Design Pattern: Command - Concrete command for weekly sales analysis
class WeeklySalesCommand(AnalysisCommand):
    """Command to execute weekly sales analysis."""
    # OOP: Encapsulation - Encapsulate command parameters
    def __init__(self, data_loader: DataLoaderBase, month: str):
        self.data_loader = data_loader
        self.month = month

    # SOLID: Single Responsibility Principle - Execute only weekly sales analysis
    def execute(self):
        logging.info("Running Weekly Sales Analysis...")
        analysis = WeeklySalesAnalysis(self.data_loader)
        analysis.analyze(self.month)

# Design Pattern: Singleton - Ensure a single instance of MenuManager
class MenuManager:
    """Singleton class to manage the analysis menu."""
    _instance = None

    # Design Pattern: Singleton - Implement singleton pattern
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MenuManager, cls).__new__(cls)
        return cls._instance

    # Data Structure: List - Store valid branches
    def __init__(self):
        self.valid_branches = [
            "Jaffna", "Kilinochchi", "Vavuniya", "Mannar", "Puttalam",
            "Colombo", "Kandy", "Galle", "Trincomalee", "Batticaloa"
        ]

    # Clean Coding: Meaningful Names - Descriptive method name and docstring
    # Clean Coding: Error Handling - Validate date format
    def validate_date(self, date_str: str) -> bool:
        """Validate if the input string is in YYYY-MM format."""
        try:
            pd.to_datetime(date_str, format='%Y-%m')
            return True
        except ValueError:
            logging.error(f"Invalid date format: {date_str}. Use YYYY-MM.")
            return False

    # Clean Coding: Meaningful Names - Descriptive method name and docstring
    # Clean Coding: Error Handling - Validate branch
    def validate_branch(self, branch: str) -> bool:
        """Validate if the branch is in the list of valid branches."""
        if branch not in self.valid_branches:
            logging.error(f"Invalid branch: {branch}. Choose from: {', '.join(self.valid_branches)}")
            return False
        return True

    # Clean Coding: Meaningful Names - Descriptive method name and docstring
    # Clean Coding: Error Handling - Validate product
    def validate_product(self, product: str, valid_products: list) -> bool:
        """Validate if the product is in the list of valid products."""
        if product not in valid_products:
            logging.error(f"Invalid product: {product}. Choose from: {', '.join(valid_products)}")
            return False
        return True

    # Clean Coding: Readability - Clear menu display
    def display_menu(self):
        """Display the analysis menu."""
        print("\nSampath Food City Analysis Menu")
        print("1. Monthly Sales Analysis")
        print("2. Product Preference Analysis")
        print("3. Product Sales Analysis")
        print("4. Sales Distribution Percentage Analysis")
        print("5. Weekly Sales Analysis")
        print("6. Exit")

    # SOLID: Dependency Inversion Principle - Depend on DataLoaderBase abstraction
    # Clean Coding: Modularity - Separate menu logic
    def run(self, data_loader: DataLoaderBase):
        """Run the menu-driven analysis program."""
        # Data Structure: List - Get valid products
        product_data = data_loader.get_product_data()
        valid_products = product_data['Product'].unique().tolist() if not product_data.empty else []

        while True:
            self.display_menu()
            choice = input("Enter your choice (1-6): ").strip()

            if choice == "1":
                branch = input("Enter branch name (e.g., Jaffna): ").strip()
                if not self.validate_branch(branch):
                    continue
                start_month = input("Enter start month (YYYY-MM): ").strip()
                end_month = input("Enter end month (YYYY-MM): ").strip()
                if not (self.validate_date(start_month) and self.validate_date(end_month)):
                    continue
                # Design Pattern: Command - Execute monthly sales command
                command = MonthlySalesCommand(data_loader, branch, start_month, end_month)
                command.execute()

            elif choice == "2":
                branch = input("Enter branch name (e.g., Jaffna): ").strip()
                if not self.validate_branch(branch):
                    continue
                month = input("Enter month (YYYY-MM): ").strip()
                if not self.validate_date(month):
                    continue
                # Design Pattern: Command - Execute product preference command
                command = ProductPreferenceCommand(data_loader, branch, month)
                command.execute()

            elif choice == "3":
                product = input("Enter product name (e.g., Sugar): ").strip()
                if not self.validate_product(product, valid_products):
                    continue
                start_month = input("Enter start month (YYYY-MM): ").strip()
                end_month = input("Enter end month (YYYY-MM): ").strip()
                if not (self.validate_date(start_month) and self.validate_date(end_month)):
                    continue
                # Design Pattern: Command - Execute product sales command
                command = ProductSalesCommand(data_loader, product, start_month, end_month)
                command.execute()

            elif choice == "4":
                branch = input("Enter branch name (e.g., Jaffna): ").strip()
                if not self.validate_branch(branch):
                    continue
                start_month = input("Enter start month (YYYY-MM): ").strip()
                end_month = input("Enter end month (YYYY-MM): ").strip()
                if not (self.validate_date(start_month) and self.validate_date(end_month)):
                    continue
                # Design Pattern: Command - Execute sales distribution command
                command = SalesDistributionCommand(data_loader, branch, start_month, end_month)
                command.execute()

            elif choice == "5":
                month = input("Enter month (YYYY-MM): ").strip()
                if not self.validate_date(month):
                    continue
                # Design Pattern: Command - Execute weekly sales command
                command = WeeklySalesCommand(data_loader, month)
                command.execute()

            elif choice == "6":
                logging.info("Exiting program...")
                break

            else:
                logging.error("Invalid choice. Please enter a number between 1 and 6.")

# Clean Coding: Error Handling - Handle initialization errors
def main():
    try:
        # Data Structure: Path - File path for Excel data
        # Design Pattern: Factory - Create data loader
        loader = ExcelDataLoader("food_city.xlsx")
        # Design Pattern: Singleton - Create MenuManager instance
        menu = MenuManager()
        menu.run(loader)
    except Exception as e:
        logging.error(f"Error initializing program: {e}")

if __name__ == "__main__":
    main()
