import { TrendingUp, TrendingDown, DollarSign, Activity } from 'lucide-react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { formatCurrency } from '../../utils/formatters';
import Card from '../common/Card';
import Select from '../common/Select';
import EmptyState from '../common/EmptyState';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

const MonthlyReportView = ({ 
  data, 
  selectedYear, 
  selectedMonth, 
  onYearChange, 
  onMonthChange 
}) => {
  if (!data) {
    return (
      <EmptyState
        icon={Activity}
        title="Tidak ada data"
        description="Belum ada data transaksi untuk periode ini"
      />
    );
  }

  const { period, current, previous, changes, savings_rate } = data;

  // Generate year options (last 5 years)
  const currentYear = new Date().getFullYear();
  const yearOptions = Array.from({ length: 5 }, (_, i) => ({
    value: currentYear - i,
    label: (currentYear - i).toString()
  }));

  // Month options
  const monthOptions = [
    { value: 1, label: 'Januari' },
    { value: 2, label: 'Februari' },
    { value: 3, label: 'Maret' },
    { value: 4, label: 'April' },
    { value: 5, label: 'Mei' },
    { value: 6, label: 'Juni' },
    { value: 7, label: 'Juli' },
    { value: 8, label: 'Agustus' },
    { value: 9, label: 'September' },
    { value: 10, label: 'Oktober' },
    { value: 11, label: 'November' },
    { value: 12, label: 'Desember' },
  ];

  // Summary cards data
  const summaryCards = [
    {
      title: 'Total Pemasukan',
      value: current.total_income,
      change: changes.income_change,
      icon: TrendingUp,
      color: 'text-green-600',
      bgColor: 'bg-green-50',
    },
    {
      title: 'Total Pengeluaran',
      value: current.total_expense,
      change: changes.expense_change,
      icon: TrendingDown,
      color: 'text-red-600',
      bgColor: 'bg-red-50',
    },
    {
      title: 'Saldo',
      value: current.balance,
      change: changes.balance_change,
      icon: DollarSign,
      color: 'text-blue-600',
      bgColor: 'bg-blue-50',
    },
    {
      title: 'Tingkat Tabungan',
      value: savings_rate,
      isPercentage: true,
      icon: Activity,
      color: 'text-purple-600',
      bgColor: 'bg-purple-50',
    },
  ];

  // Chart data for comparison
  const chartData = {
    labels: ['Bulan Sebelumnya', 'Bulan Ini'],
    datasets: [
      {
        label: 'Pemasukan',
        data: [previous.total_income, current.total_income],
        borderColor: 'rgb(34, 197, 94)',
        backgroundColor: 'rgba(34, 197, 94, 0.1)',
        fill: true,
        tension: 0.4,
      },
      {
        label: 'Pengeluaran',
        data: [previous.total_expense, current.total_expense],
        borderColor: 'rgb(239, 68, 68)',
        backgroundColor: 'rgba(239, 68, 68, 0.1)',
        fill: true,
        tension: 0.4,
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
        text: 'Perbandingan Bulan Ini vs Bulan Sebelumnya',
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
      {/* Period Selector */}
      <div className="flex flex-col sm:flex-row gap-4">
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
        <div className="flex-1">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Bulan
          </label>
          <Select
            value={selectedMonth}
            onChange={(e) => onMonthChange(Number(e.target.value))}
            options={monthOptions}
          />
        </div>
      </div>

      {/* Period Info */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h3 className="text-lg font-semibold text-blue-900">
          {period.month_name} {period.year}
        </h3>
        <p className="text-sm text-blue-700 mt-1">
          {current.transaction_count} transaksi tercatat
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {summaryCards.map((card, index) => {
          const Icon = card.icon;
          const isPositive = card.change >= 0;
          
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
                  {card.change !== undefined && (
                    <div className={`flex items-center gap-1 mt-2 text-sm ${
                      isPositive ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {isPositive ? (
                        <TrendingUp className="w-4 h-4" />
                      ) : (
                        <TrendingDown className="w-4 h-4" />
                      )}
                      <span>{Math.abs(card.change)}%</span>
                      <span className="text-gray-500">vs bulan lalu</span>
                    </div>
                  )}
                </div>
                <div className={`${card.bgColor} ${card.color} p-3 rounded-lg`}>
                  <Icon className="w-6 h-6" />
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Comparison Chart */}
      <Card className="p-6">
        <div className="h-80">
          <Line data={chartData} options={chartOptions} />
        </div>
      </Card>

      {/* Category Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Income Categories */}
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Pemasukan per Kategori
          </h3>
          {Object.keys(current.income_by_category).length > 0 ? (
            <div className="space-y-3">
              {Object.entries(current.income_by_category).map(([category, amount]) => {
                const percentage = current.total_income > 0 
                  ? (amount / current.total_income) * 100 
                  : 0;
                
                return (
                  <div key={category}>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-gray-700">{category}</span>
                      <span className="font-medium text-gray-900">
                        {formatCurrency(amount)}
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-green-500 h-2 rounded-full transition-all"
                        style={{ width: `${percentage}%` }}
                      />
                    </div>
                    <p className="text-xs text-gray-500 mt-1">
                      {percentage.toFixed(1)}% dari total pemasukan
                    </p>
                  </div>
                );
              })}
            </div>
          ) : (
            <p className="text-gray-500 text-center py-8">
              Tidak ada data pemasukan
            </p>
          )}
        </Card>

        {/* Expense Categories */}
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Pengeluaran per Kategori
          </h3>
          {Object.keys(current.expense_by_category).length > 0 ? (
            <div className="space-y-3">
              {Object.entries(current.expense_by_category).map(([category, amount]) => {
                const percentage = current.total_expense > 0 
                  ? (amount / current.total_expense) * 100 
                  : 0;
                
                return (
                  <div key={category}>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-gray-700">{category}</span>
                      <span className="font-medium text-gray-900">
                        {formatCurrency(amount)}
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-red-500 h-2 rounded-full transition-all"
                        style={{ width: `${percentage}%` }}
                      />
                    </div>
                    <p className="text-xs text-gray-500 mt-1">
                      {percentage.toFixed(1)}% dari total pengeluaran
                    </p>
                  </div>
                );
              })}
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

export default MonthlyReportView;
