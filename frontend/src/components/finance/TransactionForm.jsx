import { useState, useEffect } from 'react';
import Modal from '../common/Modal';
import Input from '../common/Input';
import CurrencyInput from '../common/CurrencyInput';
import Select from '../common/Select';
import Button from '../common/Button';
import AuditInfo from './AuditInfo';
import { formatDateForAPI } from '../../utils/formatters';

const TransactionForm = ({ 
  isOpen, 
  onClose, 
  onSubmit, 
  transaction = null,
  categories = { income: [], expense: [] }
}) => {
  // Helper to format date for datetime-local input (YYYY-MM-DDTHH:MM)
  const formatDateTimeForInput = (date) => {
    if (!date) return '';
    const dateObj = typeof date === 'string' ? new Date(date) : date;
    if (isNaN(dateObj.getTime())) return '';
    
    const year = dateObj.getFullYear();
    const month = String(dateObj.getMonth() + 1).padStart(2, '0');
    const day = String(dateObj.getDate()).padStart(2, '0');
    const hours = String(dateObj.getHours()).padStart(2, '0');
    const minutes = String(dateObj.getMinutes()).padStart(2, '0');
    
    return `${year}-${month}-${day}T${hours}:${minutes}`;
  };

  const [formData, setFormData] = useState({
    type: 'expense',
    amount: '',
    category: '',
    date: formatDateTimeForInput(new Date()),
    description: '',
  });

  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  // Load transaction data when editing
  useEffect(() => {
    if (transaction) {
      setFormData({
        type: transaction.type || 'expense',
        amount: transaction.amount || '',
        category: transaction.category || '',
        date: formatDateTimeForInput(transaction.date) || formatDateTimeForInput(new Date()),
        description: transaction.description || '',
      });
    } else {
      // Reset form when adding new
      setFormData({
        type: 'expense',
        amount: '',
        category: '',
        date: formatDateTimeForInput(new Date()),
        description: '',
      });
    }
    setErrors({});
  }, [transaction, isOpen]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value,
      // Reset category when type changes
      ...(name === 'type' && { category: '' })
    }));

    // Clear error when user types
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const validateForm = () => {
    const newErrors = {};

    if (!formData.type) {
      newErrors.type = 'Tipe transaksi harus dipilih';
    }

    if (!formData.amount || formData.amount <= 0) {
      newErrors.amount = 'Jumlah harus lebih dari 0';
    }

    if (!formData.category) {
      newErrors.category = 'Kategori harus dipilih';
    }

    if (!formData.date) {
      newErrors.date = 'Tanggal harus diisi';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    setLoading(true);

    try {
      const submitData = {
        type: formData.type,
        amount: parseFloat(formData.amount),
        category: formData.category,
        date: formatDateForAPI(formData.date),
        description: formData.description || undefined,
      };

      await onSubmit(submitData);
      onClose();
    } catch (error) {
      setErrors({ submit: error.message || 'Terjadi kesalahan' });
    } finally {
      setLoading(false);
    }
  };

  const currentCategories = formData.type === 'income' 
    ? categories.income 
    : categories.expense;

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={transaction ? 'Edit Transaksi' : 'Tambah Transaksi'}
      size="md"
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Audit Info - Show when editing */}
        {transaction && (
          <AuditInfo transaction={transaction} />
        )}

        {/* Type Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Tipe Transaksi <span className="text-red-500">*</span>
          </label>
          <div className="flex gap-4">
            <label className="flex items-center cursor-pointer">
              <input
                type="radio"
                name="type"
                value="income"
                checked={formData.type === 'income'}
                onChange={handleChange}
                className="w-4 h-4 text-blue-600 focus:ring-blue-500"
                disabled={loading}
              />
              <span className="ml-2 text-sm text-gray-700">Pemasukan</span>
            </label>
            <label className="flex items-center cursor-pointer">
              <input
                type="radio"
                name="type"
                value="expense"
                checked={formData.type === 'expense'}
                onChange={handleChange}
                className="w-4 h-4 text-blue-600 focus:ring-blue-500"
                disabled={loading}
              />
              <span className="ml-2 text-sm text-gray-700">Pengeluaran</span>
            </label>
          </div>
          {errors.type && (
            <p className="mt-1 text-sm text-red-500">{errors.type}</p>
          )}
        </div>

        {/* Amount */}
        <CurrencyInput
          label="Jumlah"
          value={formData.amount}
          onChange={(value) => {
            setFormData(prev => ({ ...prev, amount: value }));
            if (errors.amount) {
              setErrors(prev => ({ ...prev, amount: '' }));
            }
          }}
          placeholder="0"
          error={errors.amount}
          required
          disabled={loading}
        />

        {/* Category */}
        <Select
          label="Kategori"
          name="category"
          value={formData.category}
          onChange={handleChange}
          options={currentCategories}
          placeholder="Pilih kategori"
          error={errors.category}
          required
          disabled={loading}
        />

        {/* Date & Time */}
        <Input
          label="Tanggal & Waktu"
          type="datetime-local"
          name="date"
          value={formData.date}
          onChange={handleChange}
          error={errors.date}
          required
          disabled={loading}
        />

        {/* Description */}
        <div>
          <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-1">
            Deskripsi (opsional)
          </label>
          <textarea
            id="description"
            name="description"
            value={formData.description}
            onChange={handleChange}
            rows="3"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
            placeholder="Catatan tambahan..."
            disabled={loading}
          />
        </div>

        {/* Submit Error */}
        {errors.submit && (
          <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-sm text-red-600">{errors.submit}</p>
          </div>
        )}

        {/* Actions */}
        <div className="flex gap-3 pt-4">
          <Button
            type="button"
            variant="outline"
            onClick={onClose}
            disabled={loading}
            className="flex-1"
          >
            Batal
          </Button>
          <Button
            type="submit"
            variant="primary"
            loading={loading}
            disabled={loading}
            className="flex-1"
          >
            {transaction ? 'Update' : 'Simpan'}
          </Button>
        </div>
      </form>
    </Modal>
  );
};

export default TransactionForm;
