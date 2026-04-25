import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import Layout from '../../components/layout/Layout';
import Card from '../../components/common/Card';
import { SummaryCardSkeleton, TransactionSkeleton } from '../../components/common/Skeleton';
import { TrendingUp, TrendingDown, Wallet, Plus, ArrowRight } from 'lucide-react';
import financeService from '../../services/financeService';
import { formatCurrency, formatDate, getTransactionTypeColor } from '../../utils/formatters';

const DashboardPage = () => {
  const { user } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const hasShownToast = useRef(false);

  const [activeTab, setActiveTab] = useState('today'); // 'today' or 'all'
  const [todaySummary, setTodaySummary] = useState(null);
  const [allTimeSummary, setAllTimeSummary] = useState(null);
  const [recentTransactions, setRecentTransactions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Redirect super_admin to merchants page
    if (user?.role === 'super_admin') {
      navigate('/merchants');
      return;
    }

    // Show welcome toast only once on first load
    if (!hasShownToast.current && user?.name) {
      toast.success(`Selamat datang kembali, ${user.name}!`);
      hasShownToast.current = true;
    }
  }, [user?.name, user?.role, toast, navigate]);

  useEffect(() => {
    // Don't load data if super_admin (will be redirected)
    if (user?.role === 'super_admin') {
      return;
    }
    loadDashboardData();
  }, [user?.role]);

  const loadDashboardData = async () => {
    setLoading(true);
    try {
      const today = new Date().toISOString().split('T')[0];

      // Load today's summary
      const todayResponse = await financeService.getSummary({
        start_date: today,
        end_date: today
      });
      setTodaySummary(todayResponse.summary);

      // Load all-time summary
      const allTimeResponse = await financeService.getSummary();
      setAllTimeSummary(allTimeResponse.summary);

      // Load recent transactions (last 5)
      const transactionsResponse = await financeService.getTransactions();
      setRecentTransactions(transactionsResponse.transactions.slice(0, 5));
    } catch (error) {
      console.error('Error loading dashboard data:', error);
      toast.error('Gagal memuat data dashboard');
    } finally {
      setLoading(false);
    }
  };

  const handleAddTransaction = () => {
    navigate('/transactions');
  };

  const handleViewAllTransactions = () => {
    navigate('/transactions');
  };

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-6">
        {/* Welcome Section */}
        <div className="mb-4 sm:mb-6 lg:mb-8">
          <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 mb-1 sm:mb-2">
            Dashboard
          </h1>
          <p className="text-sm sm:text-base text-gray-600">
            {user?.merchant_name ? `${user.merchant_name} - ` : ''}Ringkasan keuangan UMKM Anda
          </p>
        </div>

        {/* Tabs */}
        <div className="mb-4 sm:mb-6">
          <div className="flex gap-2 border-b border-gray-200">
            <button
              onClick={() => setActiveTab('today')}
              className={`px-4 sm:px-6 py-2 sm:py-3 text-sm sm:text-base font-medium transition-colors relative ${
                activeTab === 'today'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              📅 Hari Ini
            </button>
            <button
              onClick={() => setActiveTab('all')}
              className={`px-4 sm:px-6 py-2 sm:py-3 text-sm sm:text-base font-medium transition-colors relative ${
                activeTab === 'all'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              📊 Keseluruhan
            </button>
          </div>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4 lg:gap-6 mb-4 sm:mb-6 lg:mb-8">
          {loading ? (
            <>
              <SummaryCardSkeleton />
              <SummaryCardSkeleton />
              <SummaryCardSkeleton />
            </>
          ) : activeTab === 'today' ? (
            <>
              {/* Today's Cards */}
              <Card className="bg-gradient-to-br from-green-50 to-green-100 border-green-200 hover:shadow-lg transition-shadow">
                <div className="flex items-center justify-between mb-3 sm:mb-4">
                  <div className="p-2 sm:p-3 bg-green-500 rounded-lg">
                    <TrendingUp className="w-5 h-5 sm:w-6 sm:h-6 text-white" />
                  </div>
                  <span className="text-xs font-medium text-green-600 bg-green-100 px-2 py-1 rounded-full">
                    HARI INI
                  </span>
                </div>
                <h3 className="text-xs sm:text-sm font-medium text-gray-600 mb-1">Pemasukan Hari Ini</h3>
                <p className="text-xl sm:text-2xl lg:text-3xl font-bold text-green-600 mb-1">
                  {formatCurrency(todaySummary?.total_income || 0)}
                </p>
                <p className="text-xs text-gray-500">
                  {todaySummary?.income_count || 0} transaksi
                </p>
              </Card>

              <Card className="bg-gradient-to-br from-red-50 to-red-100 border-red-200 hover:shadow-lg transition-shadow">
                <div className="flex items-center justify-between mb-3 sm:mb-4">
                  <div className="p-2 sm:p-3 bg-red-500 rounded-lg">
                    <TrendingDown className="w-5 h-5 sm:w-6 sm:h-6 text-white" />
                  </div>
                  <span className="text-xs font-medium text-red-600 bg-red-100 px-2 py-1 rounded-full">
                    HARI INI
                  </span>
                </div>
                <h3 className="text-xs sm:text-sm font-medium text-gray-600 mb-1">Pengeluaran Hari Ini</h3>
                <p className="text-xl sm:text-2xl lg:text-3xl font-bold text-red-600 mb-1">
                  {formatCurrency(todaySummary?.total_expense || 0)}
                </p>
                <p className="text-xs text-gray-500">
                  {todaySummary?.expense_count || 0} transaksi
                </p>
              </Card>

              <Card className="bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200 hover:shadow-lg transition-shadow sm:col-span-2 lg:col-span-1">
                <div className="flex items-center justify-between mb-3 sm:mb-4">
                  <div className="p-2 sm:p-3 bg-blue-500 rounded-lg">
                    <Wallet className="w-5 h-5 sm:w-6 sm:h-6 text-white" />
                  </div>
                  <span className="text-xs font-medium text-blue-600 bg-blue-100 px-2 py-1 rounded-full">
                    HARI INI
                  </span>
                </div>
                <h3 className="text-xs sm:text-sm font-medium text-gray-600 mb-1">Saldo Hari Ini</h3>
                <p className="text-xl sm:text-2xl lg:text-3xl font-bold text-blue-600 mb-1">
                  {formatCurrency(todaySummary?.balance || 0)}
                </p>
                <p className="text-xs text-gray-500">
                  {todaySummary?.transaction_count || 0} transaksi
                </p>
              </Card>
            </>
          ) : (
            <>
              {/* All Time Cards */}
              <Card className="bg-gradient-to-br from-green-50 to-green-100 border-green-200 hover:shadow-lg transition-shadow">
                <div className="flex items-center justify-between mb-3 sm:mb-4">
                  <div className="p-2 sm:p-3 bg-green-500 rounded-lg">
                    <TrendingUp className="w-5 h-5 sm:w-6 sm:h-6 text-white" />
                  </div>
                  <span className="text-xs font-medium text-green-600 bg-green-100 px-2 py-1 rounded-full">
                    TOTAL
                  </span>
                </div>
                <h3 className="text-xs sm:text-sm font-medium text-gray-600 mb-1">Total Pemasukan</h3>
                <p className="text-xl sm:text-2xl lg:text-3xl font-bold text-green-600 mb-1">
                  {formatCurrency(allTimeSummary?.total_income || 0)}
                </p>
                <p className="text-xs text-gray-500">Total keseluruhan</p>
              </Card>

              <Card className="bg-gradient-to-br from-red-50 to-red-100 border-red-200 hover:shadow-lg transition-shadow">
                <div className="flex items-center justify-between mb-3 sm:mb-4">
                  <div className="p-2 sm:p-3 bg-red-500 rounded-lg">
                    <TrendingDown className="w-5 h-5 sm:w-6 sm:h-6 text-white" />
                  </div>
                  <span className="text-xs font-medium text-red-600 bg-red-100 px-2 py-1 rounded-full">
                    TOTAL
                  </span>
                </div>
                <h3 className="text-xs sm:text-sm font-medium text-gray-600 mb-1">Total Pengeluaran</h3>
                <p className="text-xl sm:text-2xl lg:text-3xl font-bold text-red-600 mb-1">
                  {formatCurrency(allTimeSummary?.total_expense || 0)}
                </p>
                <p className="text-xs text-gray-500">Total keseluruhan</p>
              </Card>

              <Card className="bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200 hover:shadow-lg transition-shadow sm:col-span-2 lg:col-span-1">
                <div className="flex items-center justify-between mb-3 sm:mb-4">
                  <div className="p-2 sm:p-3 bg-blue-500 rounded-lg">
                    <Wallet className="w-5 h-5 sm:w-6 sm:h-6 text-white" />
                  </div>
                  <span className="text-xs font-medium text-blue-600 bg-blue-100 px-2 py-1 rounded-full">
                    TOTAL
                  </span>
                </div>
                <h3 className="text-xs sm:text-sm font-medium text-gray-600 mb-1">Saldo Saat Ini</h3>
                <p className="text-xl sm:text-2xl lg:text-3xl font-bold text-blue-600 mb-1">
                  {formatCurrency(allTimeSummary?.balance || 0)}
                </p>
                <p className="text-xs text-gray-500">
                  {allTimeSummary?.transaction_count || 0} transaksi
                </p>
              </Card>
            </>
          )}
        </div>

        {/* Quick Actions */}
        <div className="mb-4 sm:mb-6 lg:mb-8">
          <h2 className="text-base sm:text-lg font-semibold text-gray-900 mb-3 sm:mb-4">Quick Actions</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 sm:gap-4">
            <button 
              onClick={handleAddTransaction}
              className="flex items-center p-3 sm:p-4 bg-white border-2 border-dashed border-gray-300 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-all group"
            >
              <div className="p-2 sm:p-3 bg-blue-100 rounded-lg group-hover:bg-blue-500 transition-colors flex-shrink-0">
                <Plus className="w-5 h-5 sm:w-6 sm:h-6 text-blue-600 group-hover:text-white" />
              </div>
              <div className="ml-3 sm:ml-4 text-left">
                <h3 className="text-sm font-semibold text-gray-900">Tambah Transaksi</h3>
                <p className="text-xs text-gray-500">Catat pemasukan atau pengeluaran</p>
              </div>
            </button>

            <button className="flex items-center p-3 sm:p-4 bg-white border-2 border-dashed border-gray-300 rounded-lg hover:border-purple-500 hover:bg-purple-50 transition-all group">
              <div className="p-2 sm:p-3 bg-purple-100 rounded-lg group-hover:bg-purple-500 transition-colors flex-shrink-0">
                <Plus className="w-5 h-5 sm:w-6 sm:h-6 text-purple-600 group-hover:text-white" />
              </div>
              <div className="ml-3 sm:ml-4 text-left">
                <h3 className="text-sm font-semibold text-gray-900">Tanya Chatbot</h3>
                <p className="text-xs text-gray-500">Konsultasi keuangan dengan AI</p>
              </div>
            </button>
          </div>
        </div>

        {/* Recent Transactions */}
        <Card className="mb-4 sm:mb-6 lg:mb-8">
          <div className="flex items-center justify-between mb-3 sm:mb-4">
            <h2 className="text-base sm:text-lg font-semibold text-gray-900">
              Transaksi Terbaru
            </h2>
            {recentTransactions.length > 0 && (
              <button
                onClick={handleViewAllTransactions}
                className="text-xs sm:text-sm text-blue-600 hover:text-blue-700 font-medium flex items-center gap-1"
              >
                <span className="hidden sm:inline">Lihat Semua</span>
                <span className="sm:hidden">Semua</span>
                <ArrowRight className="w-3 h-3 sm:w-4 sm:h-4" />
              </button>
            )}
          </div>

          {loading ? (
            <div className="space-y-3">
              {[...Array(3)].map((_, i) => (
                <TransactionSkeleton key={i} />
              ))}
            </div>
          ) : recentTransactions.length === 0 ? (
            <div className="text-center py-6 sm:py-8">
              <p className="text-sm sm:text-base text-gray-500 mb-3 sm:mb-4">Belum ada transaksi</p>
              <button
                onClick={handleAddTransaction}
                className="text-sm sm:text-base text-blue-600 hover:text-blue-700 font-medium"
              >
                Tambah transaksi pertama Anda
              </button>
            </div>
          ) : (
            <div className="space-y-2 sm:space-y-3">
              {recentTransactions.map((transaction) => (
                <div
                  key={transaction._id}
                  className="flex items-center justify-between p-2 sm:p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                >
                  <div className="flex items-center gap-2 sm:gap-3 min-w-0 flex-1">
                    <div className={`p-1.5 sm:p-2 rounded-lg flex-shrink-0 ${
                      transaction.type === 'income' ? 'bg-green-100' : 'bg-red-100'
                    }`}>
                      {transaction.type === 'income' ? (
                        <TrendingUp className="w-4 h-4 sm:w-5 sm:h-5 text-green-600" />
                      ) : (
                        <TrendingDown className="w-4 h-4 sm:w-5 sm:h-5 text-red-600" />
                      )}
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="font-medium text-sm sm:text-base text-gray-900 truncate">{transaction.category}</p>
                      <p className="text-xs sm:text-sm text-gray-500">{formatDate(transaction.date)}</p>
                    </div>
                  </div>
                  <p className={`font-semibold text-sm sm:text-base flex-shrink-0 ml-2 ${getTransactionTypeColor(transaction.type)}`}>
                    {transaction.type === 'income' ? '+' : '-'} {formatCurrency(transaction.amount)}
                  </p>
                </div>
              ))}
            </div>
          )}
        </Card>

      </div>
    </Layout>
  );
};

export default DashboardPage;
