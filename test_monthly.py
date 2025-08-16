import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
from datetime import datetime
from monthly import MonthlySalesAnalysis, DataLoaderBase


class TestMonthlySalesAnalysis(unittest.TestCase):
    def setUp(self):
        """Set up the test environment."""
        self.data_loader = MagicMock(spec=DataLoaderBase)
        self.analysis = MonthlySalesAnalysis(self.data_loader)

    @patch('matplotlib.pyplot')
    def test_function_calculation(self, mock_plt):
        """Test 1: Verify monthly sales calculation."""
        sales_data = pd.DataFrame({
            'Date': [pd.to_datetime('2025-01-15'), pd.to_datetime('2025-01-20'),
                     pd.to_datetime('2025-02-10'), pd.to_datetime('2025-06-30')],
            'Branch': ['BranchA', 'BranchA', 'BranchA', 'BranchA'],
            'Amount': [1000, 1500, 2000, 3000]
        })
        self.data_loader.get_sales_data.return_value = sales_data

        expected_data = pd.DataFrame({
            'Month': ['2025-01', '2025-02', '2025-06'],
            'Amount': [2500, 2000, 3000]
        })

        with patch('monthly.datetime') as mock_datetime:
            mock_datetime.now.return_value = pd.to_datetime('2025-07-26')
            result = self.analysis.analyze('BranchA', '2025-01', '2025-06')

        pd.testing.assert_frame_equal(
            result.reset_index(drop=True),
            expected_data.reset_index(drop=True),
            check_dtype=False
        )

    @patch('matplotlib.pyplot')
    def test_date_range_filter(self, mock_plt):
        """Test 2: Verify date range filtering."""
        sales_data = pd.DataFrame({
            'Date': [pd.to_datetime('2024-12-01'), pd.to_datetime('2025-01-15'),
                     pd.to_datetime('2025-02-10'), pd.to_datetime('2025-08-01')],
            'Branch': ['BranchA', 'BranchA', 'BranchA', 'BranchA'],
            'Amount': [500, 1000, 2000, 4000]
        })
        self.data_loader.get_sales_data.return_value = sales_data

        expected_data = pd.DataFrame({
            'Month': ['2025-01', '2025-02'],
            'Amount': [1000, 2000]
        })

        with patch('monthly.datetime') as mock_datetime:
            mock_datetime.now.return_value = pd.to_datetime('2025-07-26')
            result = self.analysis.analyze('BranchA', '2025-01', '2025-03')

        pd.testing.assert_frame_equal(
            result.reset_index(drop=True),
            expected_data.reset_index(drop=True),
            check_dtype=False
        )

    @patch('matplotlib.pyplot')
    def test_incomplete_month_filter(self, mock_plt):
        """Test 3: Verify incomplete month exclusion."""
        sales_data = pd.DataFrame({
            'Date': [pd.to_datetime('2025-06-01'), pd.to_datetime('2025-06-30'),
                     pd.to_datetime('2025-07-01'), pd.to_datetime('2025-07-10')],
            'Branch': ['BranchA', 'BranchA', 'BranchA', 'BranchA'],
            'Amount': [1000, 1000, 500, 500]
        })
        self.data_loader.get_sales_data.return_value = sales_data

        expected_data = pd.DataFrame({
            'Month': ['2025-06'],
            'Amount': [2000]
        })

        with patch('monthly.datetime') as mock_datetime:
            mock_datetime.now.return_value = pd.to_datetime('2025-07-26')
            result = self.analysis.analyze('BranchA', '2025-06', '2025-07')

        pd.testing.assert_frame_equal(
            result.reset_index(drop=True),
            expected_data.reset_index(drop=True),
            check_dtype=False
        )


if __name__ == '__main__':
    unittest.main()