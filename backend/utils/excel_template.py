"""
Excel Template Generator for Transaction Import
Generates dynamic Excel template based on merchant's active categories
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from datetime import datetime
from io import BytesIO


def generate_template(merchant_id, categories):
    """
    Generate Excel template with merchant categories
    
    Args:
        merchant_id: Merchant ID
        categories: List of active categories for the merchant
        
    Returns:
        BytesIO: Excel file in memory
    """
    wb = Workbook()
    
    # Remove default sheet
    wb.remove(wb.active)
    
    # Sheet 1: Instructions
    ws_instructions = wb.create_sheet("Instruksi", 0)
    _create_instructions_sheet(ws_instructions)
    
    # Sheet 2: Transactions
    ws_data = wb.create_sheet("Transaksi", 1)
    _create_transactions_sheet(ws_data, categories)
    
    # Save to BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return output


def _create_instructions_sheet(ws):
    """Create instructions sheet with usage guide"""
    
    # Title
    ws['A1'] = "PANDUAN PENGGUNAAN TEMPLATE IMPORT TRANSAKSI"
    ws['A1'].font = Font(bold=True, size=16, color="FFFFFF")
    ws['A1'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    ws['A1'].alignment = Alignment(horizontal="center", vertical="center")
    ws.merge_cells('A1:E1')
    ws.row_dimensions[1].height = 30
    
    instructions = [
        [""],
        ["1. FORMAT DATA", "", "", "", ""],
        ["   Kolom", "Format", "Contoh", "Wajib", "Keterangan"],
        ["   Date", "DD/MM/YYYY", "15/11/2025", "Ya", "Tanggal transaksi"],
        ["   Type", "Income/Expense", "Income", "Ya", "Pilih dari dropdown"],
        ["   Category", "Nama Kategori", "Penjualan", "Ya", "Pilih dari dropdown"],
        ["   Amount", "Angka positif", "500000", "Ya", "Tanpa titik/koma"],
        ["   Description", "Teks", "Penjualan produk A", "Tidak", "Maksimal 200 karakter"],
        [""],
        ["2. ATURAN PENTING", "", "", "", ""],
        ["   • Maksimal 1000 baris per import", "", "", "", ""],
        ["   • Tanggal tidak boleh di masa depan", "", "", "", ""],
        ["   • Amount harus angka positif (tanpa Rp, titik, atau koma)", "", "", "", ""],
        ["   • Category harus dipilih dari dropdown (kategori aktif)", "", "", "", ""],
        ["   • Type harus dipilih dari dropdown (Income atau Expense)", "", "", "", ""],
        ["   • Jangan ubah nama kolom atau urutan kolom", "", "", "", ""],
        [""],
        ["3. CONTOH DATA YANG BENAR", "", "", "", ""],
        ["   Date", "Type", "Category", "Amount", "Description"],
        ["   15/11/2025", "Income", "Penjualan", "500000", "Penjualan produk A"],
        ["   16/11/2025", "Expense", "Bahan Baku", "200000", "Pembelian bahan"],
        ["   17/11/2025", "Income", "Penjualan", "750000", "Penjualan produk B"],
        [""],
        ["4. TIPS", "", "", "", ""],
        ["   • Gunakan sheet 'Transaksi' untuk input data", "", "", "", ""],
        ["   • Jangan hapus atau ubah sheet 'Instruksi'", "", "", "", ""],
        ["   • Pastikan semua data valid sebelum upload", "", "", "", ""],
        ["   • Jika ada error, sistem akan memberitahu baris mana yang bermasalah", "", "", "", ""],
        [""],
        ["5. KATEGORI YANG TERSEDIA", "", "", "", ""],
        ["   Kategori yang bisa dipilih adalah kategori aktif di sistem Anda.", "", "", "", ""],
        ["   Jika kategori tidak muncul di dropdown, hubungi admin untuk mengaktifkannya.", "", "", "", ""],
    ]
    
    # Write instructions
    for row_idx, row_data in enumerate(instructions, 2):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            
            # Style for section headers
            if row_data[0].startswith(("1.", "2.", "3.", "4.", "5.")):
                cell.font = Font(bold=True, size=12, color="FFFFFF")
                cell.fill = PatternFill(start_color="5B9BD5", end_color="5B9BD5", fill_type="solid")
            
            # Style for table headers
            elif "Kolom" in str(value) or "Date" in str(value) and row_idx == 4:
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
            
            # Style for example data headers
            elif row_idx == 19:
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    
    # Set column widths
    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 20
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 15
    ws.column_dimensions['E'].width = 40


def _create_transactions_sheet(ws, categories):
    """Create transactions sheet with data validation"""
    
    # Headers
    headers = ["Date", "Type", "Category", "Amount", "Description"]
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, size=12, color="FFFFFF")
    
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
    
    # Set row height for header
    ws.row_dimensions[1].height = 25
    
    # Data validation for Type (Income/Expense)
    type_validation = DataValidation(
        type="list",
        formula1='"Income,Expense"',
        allow_blank=False,
        showErrorMessage=True,
        error="Pilih Income atau Expense",
        errorTitle="Type Tidak Valid"
    )
    ws.add_data_validation(type_validation)
    type_validation.add(f"B2:B1001")
    
    # Data validation for Category
    # Get category names grouped by type
    income_categories = [cat['name'] for cat in categories if cat['type'] == 'income' and cat['is_active']]
    expense_categories = [cat['name'] for cat in categories if cat['type'] == 'expense' and cat['is_active']]
    all_categories = income_categories + expense_categories
    
    if all_categories:
        # Create dropdown with all categories
        category_list = ",".join(all_categories)
        category_validation = DataValidation(
            type="list",
            formula1=f'"{category_list}"',
            allow_blank=False,
            showErrorMessage=True,
            error="Pilih kategori dari dropdown",
            errorTitle="Kategori Tidak Valid"
        )
        ws.add_data_validation(category_validation)
        category_validation.add(f"C2:C1001")
    
    # Add example data (3 rows)
    example_data = [
        ["15/11/2025", "Income", income_categories[0] if income_categories else "Penjualan", "500000", "Contoh: Penjualan produk A"],
        ["16/11/2025", "Expense", expense_categories[0] if expense_categories else "Bahan Baku", "200000", "Contoh: Pembelian bahan"],
        ["17/11/2025", "Income", income_categories[0] if income_categories else "Penjualan", "750000", "Contoh: Penjualan produk B"],
    ]
    
    for row_idx, row_data in enumerate(example_data, 2):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(horizontal="left", vertical="center")
            # Light gray background for example data
            cell.fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
            cell.font = Font(italic=True, color="666666")
    
    # Set column widths
    ws.column_dimensions['A'].width = 15  # Date
    ws.column_dimensions['B'].width = 12  # Type
    ws.column_dimensions['C'].width = 25  # Category
    ws.column_dimensions['D'].width = 15  # Amount
    ws.column_dimensions['E'].width = 50  # Description
    
    # Freeze first row
    ws.freeze_panes = "A2"
    
    # Add note at the bottom
    note_row = 5
    ws[f'A{note_row}'] = "CATATAN: Hapus 3 baris contoh di atas sebelum mengisi data Anda sendiri."
    ws[f'A{note_row}'].font = Font(bold=True, italic=True, color="FF0000")
    ws.merge_cells(f'A{note_row}:E{note_row}')
