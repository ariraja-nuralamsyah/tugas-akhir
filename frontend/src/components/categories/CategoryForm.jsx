import { useState, useEffect } from 'react';
import { X } from 'lucide-react';
import Button from '../common/Button';
import Input from '../common/Input';
import Select from '../common/Select';

const CategoryForm = ({ category, onSubmit, onCancel, isLoading }) => {
  const [formData, setFormData] = useState({
    name: '',
    type: 'income',
  });

  const [errors, setErrors] = useState({});

  useEffect(() => {
    if (category) {
      setFormData({
        name: category.name || '',
        type: category.type || 'income',
      });
    }
  }, [category]);

  const validate = () => {
    const newErrors = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Nama kategori tidak boleh kosong';
    } else if (formData.name.trim().length < 2) {
      newErrors.name = 'Nama kategori minimal 2 karakter';
    } else if (formData.name.length > 50) {
      newErrors.name = 'Nama kategori maksimal 50 karakter';
    }

    if (!formData.type) {
      newErrors.type = 'Tipe kategori harus dipilih';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    if (validate()) {
      onSubmit(formData);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
    // Clear error when user types
    if (errors[name]) {
      setErrors((prev) => ({
        ...prev,
        [name]: '',
      }));
    }
  };

  const typeOptions = [
    { value: 'income', label: 'Pemasukan' },
    { value: 'expense', label: 'Pengeluaran' },
  ];

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-xl font-semibold text-gray-900">
            {category ? 'Edit Kategori' : 'Tambah Kategori'}
          </h2>
          <button
            onClick={onCancel}
            className="text-gray-400 hover:text-gray-600 transition-colors"
            disabled={isLoading}
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          {/* Category Name */}
          <div>
            <Input
              label="Nama Kategori"
              name="name"
              value={formData.name}
              onChange={handleChange}
              error={errors.name}
              placeholder="Contoh: Penjualan Online"
              required
              disabled={isLoading}
              maxLength={50}
            />
            <p className="mt-1 text-sm text-gray-500">
              {formData.name.length}/50 karakter
            </p>
          </div>

          {/* Category Type */}
          <div>
            <Select
              label="Tipe Kategori"
              name="type"
              value={formData.type}
              onChange={handleChange}
              options={typeOptions}
              error={errors.type}
              required
              disabled={isLoading || !!category} // Disable type when editing
            />
            {category && (
              <p className="mt-1 text-sm text-gray-500">
                Tipe kategori tidak dapat diubah
              </p>
            )}
          </div>

          {/* Info for Default Categories */}
          {category?.is_default && (
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
              <p className="text-sm text-blue-800">
                <strong>Catatan:</strong> Ini adalah kategori default. Hanya nama yang dapat diubah.
              </p>
            </div>
          )}

          {/* Action Buttons */}
          <div className="flex gap-3 pt-4">
            <Button
              type="button"
              variant="secondary"
              onClick={onCancel}
              disabled={isLoading}
              className="flex-1"
            >
              Batal
            </Button>
            <Button
              type="submit"
              variant="primary"
              disabled={isLoading}
              className="flex-1"
            >
              {isLoading ? 'Menyimpan...' : category ? 'Simpan' : 'Tambah'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CategoryForm;
