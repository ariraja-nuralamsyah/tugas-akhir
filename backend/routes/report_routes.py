"""
Report Routes
API endpoints for financial reports
"""

from flask import Blueprint, request, jsonify, send_file
from datetime import datetime
from services.report_service import ReportService
from utils.jwt_utils import token_required, get_current_user
from utils.excel_exporter import ExcelExporter
from utils.pdf_exporter import PDFExporter

# Create blueprint
report_bp = Blueprint('report', __name__)

# Initialize service
report_service = ReportService()


@report_bp.route('/monthly', methods=['GET'])
@token_required
def get_monthly_report():
    """
    Get monthly report
    
    Query Parameters:
        - year (optional): Year (default: current year)
        - month (optional): Month (default: current month)
    
    Returns:
        JSON response with monthly report data
    """
    try:
        # Get user from JWT token
        user = get_current_user()
        
        if not user:
            return jsonify({
                "success": False,
                "message": "User tidak ditemukan dalam token"
            }), 401
        
        # Get query parameters
        year = request.args.get('year', type=int)
        month = request.args.get('month', type=int)
        
        # Validate month if provided
        if month is not None and (month < 1 or month > 12):
            return jsonify({
                "success": False,
                "message": "Bulan harus antara 1-12"
            }), 400
        
        # Get report
        report = report_service.get_monthly_report(
            user,
            year,
            month
        )
        
        if report is None:
            return jsonify({
                "success": False,
                "message": "Gagal mengambil laporan bulanan"
            }), 500
        
        return jsonify({
            "success": True,
            "data": report
        }), 200
    
    except Exception as e:
        print(f"Error in get_monthly_report: {e}")
        return jsonify({
            "success": False,
            "message": f"Terjadi kesalahan: {str(e)}"
        }), 500


@report_bp.route('/yearly/export/excel', methods=['GET'])
@token_required
def export_yearly_excel():
    """
    Export yearly report to Excel
    
    Query Parameters:
        - year (optional): Year (default: current year)
    
    Returns:
        Excel file download
    """
    try:
        # Get user from JWT token
        user = get_current_user()
        
        if not user:
            return jsonify({
                "success": False,
                "message": "User tidak ditemukan dalam token"
            }), 401
        
        # Get query parameters
        year = request.args.get('year', type=int)
        if year is None:
            year = datetime.utcnow().year
        
        # Get report data
        report = report_service.get_yearly_report(user, year)
        
        if report is None:
            return jsonify({
                "success": False,
                "message": "Gagal mengambil laporan tahunan"
            }), 500
        
        # Generate Excel file
        exporter = ExcelExporter(report, year)
        excel_file = exporter.generate()
        
        # Send file
        return send_file(
            excel_file,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'Financial_Report_{year}.xlsx'
        )
    
    except Exception as e:
        print(f"Error in export_yearly_excel: {e}")
        return jsonify({
            "success": False,
            "message": f"Terjadi kesalahan: {str(e)}"
        }), 500


@report_bp.route('/yearly/export/pdf', methods=['GET'])
@token_required
def export_yearly_pdf():
    """
    Export yearly report to PDF
    
    Query Parameters:
        - year (optional): Year (default: current year)
    
    Returns:
        PDF file download
    """
    try:
        # Get user from JWT token
        user = get_current_user()
        
        if not user:
            return jsonify({
                "success": False,
                "message": "User tidak ditemukan dalam token"
            }), 401
        
        # Get query parameters
        year = request.args.get('year', type=int)
        if year is None:
            year = datetime.utcnow().year
        
        # Get report data
        report = report_service.get_yearly_report(user, year)
        
        if report is None:
            return jsonify({
                "success": False,
                "message": "Gagal mengambil laporan tahunan"
            }), 500
        
        # Generate PDF file
        exporter = PDFExporter(report, year)
        pdf_file = exporter.generate()
        
        # Send file
        return send_file(
            pdf_file,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'Financial_Report_{year}.pdf'
        )
    
    except Exception as e:
        print(f"Error in export_yearly_pdf: {e}")
        return jsonify({
            "success": False,
            "message": f"Terjadi kesalahan: {str(e)}"
        }), 500


@report_bp.route('/yearly', methods=['GET'])
@token_required
def get_yearly_report():
    """
    Get yearly report
    
    Query Parameters:
        - year (optional): Year (default: current year)
    
    Returns:
        JSON response with yearly report data
    """
    try:
        # Get user from JWT token
        user = get_current_user()
        
        if not user:
            return jsonify({
                "success": False,
                "message": "User tidak ditemukan dalam token"
            }), 401
        
        # Get query parameters
        year = request.args.get('year', type=int)
        
        # Get report
        report = report_service.get_yearly_report(
            user,
            year
        )
        
        if report is None:
            return jsonify({
                "success": False,
                "message": "Gagal mengambil laporan tahunan"
            }), 500
        
        return jsonify({
            "success": True,
            "data": report
        }), 200
    
    except Exception as e:
        print(f"Error in get_yearly_report: {e}")
        return jsonify({
            "success": False,
            "message": f"Terjadi kesalahan: {str(e)}"
        }), 500


@report_bp.route('/category-analysis', methods=['GET'])
@token_required
def get_category_analysis():
    """
    Get category analysis
    
    Query Parameters:
        - start_date (optional): Start date in ISO format (default: 30 days ago)
        - end_date (optional): End date in ISO format (default: now)
    
    Returns:
        JSON response with category analysis data
    """
    try:
        # Get user from JWT token
        user = get_current_user()
        
        if not user:
            return jsonify({
                "success": False,
                "message": "User tidak ditemukan dalam token"
            }), 401
        
        # Get query parameters
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        
        # Parse dates if provided
        start_date = None
        end_date = None
        
        if start_date_str:
            try:
                start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
            except ValueError:
                return jsonify({
                    "success": False,
                    "message": "Format start_date tidak valid. Gunakan format ISO (YYYY-MM-DD)"
                }), 400
        
        if end_date_str:
            try:
                end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
            except ValueError:
                return jsonify({
                    "success": False,
                    "message": "Format end_date tidak valid. Gunakan format ISO (YYYY-MM-DD)"
                }), 400
        
        # Validate date range
        if start_date and end_date and start_date > end_date:
            return jsonify({
                "success": False,
                "message": "start_date harus lebih kecil dari end_date"
            }), 400
        
        # Get report
        report = report_service.get_category_analysis(
            user,
            start_date,
            end_date
        )
        
        if report is None:
            return jsonify({
                "success": False,
                "message": "Gagal mengambil analisis kategori"
            }), 500
        
        return jsonify({
            "success": True,
            "data": report
        }), 200
    
    except Exception as e:
        print(f"Error in get_category_analysis: {e}")
        return jsonify({
            "success": False,
            "message": f"Terjadi kesalahan: {str(e)}"
        }), 500
