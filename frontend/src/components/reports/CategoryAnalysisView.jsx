import { Pie, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend
} from 'chart.js';
import { formatCurrency } from '../../utils/formatters';
import Card from '../common/Card';
import EmptyState from '../common/EmptyState';
import { PieChart, TrendingUp, TrendingDown } from 'lucide-react';

// Register ChartJS components
ChartJS.register(ArcElement, Tooltip, Legend);

const CategoryAnalysisView = ({ data }) => {
  if (!data) {
    return (
      <EmptyState
        icon={PieChart}
        title="Tidak ada data"
        description="Belum ada data transaksi untuk dianalisis"
      />
    );
  }

  const { period, summary, income_categories, expense_categories, top_categories } = data;

  // Colors for charts
  const incomeColors = [
    'rgba(34, 197, 94, 0.8)',
    'rgba(16, 185, 129, 0.8)',
    'rgba(5, 150, 105, 0.8)',
    'rgba(4, 120, 87, 0.8)',
    'rgba(6, 95, 70, 0.8)',
  ];

  const expenseColors = [
    'rgba(239, 68, 68, 0.8)',
    'rgba(220, 38, 38, 0.8)',
    'rgba(185, 28, 28, 0.8)',
    'rgba(153, 27, 27, 0.8)',
    'rgba(127, 29, 29, 0.8)',
  ];

  // Prepare income chart data
  const incomeChartData = {
    labels: Object.keys(income_categories),
    datasets: [
      {
        data: Object.values(income_categories).map(cat => cat.total),
        backgroundColor: incomeColors,
        borderColor: incomeColors.map(color => color.replace('0.8', '1')),
        borderWidth: 1,
      },
    ],
  };

  // Prepare expense chart data
  const expenseChartData = {
    labels: Object.keys(expense_categories),
    datasets: [
      {
        data: Object.values(expense_categories).map(cat => cat.total),
        backgroundColor: expenseColors,
        borderColor: expenseColors.map(color => color.replace('0.8', '1')),
        borderWidth: 1,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'bottom',
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            const label = context.label || '';
            const value = context.parsed || 0;
            const percentage = context.dataset.data.reduce((a, b) => a + b, 0);
            const percent = ((value / percentage) * 100).toFixed(1);
            return `${label}: ${formatCurrency(value)} (${percent}%)`;
          }
        }
      }
    }
  };

  return (
    <div className="space-y-6">
      {/* Period Info */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h3 className="text-lg font-semibold text-blue-900">
          Analisis Kategori
        </h3>
        <p className="text-sm text-blue-700 mt-1">
          Periode: {new Date(period.start_date).toLocaleDateString('id-ID')} - {new Date(period.end_date).toLocaleDateString('id-ID')} ({period.days} hari)
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Total Pemasukan</p>
              <p className="text-2xl font-bold text-green-600">
                {formatCurrency(summary.total_income)}
              </p>
            </div>
            <div className="bg-green-50 text-green-600 p-3 rounded-lg">
              <TrendingUp className="w-6 h-6" />
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Total Pengeluaran</p>
              <p className="text-2xl font-bold text-red-600">
                {formatCurrency(summary.total_expense)}
              </p>
            </div>
            <div className="bg-red-50 text-red-600 p-3 rounded-lg">
              <TrendingDown className="w-6 h-6" />
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Total Transaksi</p>
              <p className="text-2xl font-bold text-gray-900">
                {summary.transaction_count}
              </p>
            </div>
            <div className="bg-blue-50 text-blue-600 p-3 rounded-lg">
              <PieChart className="w-6 h-6" />
            </div>
          </div>
        </Card>
      </div>

      {/* Top Categories */}
      {(top_categories.income || top_categories.expense) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {top_categories.income && (
            <Card className="p-6 border-2 border-green-200 bg-green-50">
              <h3 className="text-lg font-semibold text-green-900 mb-2">
                Kategori Pemasukan Tertinggi
              </h3>
              <p className="text-2xl font-bold text-green-700">
                {top_categories.income}
              </p>
              <p className="text-sm text-green-600 mt-1">
                {formatCurrency(income_categories[top_categories.income]?.total || 0)} 
                ({income_categories[top_categories.income]?.percentage || 0}%)
              </p>
            </Card>
          )}

          {top_categories.expense && (
            <Card className="p-6 border-2 border-red-200 bg-red-50">
              <h3 className="text-lg font-semibold text-red-900 mb-2">
                Kategori Pengeluaran Tertinggi
              </h3>
              <p className="text-2xl font-bold text-red-700">
                {top_categories.expense}
              </p>
              <p className="text-sm text-red-600 mt-1">
                {formatCurrency(expense_categories[top_categories.expense]?.total || 0)} 
                ({expense_categories[top_categories.expense]?.percentage || 0}%)
              </p>
            </Card>
          )}
        </div>
      )}

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Income Pie Chart */}
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Distribusi Pemasukan
          </h3>
          {Object.keys(income_categories).length > 0 ? (
            <div className="h-80">
              <Pie data={incomeChartData} options={chartOptions} />
            </div>
          ) : (
            <p className="text-gray-500 text-center py-12">
              Tidak ada data pemasukan
            </p>
          )}
        </Card>

        {/* Expense Donut Chart */}
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Distribusi Pengeluaran
          </h3>
          {Object.keys(expense_categories).length > 0 ? (
            <div className="h-80">
              <Doughnut data={expenseChartData} options={chartOptions} />
            </div>
          ) : (
            <p className="text-gray-500 text-center py-12">
              Tidak ada data pengeluaran
            </p>
          )}
        </Card>
      </div>

      {/* Detailed Tables */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Income Categories Table */}
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Detail Kategori Pemasukan
          </h3>
          {Object.keys(income_categories).length > 0 ? (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      Kategori
                    </th>
                    <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                      Total
                    </th>
                    <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                      %
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {Object.entries(income_categories)
                    .sort((a, b) => b[1].total - a[1].total)
                    .map(([category, data]) => (
                      <tr key={category} className="hover:bg-gray-50">
                        <td className="px-4 py-3 text-sm text-gray-900">
                          {category}
                        </td>
                        <td className="px-4 py-3 text-sm text-right text-green-600 font-medium">
                          {formatCurrency(data.total)}
                        </td>
                        <td className="px-4 py-3 text-sm text-right text-gray-600">
                          {data.percentage}%
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="text-gray-500 text-center py-8">
              Tidak ada data pemasukan
            </p>
          )}
        </Card>

        {/* Expense Categories Table */}
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Detail Kategori Pengeluaran
          </h3>
          {Object.keys(expense_categories).length > 0 ? (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      Kategori
                    </th>
                    <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                      Total
                    </th>
                    <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                      %
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {Object.entries(expense_categories)
                    .sort((a, b) => b[1].total - a[1].total)
                    .map(([category, data]) => (
                      <tr key={category} className="hover:bg-gray-50">
                        <td className="px-4 py-3 text-sm text-gray-900">
                          {category}
                        </td>
                        <td className="px-4 py-3 text-sm text-right text-red-600 font-medium">
                          {formatCurrency(data.total)}
                        </td>
                        <td className="px-4 py-3 text-sm text-right text-gray-600">
                          {data.percentage}%
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="text-gray-500 text-center py-8">
              Tidak ada data pengeluaran
            </p>
          )}
        </Card>
      </div>
    </div>
  );
};

export default CategoryAnalysisView;
