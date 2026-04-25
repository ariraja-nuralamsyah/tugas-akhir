import { useState, useEffect } from 'react';
import { Calendar, Download, FileText, TrendingUp, TrendingDown } from 'lucide-react';
import { LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import Layout from '../../components/layout/Layout';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import { useToast } from '../../context/ToastContext';
import { getYearlyReport, downloadExcelReport, downloadPDFReport } from '../../services/reportService';

const ReportsPage = () => {
  const [loading, setLoading] = useState(false);
  const [yearlyData, setYearlyData] = useState(null);
  const [selectedYear, setSelectedYear] = useState(new Date().getFullYear());
  const [downloading, setDownloading] = useState(false);
  const toast = useToast();

  // Fetch yearly report
  useEffect(() => {
    fetchData();
  }, [selectedYear]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const response = await getYearlyReport(selectedYear);
      setYearlyData(response.data);
    } catch (error) {
      toast.error('Gagal memuat data laporan');
      console.error('Error fetching report:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('id-ID', {
      style: 'currency',
      currency: 'IDR',
      minimumFractionDigits: 0
    }).format(amount);
  };

  const formatCurrencyShort = (amount) => {
    if (amount >= 1000000000) {
      return `Rp ${(amount / 1000000000).toFixed(1)}M`;
    } else if (amount >= 1000000) {
      return `Rp ${(amount / 1000000).toFixed(1)}jt`;
    } else if (amount >= 1000) {
      return `Rp ${(amount / 1000).toFixed(0)}rb`;
    }
    return formatCurrency(amount);
  };

  const years = Array.from({ length: 5 }, (_, i) => new Date().getFullYear() - i);

  // Colors for charts
  const COLORS = ['#10b981', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#14b8a6', '#f97316'];

  // Prepare data for monthly line chart
  const monthlyChartData = yearlyData?.monthly_breakdown?.map(month => ({
    name: month.month_name?.substring(0, 3) || '',
    pemasukan: month.total_income || 0,
    pengeluaran: month.total_expense || 0,
  })) || [];

  // Prepare data for income pie chart
  const incomeChartData = yearlyData?.income_by_category ? 
    Object.entries(yearlyData.income_by_category).map(([name, value]) => ({
      name,
      value: value || 0
    })) : [];

  // Prepare data for expense pie chart
  const expenseChartData = yearlyData?.expense_by_category ? 
    Object.entries(yearlyData.expense_by_category).map(([name, value]) => ({
      name,
      value: value || 0
    })) : [];

  // Calculate percentages for tables
  const totalIncome = incomeChartData.reduce((sum, item) => sum + item.value, 0);
  const totalExpense = expenseChartData.reduce((sum, item) => sum + item.value, 0);

  const handleDownloadExcel = async () => {
    if (!yearlyData) {
      toast.error('Tidak ada data untuk didownload');
      return;
    }

    try {
      setDownloading(true);
      await downloadExcelReport(selectedYear);
      toast.success('Excel berhasil didownload');
    } catch (error) {
      console.error('Error downloading Excel:', error);
      toast.error('Gagal download Excel');
    } finally {
      setDownloading(false);
    }
  };

  const handleDownloadPDF = async () => {
    if (!yearlyData) {
      toast.error('Tidak ada data untuk didownload');
      return;
    }

    try {
      setDownloading(true);
      await downloadPDFReport(selectedYear);
      toast.success('PDF berhasil didownload');
    } catch (error) {
      console.error('Error downloading PDF:', error);
      toast.error('Gagal download PDF');
    } finally {
      setDownloading(false);
    }
  };

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-6 space-y-4 sm:space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold text-gray-900">Laporan Keuangan Tahunan</h1>
            <p className="text-sm sm:text-base text-gray-600 mt-1">Ringkasan keuangan per tahun</p>
          </div>

          {yearlyData && (
            <div className="flex flex-col sm:flex-row gap-2">
              <Button
                onClick={handleDownloadExcel}
                variant="primary"
                disabled={downloading}
                className="flex items-center justify-center gap-2 w-full sm:w-auto text-sm sm:text-base"
              >
                <Download className="w-4 h-4" />
                {downloading ? 'Downloading...' : 'Download Excel'}
              </Button>
              <Button
                onClick={handleDownloadPDF}
                variant="secondary"
                disabled={downloading}
                className="flex items-center justify-center gap-2 w-full sm:w-auto text-sm sm:text-base"
              >
                <FileText className="w-4 h-4" />
                {downloading ? 'Downloading...' : 'Download PDF'}
              </Button>
            </div>
          )}
        </div>

        {/* Year Selector */}
        <Card>
          <div className="p-3 sm:p-4">
            <div className="flex items-center gap-2 mb-3">
              <Calendar className="w-4 h-4 sm:w-5 sm:h-5 text-gray-400" />
              <span className="text-sm sm:text-base font-medium text-gray-700">Pilih Tahun</span>
            </div>
            <select
              value={selectedYear}
              onChange={(e) => setSelectedYear(Number(e.target.value))}
              className="w-full sm:w-48 px-2 sm:px-3 py-1.5 sm:py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              {years.map((year) => (
                <option key={year} value={year}>
                  {year}
                </option>
              ))}
            </select>
          </div>
        </Card>

        {/* Loading State */}
        {loading && (
          <div className="flex justify-center py-12">
            <Loading size="lg" />
          </div>
        )}

        {/* Report Content */}
        {!loading && yearlyData && (
          <>
            {/* Summary Cards */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
              {/* Income Card */}
              <Card>
                <div className="p-3 sm:p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs sm:text-sm text-gray-600">Total Pemasukan</span>
                    <TrendingUp className="w-4 h-4 sm:w-5 sm:h-5 text-green-500" />
                  </div>
                  <p className="text-xl sm:text-2xl font-bold text-green-600">
                    {formatCurrency(yearlyData.summary?.total_income || 0)}
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    {yearlyData.summary?.income_count || 0} transaksi
                  </p>
                </div>
              </Card>

              {/* Expense Card */}
              <Card>
                <div className="p-3 sm:p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs sm:text-sm text-gray-600">Total Pengeluaran</span>
                    <TrendingDown className="w-4 h-4 sm:w-5 sm:h-5 text-red-500" />
                  </div>
                  <p className="text-xl sm:text-2xl font-bold text-red-600">
                    {formatCurrency(yearlyData.summary?.total_expense || 0)}
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    {yearlyData.summary?.expense_count || 0} transaksi
                  </p>
                </div>
              </Card>

              {/* Balance Card */}
              <Card>
                <div className="p-3 sm:p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs sm:text-sm text-gray-600">Saldo</span>
                  </div>
                  <p className={`text-xl sm:text-2xl font-bold ${
                    (yearlyData.summary?.balance || 0) >= 0 ? 'text-blue-600' : 'text-red-600'
                  }`}>
                    {formatCurrency(yearlyData.summary?.balance || 0)}
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    Savings Rate: {yearlyData.summary?.savings_rate || 0}%
                  </p>
                </div>
              </Card>

              {/* Total Transactions Card */}
              <Card>
                <div className="p-3 sm:p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs sm:text-sm text-gray-600">Total Transaksi</span>
                  </div>
                  <p className="text-xl sm:text-2xl font-bold text-gray-900">
                    {yearlyData.summary?.transaction_count || 0}
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    Semua transaksi
                  </p>
                </div>
              </Card>
            </div>

            {/* Highest Income/Expense Month Cards */}
            <div className="grid grid-cols-2 gap-3 sm:gap-4">
              {/* Highest Income Month */}
              {yearlyData.highest_income_month && (
                <Card>
                  <div className="p-3 sm:p-4">
                    <div className="flex items-center gap-2 mb-2">
                      <TrendingUp className="w-5 h-5 text-green-500" />
                      <span className="text-sm font-medium text-gray-700">Pemasukan Terbesar</span>
                    </div>
                    <p className="text-lg font-bold text-gray-900">
                      {yearlyData.highest_income_month.month_name}
                    </p>
                    <p className="text-xl font-bold text-green-600 mt-1">
                      {formatCurrency(yearlyData.highest_income_month.amount)}
                    </p>
                  </div>
                </Card>
              )}

              {/* Highest Expense Month */}
              {yearlyData.highest_expense_month && (
                <Card>
                  <div className="p-3 sm:p-4">
                    <div className="flex items-center gap-2 mb-2">
                      <TrendingDown className="w-5 h-5 text-red-500" />
                      <span className="text-sm font-medium text-gray-700">Pengeluaran Terbesar</span>
                    </div>
                    <p className="text-lg font-bold text-gray-900">
                      {yearlyData.highest_expense_month.month_name}
                    </p>
                    <p className="text-xl font-bold text-red-600 mt-1">
                      {formatCurrency(yearlyData.highest_expense_month.amount)}
                    </p>
                  </div>
                </Card>
              )}
            </div>

            {/* Monthly Trend Chart */}
            {monthlyChartData.length > 0 && (
              <Card>
                <div className="p-3 sm:p-4">
                  <h3 className="text-base sm:text-lg font-semibold text-gray-900 mb-3 sm:mb-4">
                    Trend Bulanan
                  </h3>
                  <div className="w-full h-64 sm:h-80">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={monthlyChartData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis 
                          dataKey="name" 
                          tick={{ fontSize: 12 }}
                        />
                        <YAxis 
                          tick={{ fontSize: 12 }}
                          tickFormatter={formatCurrencyShort}
                        />
                        <Tooltip 
                          formatter={(value) => formatCurrency(value)}
                          contentStyle={{ fontSize: '12px' }}
                        />
                        <Legend 
                          wrapperStyle={{ fontSize: '12px' }}
                        />
                        <Line 
                          type="monotone" 
                          dataKey="pemasukan" 
                          stroke="#10b981" 
                          strokeWidth={2}
                          name="Pemasukan"
                        />
                        <Line 
                          type="monotone" 
                          dataKey="pengeluaran" 
                          stroke="#ef4444" 
                          strokeWidth={2}
                          name="Pengeluaran"
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              </Card>
            )}

            {/* Category Breakdown Charts */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-3 sm:gap-4">
              {/* Income Pie Chart */}
              {incomeChartData.length > 0 && (
                <Card>
                  <div className="p-3 sm:p-4">
                    <h3 className="text-base sm:text-lg font-semibold text-gray-900 mb-3 sm:mb-4">
                      Pemasukan per Kategori
                    </h3>
                    <div className="w-full h-64 sm:h-80">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={incomeChartData}
                            cx="50%"
                            cy="50%"
                            labelLine={false}
                            label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                            outerRadius={80}
                            fill="#8884d8"
                            dataKey="value"
                          >
                            {incomeChartData.map((entry, index) => (
                              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                            ))}
                          </Pie>
                          <Tooltip formatter={(value) => formatCurrency(value)} />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                </Card>
              )}

              {/* Expense Pie Chart */}
              {expenseChartData.length > 0 && (
                <Card>
                  <div className="p-3 sm:p-4">
                    <h3 className="text-base sm:text-lg font-semibold text-gray-900 mb-3 sm:mb-4">
                      Pengeluaran per Kategori
                    </h3>
                    <div className="w-full h-64 sm:h-80">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={expenseChartData}
                            cx="50%"
                            cy="50%"
                            labelLine={false}
                            label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                            outerRadius={80}
                            fill="#8884d8"
                            dataKey="value"
                          >
                            {expenseChartData.map((entry, index) => (
                              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                            ))}
                          </Pie>
                          <Tooltip formatter={(value) => formatCurrency(value)} />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                </Card>
              )}
            </div>

            {/* Income Table */}
            {incomeChartData.length > 0 && (
              <Card>
                <div className="p-3 sm:p-4">
                  <h3 className="text-base sm:text-lg font-semibold text-gray-900 mb-3 sm:mb-4">
                    Detail Pemasukan per Kategori
                  </h3>
                  <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-gray-200">
                      <thead className="bg-gray-50">
                        <tr>
                          <th className="px-3 sm:px-6 py-2 sm:py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Kategori
                          </th>
                          <th className="px-3 sm:px-6 py-2 sm:py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Total
                          </th>
                          <th className="px-3 sm:px-6 py-2 sm:py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Persentase
                          </th>
                        </tr>
                      </thead>
                      <tbody className="bg-white divide-y divide-gray-200">
                        {incomeChartData.map((item, index) => (
                          <tr key={index} className="hover:bg-gray-50">
                            <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm font-medium text-gray-900">
                              {item.name}
                            </td>
                            <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-right text-green-600 font-semibold">
                              {formatCurrency(item.value)}
                            </td>
                            <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-right text-gray-500">
                              {((item.value / totalIncome) * 100).toFixed(1)}%
                            </td>
                          </tr>
                        ))}
                        <tr className="bg-gray-50 font-bold">
                          <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-gray-900">
                            Total
                          </td>
                          <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-right text-green-600">
                            {formatCurrency(totalIncome)}
                          </td>
                          <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-right text-gray-900">
                            100%
                          </td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>
              </Card>
            )}

            {/* Top Selling Products Table */}
            {yearlyData.top_products && yearlyData.top_products.length > 0 && (
              <Card>
                <div className="p-3 sm:p-4">
                  <h3 className="text-base sm:text-lg font-semibold text-gray-900 mb-3 sm:mb-4">
                    🏆 Top 10 Produk Terlaris
                  </h3>
                  <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-gray-200">
                      <thead className="bg-gray-50">
                        <tr>
                          <th className="px-3 sm:px-6 py-2 sm:py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Rank
                          </th>
                          <th className="px-3 sm:px-6 py-2 sm:py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Produk
                          </th>
                          <th className="px-3 sm:px-6 py-2 sm:py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Qty Terjual
                          </th>
                          <th className="px-3 sm:px-6 py-2 sm:py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Revenue
                          </th>
                          <th className="px-3 sm:px-6 py-2 sm:py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Transaksi
                          </th>
                        </tr>
                      </thead>
                      <tbody className="bg-white divide-y divide-gray-200">
                        {yearlyData.top_products.map((product, index) => (
                          <tr key={product.product_id} className="hover:bg-gray-50">
                            <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-gray-900">
                              <span className={`inline-flex items-center justify-center w-6 h-6 rounded-full text-xs font-bold ${
                                index === 0 ? 'bg-yellow-100 text-yellow-800' :
                                index === 1 ? 'bg-gray-100 text-gray-800' :
                                index === 2 ? 'bg-orange-100 text-orange-800' :
                                'bg-blue-50 text-blue-800'
                              }`}>
                                {index + 1}
                              </span>
                            </td>
                            <td className="px-3 sm:px-6 py-2 sm:py-4 text-xs sm:text-sm font-medium text-gray-900">
                              {product.product_name}
                            </td>
                            <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-right text-gray-600">
                              {product.quantity_sold}
                            </td>
                            <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-right text-green-600 font-semibold">
                              {formatCurrency(product.revenue)}
                            </td>
                            <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-right text-gray-500">
                              {product.transaction_count}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </Card>
            )}

            {/* Expense Table */}
            {expenseChartData.length > 0 && (
              <Card>
                <div className="p-3 sm:p-4">
                  <h3 className="text-base sm:text-lg font-semibold text-gray-900 mb-3 sm:mb-4">
                    Detail Pengeluaran per Kategori
                  </h3>
                  <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-gray-200">
                      <thead className="bg-gray-50">
                        <tr>
                          <th className="px-3 sm:px-6 py-2 sm:py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Kategori
                          </th>
                          <th className="px-3 sm:px-6 py-2 sm:py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Total
                          </th>
                          <th className="px-3 sm:px-6 py-2 sm:py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Persentase
                          </th>
                        </tr>
                      </thead>
                      <tbody className="bg-white divide-y divide-gray-200">
                        {expenseChartData.map((item, index) => (
                          <tr key={index} className="hover:bg-gray-50">
                            <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm font-medium text-gray-900">
                              {item.name}
                            </td>
                            <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-right text-red-600 font-semibold">
                              {formatCurrency(item.value)}
                            </td>
                            <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-right text-gray-500">
                              {((item.value / totalExpense) * 100).toFixed(1)}%
                            </td>
                          </tr>
                        ))}
                        <tr className="bg-gray-50 font-bold">
                          <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-gray-900">
                            Total
                          </td>
                          <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-right text-red-600">
                            {formatCurrency(totalExpense)}
                          </td>
                          <td className="px-3 sm:px-6 py-2 sm:py-4 whitespace-nowrap text-xs sm:text-sm text-right text-gray-900">
                            100%
                          </td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>
              </Card>
            )}
          </>
        )}

        {/* Empty State */}
        {!loading && !yearlyData && (
          <Card>
            <div className="p-8 sm:p-12 text-center">
              <p className="text-sm sm:text-base text-gray-500">Tidak ada data untuk tahun ini</p>
            </div>
          </Card>
        )}
      </div>
    </Layout>
  );
};

export default ReportsPage;
