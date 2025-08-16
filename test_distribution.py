import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
from distribution import SalesDistributionPercentage, DataLoaderBase

class TestSalesDistributionPercentage(unittest.TestCase):
    def setUp(self):
        """Set up the test environment."""
        self.data_loader = MagicMock(spec=DataLoaderBase)
        self.analysis = SalesDistributionPercentage(self.data_loader)

    @patch('distribution.matplotlib.pyplot')
    def test_function_calculation(self, mock_plt):
        """Test 1: Verify sales and stock quantity calculations."""
        sales_data = pd.DataFrame({
            'Date': [pd.to_datetime('2025-01-15'), pd.to_datetime('2025-01-20'),
                     pd.to_datetime('2025-02-10')],
            'Branch': ['BranchA', 'BranchA', 'BranchA'],
            'Product': ['Prod1', 'Prod2', 'Prod1'],
            'Quantity': [10, 20, 15]
        })
        stock_data = pd.DataFrame({
            'Month': [pd.to_datetime('2025-01-01'), pd.to_datetime('2025-01-01'),
                      pd.to_datetime('2025-02-01')],
            'Branch': ['BranchA', 'BranchA', 'BranchA'],
            'Product': ['Prod1', 'Prod2', 'Prod1'],
            'StockQuantity': [100, 200, 150]
        })
        self.data_loader.get_sales_data.return_value = sales_data
        self.data_loader.get_stock_data.return_value = stock_data

        expected_data = pd.DataFrame({
            'Products': ['Prod1', 'Prod2'],
            'Stock Quantity': [250, 200],
            'Sales Quantity': [25, 20],
            'Percentages': [10.00, 10.00]
        })

        with patch('distribution.datetime') as mock_datetime:
            mock_datetime.now.return_value = pd.to_datetime('2025-07-26')
            result = self.analysis.analyze('BranchA', '2025-01', '2025-03')

        pd.testing.assert_frame_equal(
            result.reset_index(drop=True),
            expected_data.reset_index(drop=True),
            check_dtype=False
        )

    @patch('distribution.matplotlib.pyplot')
    def test_date_range_branch_filter(self, mock_plt):
        """Test 2: Verify date range and branch filtering."""
        sales_data = pd.DataFrame({
            'Date': [pd.to_datetime('2024-12-01'), pd.to_datetime('2025-01-15'),
                     pd.to_datetime('2025-02-10'), pd.to_datetime('2025-03-01')],
            'Branch': ['BranchA', 'BranchA', 'BranchB', 'BranchA'],
            'Product': ['Prod1', 'Prod1', 'Prod1', 'Prod2'],
            'Quantity': [5, 10, 15, 20]
        })
        stock_data = pd.DataFrame({
            'Month': [pd.to_datetime('2024-12-01'), pd.to_datetime('2025-01-01'),
                      pd.to_datetime('2025-02-01'), pd.to_datetime('2025-02-01')],
            'Branch': ['BranchA', 'BranchA', 'BranchB', 'BranchA'],
            'Product': ['Prod1', 'Prod1', 'Prod1', 'Prod2'],
            'StockQuantity': [50, 100, 150, 200]
        })
        self.data_loader.get_sales_data.return_value = sales_data
        self.data_loader.get_stock_data.return_value = stock_data

        expected_data = pd.DataFrame({
            'Products': ['Prod1', 'Prod2'],
            'Stock Quantity': [100, 200],
            'Sales Quantity': [10, 0],
            'Percentages': [10.00, 0.00]
        })

        with patch('distribution.datetime') as mock_datetime:
            mock_datetime.now.return_value = pd.to_datetime('2025-07-26')
            result = self.analysis.analyze('BranchA', '2025-01', '2025-02')

        pd.testing.assert_frame_equal(
            result.reset_index(drop=True),
            expected_data.reset_index(drop=True),
            check_dtype=False
        )

    @patch('distribution.matplotlib.pyplot')
    def test_empty_data_filter(self, mock_plt):
        """Test 3: Verify handling of empty data."""
        sales_data = pd.DataFrame({
            'Date': [pd.to_datetime('2025-06-01')],
            'Branch': ['BranchA'],
            'Product': ['Prod1'],
            'Quantity': [10]
        })
        stock_data = pd.DataFrame({
            'Month': [pd.to_datetime('2025-06-01')],
            'Branch': ['BranchA'],
            'Product': ['Prod1'],
            'StockQuantity': [100]
        })
        self.data_loader.get_sales_data.return_value = sales_data
        self.data_loader.get_stock_data.return_value = stock_data

        with patch('distribution.datetime') as mock_datetime:
            mock_datetime.now.return_value = pd.to_datetime('2025-07-26')
            # Test invalid branch
            result_invalid_branch = self.analysis.analyze('BranchB', '2025-06', '2025-06')
            self.assertTrue(result_invalid_branch.empty, "Expected empty DataFrame for invalid branch")

            # Test invalid month
            result_invalid_month = self.analysis.analyze('BranchA', '2025-07', '2025-07')
            self.assertTrue(result_invalid_month.empty, "Expected empty DataFrame for invalid month")

            # Test no data in range
            result_no_data = self.analysis.analyze('BranchA', '2025-01', '2025-01')
            self.assertTrue(result_invalid_branch.empty, "Expected empty DataFrame for no data")

if __name__ == '__main__':
    unittest.main()