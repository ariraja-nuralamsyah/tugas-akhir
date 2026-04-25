import { useState, useEffect } from 'react';
import { X, Package, Calendar, User, FileText } from 'lucide-react';
import Modal from '../common/Modal';
import Loading from '../common/Loading';
import salesService from '../../services/salesService';
import { formatCurrency, formatDate } from '../../utils/formatters';

/**
 * TransactionDetailModal Component
 * Shows transaction details, including POS items if applicable
 */
const TransactionDetailModal = ({ isOpen, onClose, transaction }) => {
  const [details, setDetails] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (isOpen && transaction) {
      loadDetails();
    } else {
      // Reset details when modal closes
      setDetails(null);
    }
  }, [isOpen, transaction]);

  const loadDetails = async () => {
    // If transaction has details (POS transaction), load them
    console.log(transaction.has_details);
    console.log(transaction.detail_count);

    if (transaction.has_details || transaction.detail_count > 0) {
      setLoading(true);
      try {
        const response = await salesService.getTransactionDetails(transaction._id || transaction.id);
        console.log('Transaction details response:', response);
        setDetails(response.data || response);
      } catch (error) {
        console.error('Error loading transaction details:', error);
        console.error('Error details:', error.response?.data);
      } finally {
        setLoading(false);
      }
    }
  };

  if (!transaction) return null;

  const isPOSTransaction = transaction.has_details || transaction.detail_count > 0;

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Detail Transaksi"
      maxWidth="max-w-2xl"
    >
      <div className="space-y-4">
        {/* Transaction Info */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 p-4 bg-gray-50 rounded-lg">
          <div className="flex items-start gap-2">
            <Calendar className="w-4 h-4 text-gray-400 mt-0.5" />
            <div>
              <p className="text-xs text-gray-500">Tanggal</p>
              <p className="text-sm font-medium text-gray-900">{formatDate(transaction.date)}</p>
            </div>
          </div>

          <div className="flex items-start gap-2">
            <FileText className="w-4 h-4 text-gray-400 mt-0.5" />
            <div>
              <p className="text-xs text-gray-500">Tipe</p>
              <span className={`inline-block px-2 py-0.5 text-xs font-medium rounded-full ${
                transaction.type === 'income' 
                  ? 'bg-green-100 text-green-800' 
                  : 'bg-red-100 text-red-800'
              }`}>
                {transaction.type === 'income' ? 'Pemasukan' : 'Pengeluaran'}
              </span>
            </div>
          </div>

          <div className="flex items-start gap-2">
            <Package className="w-4 h-4 text-gray-400 mt-0.5" />
            <div>
              <p className="text-xs text-gray-500">Kategori</p>
              <p className="text-sm font-medium text-gray-900">{transaction.category}</p>
            </div>
          </div>

          <div className="flex items-start gap-2">
            <User className="w-4 h-4 text-gray-400 mt-0.5" />
            <div>
              <p className="text-xs text-gray-500">Dibuat Oleh</p>
              <p className="text-sm font-medium text-gray-900">{transaction.created_by_name || '-'}</p>
            </div>
          </div>
        </div>

        {/* Description */}
        {transaction.description && (
          <div className="p-4 bg-gray-50 rounded-lg">
            <p className="text-xs text-gray-500 mb-1">Deskripsi</p>
            <p className="text-sm text-gray-900">{transaction.description}</p>
          </div>
        )}

        {/* POS Items */}
        {isPOSTransaction && (
          <div>
            <h3 className="text-sm font-semibold text-gray-900 mb-3 flex items-center gap-2">
              <Package className="w-4 h-4" />
              Detail Produk
            </h3>

            {loading ? (
              <div className="flex justify-center py-8">
                <Loading size="md" />
              </div>
            ) : details && details.length > 0 ? (
              <div className="border border-gray-200 rounded-lg overflow-hidden">
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">
                          Produk
                        </th>
                        <th className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase">
                          Harga
                        </th>
                        <th className="px-3 py-2 text-center text-xs font-medium text-gray-500 uppercase">
                          Qty
                        </th>
                        <th className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase">
                          Subtotal
                        </th>
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {details.map((item, index) => (
                        <tr key={index} className="hover:bg-gray-50">
                          <td className="px-3 py-2 text-sm text-gray-900">
                            {item.product_name}
                          </td>
                          <td className="px-3 py-2 text-sm text-gray-600 text-right">
                            {formatCurrency(item.product_price)}
                          </td>
                          <td className="px-3 py-2 text-sm text-gray-900 text-center font-medium">
                            {item.quantity}
                          </td>
                          <td className="px-3 py-2 text-sm text-gray-900 text-right font-semibold">
                            {formatCurrency(item.subtotal)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            ) : (
              <p className="text-sm text-gray-500 text-center py-4">
                Detail produk tidak tersedia
              </p>
            )}
          </div>
        )}

        {/* Total Amount */}
        <div className="flex items-center justify-between p-4 bg-blue-50 rounded-lg border border-blue-200">
          <span className="text-sm font-medium text-gray-700">Total:</span>
          <span className={`text-xl font-bold ${
            transaction.type === 'income' ? 'text-green-600' : 'text-red-600'
          }`}>
            {transaction.type === 'income' ? '+' : '-'} {formatCurrency(transaction.amount)}
          </span>
        </div>

        {/* Close Button */}
        <div className="flex justify-end pt-2">
          <button
            onClick={onClose}
            className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
          >
            Tutup
          </button>
        </div>
      </div>
    </Modal>
  );
};

export default TransactionDetailModal;
