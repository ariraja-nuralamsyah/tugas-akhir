import React, { useState, useEffect } from 'react';
import { Plus, Filter, TrendingUp, TrendingDown, Edit2, Trash2, Eye, ShoppingCart, ChevronDown } from 'lucide-react';
import Layout from '../../components/layout/Layout';
import Button from '../../components/common/Button';
import Card from '../../components/common/Card';
import Select from '../../components/common/Select';
import DateRangePicker from '../../components/common/DateRangePicker';
import EmptyState from '../../components/common/EmptyState';
import { TransactionSkeleton } from '../../components/common/Skeleton';
import ConfirmDialog from '../../components/common/ConfirmDialog';
import TransactionForm from '../../components/finance/TransactionForm';
import TransactionDetailModal from '../../components/finance/TransactionDetailModal';
import ProtectedComponent from '../../components/common/ProtectedComponent';
import financeService from '../../services/financeService';
import salesService from '../../services/salesService';
import * as categoryService from '../../services/categoryService';
import { useToast } from '../../context/ToastContext';
import { 
  formatCurrency, 
  formatDate, 
  getTransactionTypeColor
} from '../../utils/formatters';

const TransactionListPage = () => {
  const toast = useToast();
  const [transactions, setTransactions] = useState([]);
  const [categories, setCategories] = useState({ income: [], expense: [] });
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingTransaction, setEditingTransaction] = useState(null);
  const [deletingId, setDeletingId] = useState(null);
  const [showFilters, setShowFilters] = useState(false);
  const [showDetailModal, setShowDetailModal] = useState(false);
  const [selectedTransaction, setSelectedTransaction] = useState(null);
  
  // Expandable rows state
  const [expandedRows, setExpandedRows] = useState([]);
  const [transactionDetails, setTransactionDetails] = useState({});
  const [loadingDetails, setLoadingDetails] = useState({});
  
  // Date range state
  const [dateRange, setDateRange] = useState({
    startDate: null,
    endDate: null
  });
  
  // Filters
  const [filters, setFilters] = useState({
    type: '',
    category: '',
    start_date: null,
    end_date: null
  });

  // Load categories
  useEffect(() => {
    loadCategories();
  }, []);

  // Load transactions
  useEffect(() => {
    loadTransactions();
  }, [filters]);

  const loadCategories = async () => {
    try {
      // Load categories from database (only active categories)
      const response = await categoryService.getCategories(null, false);
      
      if (response.success && response.data) {
        // Transform from database format to TransactionForm format
        const transformedCategories = {
          income: response.data
            .filter(cat => cat.type === 'income' && cat.is_active)
            .map(cat => cat.name),
          expense: response.data
            .filter(cat => cat.type === 'expense' && cat.is_active)
            .map(cat => cat.name)
        };
        
        setCategories(transformedCategories);
      }
    } catch (error) {
      console.error('Error loading categories:', error);
      // Fallback to empty categories
      setCategories({ income: [], expense: [] });
    }
  };

  const loadTransactions = async () => {
    setLoading(true);
    try {
      const response = await financeService.getTransactions(filters);
      setTransactions(response.transactions || []);
    } catch (error) {
      toast.error('Gagal memuat transaksi');
      console.error('Error loading transactions:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleViewDetail = (transaction) => {
    setSelectedTransaction(transaction);
    setShowDetailModal(true);
  };

  const handleAddTransaction = () => {
    setEditingTransaction(null);
    setShowForm(true);
  };

  const handleEditTransaction = (transaction) => {
    setEditingTransaction(transaction);
    setShowForm(true);
  };

  const handleDeleteClick = (id) => {
    setDeletingId(id);
  };

  const handleDeleteConfirm = async () => {
    try {
      await financeService.deleteTransaction(deletingId);
      toast.success('Transaksi berhasil dihapus');
      loadTransactions();
    } catch (error) {
      toast.error('Gagal menghapus transaksi');
      console.error('Error deleting transaction:', error);
    } finally {
      setDeletingId(null);
    }
  };

  const handleSubmitTransaction = async (data) => {
    try {
      if (editingTransaction) {
        await financeService.updateTransaction(editingTransaction._id || editingTransaction.id, data);
        toast.success('Transaksi berhasil diupdate');
      } else {
        await financeService.createTransaction(data);
        toast.success('Transaksi berhasil ditambahkan');
      }
      loadTransactions();
    } catch (error) {
      toast.error(editingTransaction ? 'Gagal mengupdate transaksi' : 'Gagal menambahkan transaksi');
      throw error;
    }
  };

  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleDateRangeChange = ({ startDate, endDate }) => {
    setDateRange({ startDate, endDate });
    setFilters(prev => ({
      ...prev,
      start_date: startDate?.toISOString(),
      end_date: endDate?.toISOString()
    }));
  };

  const handleClearDateRange = () => {
    setDateRange({ startDate: null, endDate: null });
    setFilters(prev => ({
      ...prev,
      start_date: null,
      end_date: null
    }));
  };

  const handleClearFilters = () => {
    setDateRange({ startDate: null, endDate: null });
    setFilters({
      type: '',
      category: '',
      start_date: null,
      end_date: null
    });
  };

  // Handle row click for expandable details
  const handleRowClick = async (transaction) => {
    // If no details, do nothing
    if (!transaction.has_details) return;
    
    const transactionId = transaction._id || transaction.id;
    
    // Toggle in array
    if (expandedRows.includes(transactionId)) {
      // Collapse: remove from array
      setExpandedRows(expandedRows.filter(id => id !== transactionId));
    } else {
      // Expand: add to array
      setExpandedRows([...expandedRows, transactionId]);
      
      // Load details if not cached
      if (!transactionDetails[transactionId]) {
        setLoadingDetails(prev => ({ ...prev, [transactionId]: true }));
        try {
          const response = await salesService.getTransactionDetails(transactionId);
          // API returns { status, data, count } - use data array
          setTransactionDetails(prev => ({ ...prev, [transactionId]: response.data || response.details || [] }));
        } catch (error) {
          toast.error('Gagal memuat detail transaksi');
          console.error('Error loading transaction details:', error);
          // Remove from expanded if failed to load
          setExpandedRows(expandedRows.filter(id => id !== transactionId));
        } finally {
          setLoadingDetails(prev => ({ ...prev, [transactionId]: false }));
        }
      }
    }
  };

  // Check if row is expanded
  const isExpanded = (transactionId) => {
    return expandedRows.includes(transactionId);
  };

  const hasActiveFilters = filters.type || filters.category || filters.start_date || filters.end_date;

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-6">
        {/* Header */}
        <div className="mb-4 sm:mb-6">
          <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 mb-1 sm:mb-2">
            Transaksi Keuangan
          </h1>
          <p className="text-sm sm:text-base text-gray-600">
            Kelola semua transaksi pemasukan dan pengeluaran
          </p>
        </div>

        {/* Actions */}
        <div className="flex flex-col sm:flex-row gap-2 sm:gap-3 mb-4 sm:mb-6">
          <Button
            onClick={handleAddTransaction}
            variant="primary"
            className="flex items-center justify-center gap-2 w-full sm:w-auto"
          >
            <Plus className="w-4 h-4" />
            <span className="text-sm sm:text-base">Tambah Transaksi</span>
          </Button>
          
          <Button
            onClick={() => setShowFilters(!showFilters)}
            variant="outline"
            className="flex items-center justify-center gap-2 w-full sm:w-auto"
          >
            <Filter className="w-4 h-4" />
            <span className="text-sm sm:text-base">Filter</span>
            {hasActiveFilters && (
              <span className="ml-1 px-2 py-0.5 bg-blue-100 text-blue-600 text-xs rounded-full">
                {Object.values(filters).filter(Boolean).length}
              </span>
            )}
          </Button>
        </div>

        {/* Filters */}
        {showFilters && (
          <Card className="mb-4 sm:mb-6 animate-fade-in">
            <div className="space-y-4">
              {/* Date Range Filter */}
              <div>
                <h3 className="text-sm sm:text-base font-medium text-gray-700 mb-2 sm:mb-3">Periode Tanggal</h3>
                <DateRangePicker
                  startDate={dateRange.startDate}
                  endDate={dateRange.endDate}
                  onChange={handleDateRangeChange}
                  onClear={handleClearDateRange}
                />
              </div>

              {/* Type and Category Filters */}
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4">
                <Select
                  label="Tipe"
                  name="type"
                  value={filters.type}
                  onChange={handleFilterChange}
                  options={[
                    { value: 'income', label: 'Pemasukan' },
                    { value: 'expense', label: 'Pengeluaran' }
                  ]}
                  placeholder="Semua tipe"
                />

                <Select
                  label="Kategori"
                  name="category"
                  value={filters.category}
                  onChange={handleFilterChange}
                  options={
                    filters.type === 'income'
                      ? categories.income.map(cat => ({ value: cat, label: cat }))
                      : filters.type === 'expense'
                      ? categories.expense.map(cat => ({ value: cat, label: cat }))
                      : [
                          ...categories.income.map(cat => ({ value: cat, label: cat })),
                          ...categories.expense.map(cat => ({ value: cat, label: cat }))
                        ]
                  }
                  placeholder="Semua kategori"
                />

                <div className="flex items-end sm:col-span-2 lg:col-span-1">
                  <Button
                    onClick={handleClearFilters}
                    variant="outline"
                    className="w-full text-sm sm:text-base"
                    disabled={!hasActiveFilters}
                  >
                    Reset Filter
                  </Button>
                </div>
              </div>
            </div>
          </Card>
        )}

        {/* Transaction List */}
        <Card>
          <div className="flex items-center justify-between mb-3 sm:mb-4">
            <h2 className="text-base sm:text-lg font-semibold text-gray-900">
              Daftar Transaksi ({transactions.length})
            </h2>
          </div>

          {loading ? (
            <div className="space-y-3">
              {[...Array(5)].map((_, i) => (
                <TransactionSkeleton key={i} />
              ))}
            </div>
          ) : transactions.length === 0 ? (
            <EmptyState
              title="Belum ada transaksi"
              description={hasActiveFilters ? "Tidak ada transaksi yang sesuai dengan filter" : "Mulai tambahkan transaksi pertama Anda"}
              actionLabel={!hasActiveFilters ? "Tambah Transaksi" : undefined}
              onAction={!hasActiveFilters ? handleAddTransaction : undefined}
            />
          ) : (
            <>
              {/* Desktop: Table View */}
              <div className="hidden md:block overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Tanggal
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Tipe
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Kategori
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Deskripsi
                    </th>
                    <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Jumlah
                    </th>
                    <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Aksi
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {transactions.map((transaction) => {
                    const transactionId = transaction._id || transaction.id;
                    const expanded = isExpanded(transactionId);
                    
                    return (
                    <React.Fragment key={transactionId}>
                    <tr
                      onClick={() => handleRowClick(transaction)}
                      className={`transition-colors ${
                        transaction.has_details ? 'cursor-pointer hover:bg-gray-50' : ''
                      }`}
                    >
                      {/* Date */}
                      <td className="px-4 py-3 whitespace-nowrap">
                        <div className="text-sm text-gray-900">{formatDate(transaction.date)}</div>
                        {transaction.created_by_name && (
                          <div className="text-xs text-gray-400">{transaction.created_by_name}</div>
                        )}
                      </td>

                      {/* Type */}
                      <td className="px-4 py-3 whitespace-nowrap">
                        <div className="flex items-center gap-2">
                          {transaction.type === 'income' ? (
                            <TrendingUp className="w-4 h-4 text-green-600" />
                          ) : (
                            <TrendingDown className="w-4 h-4 text-red-600" />
                          )}
                          <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
                            transaction.type === 'income' 
                              ? 'bg-green-100 text-green-800' 
                              : 'bg-red-100 text-red-800'
                          }`}>
                            {transaction.type === 'income' ? 'Pemasukan' : 'Pengeluaran'}
                          </span>
                        </div>
                        {/* POS Badge */}
                        {transaction.has_details && (
                          <div className="flex items-center gap-1 mt-1">
                            <ShoppingCart className="w-3 h-3 text-blue-600" />
                            <span className="text-xs text-blue-600 font-medium">
                              POS ({transaction.detail_count || 0})
                            </span>
                          </div>
                        )}
                      </td>

                      {/* Category */}
                      <td className="px-4 py-3">
                        <div className="text-sm font-medium text-gray-900">{transaction.category}</div>
                      </td>

                      {/* Description */}
                      <td className="px-4 py-3">
                        <div className="text-sm text-gray-600 max-w-xs truncate">
                          {transaction.description || '-'}
                        </div>
                      </td>

                      {/* Amount */}
                      <td className="px-4 py-3 whitespace-nowrap text-right">
                        <span className={`text-sm font-bold ${getTransactionTypeColor(transaction.type)}`}>
                          {transaction.type === 'income' ? '+' : '-'} {formatCurrency(transaction.amount)}
                        </span>
                      </td>

                      {/* Actions */}
                      <td className="px-4 py-3 whitespace-nowrap text-center">
                        <div className="flex items-center justify-center gap-2">
                          {/* Chevron for expandable rows - always reserve space */}
                          <div className="w-4 h-4 flex items-center justify-center flex-shrink-0">
                            {transaction.has_details ? (
                              <ChevronDown 
                                className={`w-4 h-4 text-gray-400 transition-transform ${
                                  expanded ? 'rotate-180' : ''
                                }`}
                              />
                            ) : (
                              <div className="w-4 h-4" />
                            )}
                          </div>
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              handleViewDetail(transaction);
                            }}
                            className="p-1.5 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
                            title="Lihat Detail"
                            type="button"
                          >
                            <Eye className="w-4 h-4" />
                          </button>

                          <ProtectedComponent permission="transaction:update">
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                handleEditTransaction(transaction);
                              }}
                              className="p-1.5 text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                              title="Edit"
                              type="button"
                            >
                              <Edit2 className="w-4 h-4" />
                            </button>
                          </ProtectedComponent>

                          <ProtectedComponent permission="transaction:delete">
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                handleDeleteClick(transaction._id || transaction.id);
                              }}
                              className="p-1.5 text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                              title="Hapus"
                              type="button"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </ProtectedComponent>
                        </div>
                      </td>
                    </tr>
                    
                    {/* Expanded Details Row */}
                    {expanded && (
                      <tr>
                        <td colSpan="6" className="px-4 py-0">
                          <div className="py-4 bg-gray-50 animate-fade-in">
                            {loadingDetails[transactionId] ? (
                              <div className="flex items-center justify-center py-8">
                                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                                <span className="ml-3 text-sm text-gray-600">Memuat detail...</span>
                              </div>
                            ) : transactionDetails[transactionId] && transactionDetails[transactionId].length > 0 ? (
                              <div className="overflow-x-auto">
                                <table className="min-w-full">
                                  <thead>
                                    <tr className="border-b border-gray-200">
                                      <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Produk</th>
                                      <th className="px-4 py-2 text-right text-xs font-medium text-gray-500 uppercase">Harga</th>
                                      <th className="px-4 py-2 text-center text-xs font-medium text-gray-500 uppercase">Qty</th>
                                      <th className="px-4 py-2 text-right text-xs font-medium text-gray-500 uppercase">Subtotal</th>
                                    </tr>
                                  </thead>
                                  <tbody>
                                    {transactionDetails[transactionId].map((detail, idx) => (
                                      <tr key={idx} className="border-b border-gray-100">
                                        <td className="px-4 py-2 text-sm text-gray-900">{detail.product_name}</td>
                                        <td className="px-4 py-2 text-sm text-gray-600 text-right">{formatCurrency(detail.product_price)}</td>
                                        <td className="px-4 py-2 text-sm text-gray-600 text-center">{detail.quantity}</td>
                                        <td className="px-4 py-2 text-sm font-medium text-gray-900 text-right">{formatCurrency(detail.subtotal)}</td>
                                      </tr>
                                    ))}
                                    <tr className="bg-gray-100 font-semibold">
                                      <td colSpan="3" className="px-4 py-3 text-sm text-gray-900 text-right">TOTAL:</td>
                                      <td className="px-4 py-3 text-sm text-gray-900 text-right">{formatCurrency(transaction.amount)}</td>
                                    </tr>
                                  </tbody>
                                </table>
                              </div>
                            ) : (
                              <div className="text-center py-8 text-sm text-gray-500">
                                Tidak ada detail produk
                              </div>
                            )}
                          </div>
                        </td>
                      </tr>
                    )}
                    </React.Fragment>
                    );
                  })}
                </tbody>
              </table>
              </div>
              
              {/* Mobile: Card View */}
              <div className="md:hidden space-y-3">
              {transactions.map((transaction) => (
                <div
                  key={transaction._id || transaction.id}
                  onClick={() => handleViewDetail(transaction)}
                  className="p-3 rounded-lg border bg-white hover:shadow-md cursor-pointer transition-all"
                >
                  {/* Header: Type + Amount */}
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-2">
                      {transaction.type === 'income' ? (
                        <TrendingUp className="w-4 h-4 text-green-600" />
                      ) : (
                        <TrendingDown className="w-4 h-4 text-red-600" />
                      )}
                      <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${
                        transaction.type === 'income' 
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {transaction.type === 'income' ? 'Pemasukan' : 'Pengeluaran'}
                      </span>
                      {/* POS Badge */}
                      {transaction.has_details && (
                        <span className="flex items-center gap-1 text-xs text-blue-600 font-medium bg-blue-50 px-2 py-0.5 rounded-full">
                          <ShoppingCart className="w-3 h-3" />
                          POS ({transaction.detail_count || 0})
                        </span>
                      )}
                    </div>
                    <span className={`text-base font-bold ${getTransactionTypeColor(transaction.type)}`}>
                      {transaction.type === 'income' ? '+' : '-'} {formatCurrency(transaction.amount)}
                    </span>
                  </div>

                  {/* Category + Date */}
                  <div className="mb-2">
                    <h3 className="text-sm font-semibold text-gray-900">{transaction.category}</h3>
                    <p className="text-xs text-gray-500">{formatDate(transaction.date)}</p>
                  </div>

                  {/* Description */}
                  {transaction.description && (
                    <p className="text-xs text-gray-600 mb-2 line-clamp-2">{transaction.description}</p>
                  )}

                  {/* Footer: Created by + Actions */}
                  <div className="flex items-center justify-between pt-2 border-t border-gray-100">
                    <span className="text-xs text-gray-400">
                      {transaction.created_by_name || '-'}
                    </span>
                    <div className="flex gap-1">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleViewDetail(transaction);
                        }}
                        className="p-1.5 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
                        title="Lihat Detail"
                        type="button"
                      >
                        <Eye className="w-4 h-4" />
                      </button>

                      <ProtectedComponent permission="transaction:update">
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleEditTransaction(transaction);
                          }}
                          className="p-1.5 text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                          title="Edit"
                          type="button"
                        >
                          <Edit2 className="w-4 h-4" />
                        </button>
                      </ProtectedComponent>

                      <ProtectedComponent permission="transaction:delete">
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDeleteClick(transaction._id || transaction.id);
                          }}
                          className="p-1.5 text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                          title="Hapus"
                          type="button"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </ProtectedComponent>
                    </div>
                  </div>
                </div>
              ))}
              </div>
            </>
          )}
        </Card>
      </div>

      {/* Transaction Form Modal */}
      <TransactionForm
        isOpen={showForm}
        onClose={() => {
          setShowForm(false);
          setEditingTransaction(null);
        }}
        onSubmit={handleSubmitTransaction}
        transaction={editingTransaction}
        categories={categories}
      />

      {/* Transaction Detail Modal */}
      <TransactionDetailModal
        isOpen={showDetailModal}
        onClose={() => {
          setShowDetailModal(false);
          setSelectedTransaction(null);
        }}
        transaction={selectedTransaction}
      />

      {/* Delete Confirmation */}
      <ConfirmDialog
        isOpen={!!deletingId}
        onClose={() => setDeletingId(null)}
        onConfirm={handleDeleteConfirm}
        title="Hapus Transaksi"
        message="Apakah Anda yakin ingin menghapus transaksi ini? Tindakan ini tidak dapat dibatalkan."
        confirmText="Ya, Hapus"
        cancelText="Batal"
        type="danger"
      />
    </Layout>
  );
};

export default TransactionListPage;
