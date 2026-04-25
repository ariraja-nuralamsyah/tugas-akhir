"""
Excel Exporter Utility
Generates professional Excel reports with simplified 3-sheet structure
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from io import BytesIO


class ExcelExporter:
    """Utility class for exporting financial reports to Excel"""
    
    # Professional blue/gray color scheme
    HEADER_FILL = PatternFill(start_color="4A5568", end_color="4A5568", fill_type="solid")  # Gray-700
    HEADER_FONT = Font(name='Arial', size=11, bold=True, color="FFFFFF")
    
    TITLE_FILL = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")  # Blue-600
    TITLE_FONT = Font(name='Arial', size=14, bold=True, color="FFFFFF")
    
    SUBTOTAL_FILL = PatternFill(start_color="E5E7EB", end_color="E5E7EB", fill_type="solid")  # Gray-200
    SUBTOTAL_FONT = Font(name='Arial', size=10, bold=True)
    
    CELL_FONT = Font(name='Arial', size=10)
    
    BORDER = Border(
        left=Side(style='thin', color='D1D5DB'),
        right=Side(style='thin', color='D1D5DB'),
        top=Side(style='thin', color='D1D5DB'),
        bottom=Side(style='thin', color='D1D5DB')
    )
    
    def __init__(self, yearly_data, year):
        """
        Initialize exporter with yearly data
        
        Args:
            yearly_data: Dictionary containing yearly report data
            year: Year for the report
        """
        self.data = yearly_data
        self.year = year
        self.wb = Workbook()
        # Remove default sheet
        if 'Sheet' in self.wb.sheetnames:
            self.wb.remove(self.wb['Sheet'])
    
    def generate(self):
        """
        Generate complete Excel report with 3 sheets
        
        Returns:
            BytesIO: Excel file in memory
        """
        # Create 3 sheets
        self._create_all_transactions_sheet()
        self._create_all_products_sheet()
        self._create_monthly_summary_sheet()
        
        # Save to BytesIO
        output = BytesIO()
        self.wb.save(output)
        output.seek(0)
        return output
    
    def _create_all_transactions_sheet(self):
        """Create Sheet 1: All Transactions"""
        ws = self.wb.create_sheet("All Transactions")
        
        # Title row
        ws.merge_cells('A1:E1')
        title_cell = ws['A1']
        title_cell.value = f"ALL TRANSACTIONS - {self.year}"
        title_cell.font = self.TITLE_FONT
        title_cell.fill = self.TITLE_FILL
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 25
        
        # Headers
        headers = ['Date', 'Type', 'Category', 'Description', 'Amount']
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=2, column=col_num)
            cell.value = header
            cell.font = self.HEADER_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = self.BORDER
        
        # Data rows
        transactions = self.data.get('transactions', [])
        row_num = 3
        
        for trans in transactions:
            ws.cell(row=row_num, column=1, value=trans['date']).font = self.CELL_FONT
            ws.cell(row=row_num, column=2, value='Income' if trans['type'] == 'income' else 'Expense').font = self.CELL_FONT
            ws.cell(row=row_num, column=3, value=trans['category']).font = self.CELL_FONT
            ws.cell(row=row_num, column=4, value=trans.get('description', '-')).font = self.CELL_FONT
            
            amount_cell = ws.cell(row=row_num, column=5, value=trans['amount'])
            amount_cell.font = self.CELL_FONT
            amount_cell.number_format = '#,##0'
            
            # Apply borders
            for col in range(1, 6):
                ws.cell(row=row_num, column=col).border = self.BORDER
            
            row_num += 1
        
        # Column widths
        ws.column_dimensions['A'].width = 12
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 20
        ws.column_dimensions['D'].width = 40
        ws.column_dimensions['E'].width = 15
        
        # Freeze panes
        ws.freeze_panes = 'A3'
    
    def _create_all_products_sheet(self):
        """Create Sheet 2: All Products (Top 10)"""
        ws = self.wb.create_sheet("All Products")
        
        # Title row
        ws.merge_cells('A1:E1')
        title_cell = ws['A1']
        title_cell.value = f"TOP 10 PRODUCTS - {self.year}"
        title_cell.font = self.TITLE_FONT
        title_cell.fill = self.TITLE_FILL
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 25
        
        # Headers
        headers = ['Rank', 'Product Name', 'Quantity Sold', 'Revenue', 'Transactions']
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=2, column=col_num)
            cell.value = header
            cell.font = self.HEADER_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = self.BORDER
        
        # Data rows
        top_products = self.data.get('top_products', [])
        row_num = 3
        
        for index, product in enumerate(top_products, 1):
            ws.cell(row=row_num, column=1, value=index).font = Font(name='Arial', size=10, bold=True)
            ws.cell(row=row_num, column=2, value=product['product_name']).font = self.CELL_FONT
            ws.cell(row=row_num, column=3, value=product['quantity_sold']).font = self.CELL_FONT
            
            revenue_cell = ws.cell(row=row_num, column=4, value=product['revenue'])
            revenue_cell.font = self.CELL_FONT
            revenue_cell.number_format = '#,##0'
            
            ws.cell(row=row_num, column=5, value=product['transaction_count']).font = self.CELL_FONT
            
            # Apply borders
            for col in range(1, 6):
                ws.cell(row=row_num, column=col).border = self.BORDER
            
            row_num += 1
        
        # Column widths
        ws.column_dimensions['A'].width = 8
        ws.column_dimensions['B'].width = 30
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 18
        ws.column_dimensions['E'].width = 15
        
        # Freeze panes
        ws.freeze_panes = 'A3'
    
    def _create_monthly_summary_sheet(self):
        """Create Sheet 3: Monthly Summary"""
        ws = self.wb.create_sheet("Monthly Summary")
        
        # Title row
        ws.merge_cells('A1:D1')
        title_cell = ws['A1']
        title_cell.value = f"MONTHLY SUMMARY - {self.year}"
        title_cell.font = self.TITLE_FONT
        title_cell.fill = self.TITLE_FILL
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 25
        
        # Headers
        headers = ['Month', 'Income', 'Expense', 'Balance']
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=2, column=col_num)
            cell.value = header
            cell.font = self.HEADER_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = self.BORDER
        
        # Data rows
        monthly_breakdown = self.data.get('monthly_breakdown', [])
        row_num = 3
        
        for month_data in monthly_breakdown:
            ws.cell(row=row_num, column=1, value=month_data['month_name']).font = self.CELL_FONT
            
            income_cell = ws.cell(row=row_num, column=2, value=month_data['total_income'])
            income_cell.font = self.CELL_FONT
            income_cell.number_format = '#,##0'
            
            expense_cell = ws.cell(row=row_num, column=3, value=month_data['total_expense'])
            expense_cell.font = self.CELL_FONT
            expense_cell.number_format = '#,##0'
            
            balance_cell = ws.cell(row=row_num, column=4, value=month_data['balance'])
            balance_cell.font = self.CELL_FONT
            balance_cell.number_format = '#,##0'
            
            # Apply borders
            for col in range(1, 5):
                ws.cell(row=row_num, column=col).border = self.BORDER
            
            row_num += 1
        
        # Total row
        summary = self.data.get('summary', {})
        total_row = row_num
        
        ws.cell(row=total_row, column=1, value='TOTAL').font = self.SUBTOTAL_FONT
        ws.cell(row=total_row, column=1).fill = self.SUBTOTAL_FILL
        
        total_income_cell = ws.cell(row=total_row, column=2, value=summary.get('total_income', 0))
        total_income_cell.font = self.SUBTOTAL_FONT
        total_income_cell.fill = self.SUBTOTAL_FILL
        total_income_cell.number_format = '#,##0'
        
        total_expense_cell = ws.cell(row=total_row, column=3, value=summary.get('total_expense', 0))
        total_expense_cell.font = self.SUBTOTAL_FONT
        total_expense_cell.fill = self.SUBTOTAL_FILL
        total_expense_cell.number_format = '#,##0'
        
        total_balance_cell = ws.cell(row=total_row, column=4, value=summary.get('balance', 0))
        total_balance_cell.font = self.SUBTOTAL_FONT
        total_balance_cell.fill = self.SUBTOTAL_FILL
        total_balance_cell.number_format = '#,##0'
        
        # Apply borders to total row
        for col in range(1, 5):
            ws.cell(row=total_row, column=col).border = self.BORDER
        
        # Column widths
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 18
        ws.column_dimensions['C'].width = 18
        ws.column_dimensions['D'].width = 18
        
        # Freeze panes
        ws.freeze_panes = 'A3'
