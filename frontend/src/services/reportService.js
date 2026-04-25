/**
 * Report Service
 * Handles API calls for financial reports
 */

import api from './api';
import * as XLSX from 'xlsx';
import jsPDF from "jspdf";
import autoTable from "jspdf-autotable";

/**
 * Get monthly report
 * @param {number} year - Year (optional)
 * @param {number} month - Month 1-12 (optional)
 * @returns {Promise} Monthly report data
 */
export const getMonthlyReport = async (year = null, month = null) => {
  try {
    const params = {};
    if (year) params.year = year;
    if (month) params.month = month;

    const response = await api.get('/finance/reports/monthly', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching monthly report:', error);
    throw error;
  }
};

/**
 * Get yearly report
 * @param {number} year - Year (optional)
 * @returns {Promise} Yearly report data
 */
export const getYearlyReport = async (year = null) => {
  try {
    const params = {};
    if (year) params.year = year;

    const response = await api.get('/finance/reports/yearly', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching yearly report:', error);
    throw error;
  }
};

/**
 * Get category analysis
 * @param {string} startDate - Start date in ISO format (optional)
 * @param {string} endDate - End date in ISO format (optional)
 * @returns {Promise} Category analysis data
 */
export const getCategoryAnalysis = async (startDate = null, endDate = null) => {
  try {
    const params = {};
    if (startDate) params.start_date = startDate;
    if (endDate) params.end_date = endDate;

    const response = await api.get('/finance/reports/category-analysis', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching category analysis:', error);
    throw error;
  }
};

/**
 * Export report to PDF
 * @param {Object} reportData - Report data to export
 * @param {string} title - Report title
 * @param {string} filename - Filename for export
 */
export const exportToPDF = async (reportData, title = 'Financial Report', filename = 'report.pdf') => {
  try {    
    const doc = new jsPDF();
    let yPos = 20;
    
    // Title
    doc.setFontSize(18);
    doc.text(title, 14, yPos);
    yPos += 10;
    
    // Date
    doc.setFontSize(10);
    doc.text(`Generated: ${new Date().toLocaleDateString('id-ID')}`, 14, yPos);
    yPos += 15;
    
    // Summary section (for yearly/category reports)
    if (reportData.summary) {
      doc.setFontSize(14);
      doc.text('Summary', 14, yPos);
      yPos += 7;
      
      const summaryData = [
        ['Total Income', `Rp ${reportData.summary.total_income?.toLocaleString('id-ID') || 0}`],
        ['Total Expense', `Rp ${reportData.summary.total_expense?.toLocaleString('id-ID') || 0}`],
        ['Balance', `Rp ${reportData.summary.balance?.toLocaleString('id-ID') || 0}`],
        ['Savings Rate', `${reportData.summary.savings_rate || 0}%`],
      ];
      
      autoTable(doc, {
        startY: yPos,
        head: [['Metric', 'Value']],
        body: summaryData,
        theme: 'grid',
        headStyles: { fillColor: [59, 130, 246] },
      });
      
      yPos = doc.lastAutoTable.finalY + 10;
    }
    // Summary section (for monthly report)
    else if (reportData.current) {
      doc.setFontSize(14);
      doc.text('Summary', 14, yPos);
      yPos += 7;
      
      const summaryData = [
        ['Total Income', `Rp ${reportData.current.total_income?.toLocaleString('id-ID') || 0}`],
        ['Total Expense', `Rp ${reportData.current.total_expense?.toLocaleString('id-ID') || 0}`],
        ['Balance', `Rp ${reportData.current.balance?.toLocaleString('id-ID') || 0}`],
        ['Savings Rate', `${reportData.savings_rate || 0}%`],
        ['Transaction Count', reportData.current.transaction_count || 0],
      ];
      
      autoTable(doc, {
        startY: yPos,
        head: [['Metric', 'Value']],
        body: summaryData,
        theme: 'grid',
        headStyles: { fillColor: [59, 130, 246] },
      });
      
      yPos = doc.lastAutoTable.finalY + 10;
    }
    
    // Category breakdown (for monthly report)
    if (reportData.current && (reportData.current.income_by_category || reportData.current.expense_by_category)) {
      console.log('PDF: Adding category breakdown for monthly report');
      
      // Add new page if needed
      if (yPos > 200) {
        doc.addPage();
        yPos = 20;
      }
      
      doc.setFontSize(14);
      doc.text('Category Breakdown', 14, yPos);
      yPos += 7;
      
      const categoryData = [];
      
      // Add income categories
      if (reportData.current.income_by_category) {
        Object.entries(reportData.current.income_by_category).forEach(([category, amount]) => {
          categoryData.push([
            category,
            'Pemasukan',
            `Rp ${amount?.toLocaleString('id-ID') || 0}`
          ]);
        });
      }
      
      // Add expense categories
      if (reportData.current.expense_by_category) {
        Object.entries(reportData.current.expense_by_category).forEach(([category, amount]) => {
          categoryData.push([
            category,
            'Pengeluaran',
            `Rp ${amount?.toLocaleString('id-ID') || 0}`
          ]);
        });
      }
      
      autoTable(doc, {
        startY: yPos,
        head: [['Category', 'Type', 'Amount']],
        body: categoryData,
        theme: 'grid',
        headStyles: { fillColor: [59, 130, 246] },
      });
      
      yPos = doc.lastAutoTable.finalY + 10;
    }
    
    // Monthly breakdown (for yearly report)
    if (reportData.monthly_breakdown && yPos < 250) {
      doc.setFontSize(14);
      doc.text('Monthly Breakdown', 14, yPos);
      yPos += 7;
      
      const monthlyData = reportData.monthly_breakdown.map(month => [
        month.month_name,
        `Rp ${month.total_income?.toLocaleString('id-ID') || 0}`,
        `Rp ${month.total_expense?.toLocaleString('id-ID') || 0}`,
        `Rp ${month.balance?.toLocaleString('id-ID') || 0}`,
      ]);
      
      autoTable(doc, {
        startY: yPos,
        head: [['Month', 'Income', 'Expense', 'Balance']],
        body: monthlyData,
        theme: 'grid',
        headStyles: { fillColor: [59, 130, 246] },
      });
      
      yPos = doc.lastAutoTable.finalY + 10;
    }
    
    // Category analysis
    if ((reportData.income_categories || reportData.expense_categories) && yPos < 250) {
      // Add new page if needed
      if (yPos > 200) {
        doc.addPage();
        yPos = 20;
      }
      
      doc.setFontSize(14);
      doc.text('Category Analysis', 14, yPos);
      yPos += 7;
      
      const categoryData = [];
      
      if (reportData.income_categories) {
        Object.entries(reportData.income_categories).forEach(([category, data]) => {
          categoryData.push([
            category,
            'Income',
            `Rp ${data.total?.toLocaleString('id-ID') || 0}`,
            `${data.percentage || 0}%`
          ]);
        });
      }
      
      if (reportData.expense_categories) {
        Object.entries(reportData.expense_categories).forEach(([category, data]) => {
          categoryData.push([
            category,
            'Expense',
            `Rp ${data.total?.toLocaleString('id-ID') || 0}`,
            `${data.percentage || 0}%`
          ]);
        });
      }
      
      autoTable(doc, {
        startY: yPos,
        head: [['Category', 'Type', 'Total', 'Percentage']],
        body: categoryData,
        theme: 'grid',
        headStyles: { fillColor: [59, 130, 246] },
      });
    }
    
    // Save PDF
    doc.save(filename);
  } catch (error) {
    console.error('Error exporting to PDF:', error);
    throw error;
  }
};

/**
 * Download Excel report
 * @param {number} year - Year for the report
 */
export const downloadExcelReport = async (year = null) => {
  try {
    const params = {};
    if (year) params.year = year;

    const response = await api.get('/finance/reports/yearly/export/excel', {
      params,
      responseType: 'blob'
    });

    // Create blob link to download
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `Financial_Report_${year || new Date().getFullYear()}.xlsx`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  } catch (error) {
    console.error('Error downloading Excel report:', error);
    throw error;
  }
};

/**
 * Download PDF report
 * @param {number} year - Year for the report
 */
export const downloadPDFReport = async (year = null) => {
  try {
    const params = {};
    if (year) params.year = year;

    const response = await api.get('/finance/reports/yearly/export/pdf', {
      params,
      responseType: 'blob'
    });

    // Create blob link to download
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `Financial_Report_${year || new Date().getFullYear()}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  } catch (error) {
    console.error('Error downloading PDF report:', error);
    throw error;
  }
};

export default {
  getMonthlyReport,
  getYearlyReport,
  getCategoryAnalysis,
  exportToPDF,
  downloadExcelReport,
  downloadPDFReport,
};
