import { TrendingUp, TrendingDown, DollarSign, Activity, Award, AlertCircle } from 'lucide-react';
import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import { formatCurrency } from '../../utils/formatters';
import Card from '../common/Card';
import Select from '../common/Select';
import EmptyState from '../common/EmptyState';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

const YearlyReportView = ({ data, selectedYear, onYearChange }) => {
  if (!data) {
    return (
      <EmptyState
        icon={Activity}
        title="Tidak ada data"
        description="Belum ada data transaksi untuk tahun ini"
      />
    );
  }

  const { year, summary, monthly_breakdown, best_month, worst_month } = data;

  // Generate year options (last 5 years)
  const currentYear = new Date().getFullYear();
  const yearOptions = Array.from({ length: 5 }, (_, i) => ({
    value: currentYear - i,
    label: (currentYear - i).toString()
  }));

  // Summary cards data
  const summaryCards = [
    {
      title: 'Total Pemasukan',
      value: summary.total_income,
      icon: TrendingUp,
      color: 'text-green-600',
      bgColor: 'bg-green-50',
    },
    {
      title: 'Total Pengeluaran',
      value: summary.total_expense,
      icon: TrendingDown,
      color: 'text-red-600',
      bgColor: 'bg-red-50',
    },
    {
      title: 'Saldo Tahunan',
      value: summary.balance,
      icon: DollarSign,
      color: 'text-blue-600',
      bgColor: 'bg-blue-50',
    },
    {
      title: 'Tingkat Tabungan',
      value: summary.savings_rate,
      isPercentage: true,
      icon: Activity,
      color: 'text-purple-600',
      bgColor: 'bg-purple-50',
    },
  ];

  // Chart data for monthly breakdown
  const chartData = {
    labels: monthly_breakdown.map(m => m.month_name),
    datasets: [
      {
        label: 'Pemasukan',
        data: monthly_breakdown.map(m => m.total_income),
        backgroundColor: 'rgba(34, 197, 94, 0.8)',
        borderColor: 'rgb(34, 197, 94)',
        borderWidth: 1,
      },
      {
        label: 'Pengeluaran',
        data: monthly_breakdown.map(m => m.total_expense),
        backgroundColor: 'rgba(239, 68, 68, 0.8)',
        borderColor: 'rgb(239, 68, 68)',
        borderWidth: 1,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: `Breakdown Bulanan ${year}`,
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            let label = context.dataset.label || '';
            if (label) {
              label += ': ';
            }
            label += formatCurrency(context.parsed.y);
            return label;
          }
        }
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        ticks: {
          callback: function(value) {
            return formatCurrency(value);
          }
        }
      }
    }
  };

  return (
    <div className="space-y-6">
      {/* Year Selector */}
      <div className="flex flex-col sm:flex-row gap-4 items-end">
        <div className="flex-1">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Tahun
          </label>
          <Select
            value={selectedYear}
            onChange={(e) => onYearChange(Number(e.target.value))}
            options={yearOptions}
          />
        </div>
      </div>

      {/* Year Info */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h3 className="text-lg font-semibold text-blue-900">
          Laporan Tahunan {year}
        </h3>
        <p className="text-sm text-blue-700 mt-1">
          Rata-rata pemasukan bulanan: {formatCurrency(summary.average_monthly_income)} | 
          Rata-rata pengeluaran bulanan: {formatCurrency(summary.average_monthly_expense)}
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {summaryCards.map((card, index) => {
          const Icon = card.icon;
          
          return (
            <Card key={index} className="p-6">
              <div className="flex items-center justify-between">
                <div className="flex-1">
                  <p className="text-sm text-gray-600 mb-1">{card.title}</p>
                  <p className="text-2xl font-bold text-gray-900">
                    {card.isPercentage 
                      ? `${card.value}%` 
                      : formatCurrency(card.value)}
                  </p>
                </div>
                <div className={`${card.bgColor} ${card.color} p-3 rounded-lg`}>
                  <Icon className="w-6 h-6" />
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Best & Worst Month */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card className="p-6 border-2 border-green-200 bg-green-50">
          <div className="flex items-start gap-3">
            <div className="bg-green-500 text-white p-3 rounded-lg">
              <Award className="w-6 h-6" />
            </div>
            <div className="flex-1">
              <h3 className="text-lg font-semibold text-green-900 mb-1">
                Bulan Terbaik
              </h3>
              <p className="text-2xl font-bold text-green-700">
                {best_month.month_name}
              </p>
              <p className="text-sm text-green-600 mt-1">
                Saldo: {formatCurrency(best_month.balance)}
              </p>
            </div>
          </div>
        </Card>

        <Card className="p-6 border-2 border-orange-200 bg-orange-50">
          <div className="flex items-start gap-3">
            <div className="bg-orange-500 text-white p-3 rounded-lg">
              <AlertCircle className="w-6 h-6" />
            </div>
            <div className="flex-1">
              <h3 className="text-lg font-semibold text-orange-900 mb-1">
                Bulan Terburuk
              </h3>
              <p className="text-2xl font-bold text-orange-700">
                {worst_month.month_name}
              </p>
              <p className="text-sm text-orange-600 mt-1">
                Saldo: {formatCurrency(worst_month.balance)}
              </p>
            </div>
          </div>
        </Card>
      </div>

      {/* Monthly Breakdown Chart */}
      <Card className="p-6">
        <div className="h-96">
          <Bar data={chartData} options={chartOptions} />
        </div>
      </Card>

      {/* Monthly Details Table */}
      <Card className="p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          Detail Bulanan
        </h3>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Bulan
                </th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Pemasukan
                </th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Pengeluaran
                </th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Saldo
                </th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Transaksi
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {monthly_breakdown.map((month) => (
                <tr key={month.month} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {month.month_name}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-right text-green-600">
                    {formatCurrency(month.total_income)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-right text-red-600">
                    {formatCurrency(month.total_expense)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-right font-medium text-gray-900">
                    {formatCurrency(month.balance)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-right text-gray-500">
                    {month.transaction_count}
                  </td>
                </tr>
              ))}
            </tbody>
            <tfoot className="bg-gray-50">
              <tr>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-bold text-gray-900">
                  Total
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-right font-bold text-green-600">
                  {formatCurrency(summary.total_income)}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-right font-bold text-red-600">
                  {formatCurrency(summary.total_expense)}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-right font-bold text-gray-900">
                  {formatCurrency(summary.balance)}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-right font-bold text-gray-500">
                  {monthly_breakdown.reduce((sum, m) => sum + m.transaction_count, 0)}
                </td>
              </tr>
            </tfoot>
          </table>
        </div>
      </Card>
    </div>
  );
};

export default YearlyReportView;
