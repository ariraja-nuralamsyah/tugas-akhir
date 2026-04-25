import { useState, useEffect } from 'react';
import { X, Upload } from 'lucide-react';
import Modal from '../common/Modal';
import Input from '../common/Input';
import CurrencyInput from '../common/CurrencyInput';
import Button from '../common/Button';
import productService from '../../services/productService';

/**
 * ProductForm Component
 * Modal form for creating/editing products (mobile-first)
 */
const ProductForm = ({ isOpen, onClose, product, onSuccess }) => {
  const [formData, setFormData] = useState({
    name: '',
    price: '',
    quantity: '',
    track_quantity: true,
    image: ''
  });
  const [imagePreview, setImagePreview] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const isEdit = !!product;

  // Load product data when editing
  useEffect(() => {
    if (product) {
      setFormData({
        name: product.name || '',
        price: product.price || '',
        quantity: product.quantity !== undefined ? product.quantity : '',
        track_quantity: product.track_quantity !== undefined ? product.track_quantity : true,
        image: product.image || ''
      });
      setImagePreview(product.image || '');
    } else {
      // Reset form when creating new
      setFormData({ 
        name: '', 
        price: '', 
        quantity: '', 
        track_quantity: true, 
        image: '' 
      });
      setImagePreview('');
    }
    setError('');
  }, [product, isOpen]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    setError('');
  };

  const handleImageChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Validate image
    const validation = productService.validateImage(file);
    if (!validation.valid) {
      setError(validation.error);
      return;
    }

    try {
      setLoading(true);
      setError('');

      // Compress and convert to base64
      const base64 = await productService.compressImage(file);
      
      setFormData(prev => ({
        ...prev,
        image: base64
      }));
      setImagePreview(base64);
      setLoading(false);
    } catch {
      setError('Gagal memproses gambar');
      setLoading(false);
    }
  };

  const handleRemoveImage = () => {
    setFormData(prev => ({
      ...prev,
      image: ''
    }));
    setImagePreview('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    // Validation
    if (!formData.name.trim()) {
      setError('Nama produk wajib diisi');
      return;
    }

    if (!formData.price || parseFloat(formData.price) <= 0) {
      setError('Harga produk harus lebih besar dari 0');
      return;
    }

    if (formData.track_quantity && (!formData.quantity || parseInt(formData.quantity) < 0)) {
      setError('Quantity harus 0 atau lebih');
      return;
    }

    try {
      setLoading(true);

      const data = {
        name: formData.name.trim(),
        price: parseFloat(formData.price),
        quantity: formData.track_quantity ? parseInt(formData.quantity || 0) : 0,
        track_quantity: formData.track_quantity,
        image: formData.image
      };

      if (isEdit) {
        await productService.updateProduct(product._id || product.id, data);
      } else {
        await productService.createProduct(data);
      }

      onSuccess();
      onClose();
    } catch (err) {
      setError(err.response?.data?.message || 'Terjadi kesalahan');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title={isEdit ? 'Edit Produk' : 'Tambah Produk'}>
      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
            {error}
          </div>
        )}

        {/* Image Upload */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Gambar Produk
          </label>
          
          {imagePreview ? (
            <div className="relative">
              <img
                src={imagePreview}
                alt="Preview"
                className="w-full h-48 object-cover rounded-lg border border-gray-300"
              />
              <button
                type="button"
                onClick={handleRemoveImage}
                className="absolute top-2 right-2 p-2 bg-red-500 text-white rounded-full hover:bg-red-600 transition-colors"
                title="Hapus gambar"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <label className="flex flex-col items-center justify-center w-full h-48 border-2 border-gray-300 border-dashed rounded-lg cursor-pointer bg-gray-50 hover:bg-gray-100 transition-colors">
              <div className="flex flex-col items-center justify-center pt-5 pb-6">
                <Upload className="w-10 h-10 text-gray-400 mb-3" />
                <p className="mb-2 text-sm text-gray-500">
                  <span className="font-semibold">Klik untuk upload</span> atau drag & drop
                </p>
                <p className="text-xs text-gray-500">PNG, JPG, WebP (Max 5MB)</p>
              </div>
              <input
                type="file"
                className="hidden"
                accept="image/*"
                onChange={handleImageChange}
                disabled={loading}
              />
            </label>
          )}
          <p className="mt-1 text-xs text-gray-500">
            Gambar akan dikompres otomatis untuk performa optimal
          </p>
        </div>

        {/* Product Name */}
        <Input
          label="Nama Produk"
          name="name"
          value={formData.name}
          onChange={handleChange}
          placeholder="Contoh: Kopi Arabica Premium"
          required
          disabled={loading}
          maxLength={100}
        />

        {/* Product Price */}
        <CurrencyInput
          label="Harga Produk"
          value={formData.price}
          onChange={(value) => setFormData(prev => ({ ...prev, price: value }))}
          placeholder="0"
          required
          disabled={loading}
        />

        {/* Track Quantity Toggle */}
        <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
          <div>
            <label className="text-sm font-medium text-gray-700">
              Lacak Stok Produk
            </label>
            <p className="text-xs text-gray-500 mt-1">
              Aktifkan untuk melacak jumlah stok produk
            </p>
          </div>
          <button
            type="button"
            onClick={() => setFormData(prev => ({ ...prev, track_quantity: !prev.track_quantity }))}
            disabled={loading}
            className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
              formData.track_quantity ? 'bg-blue-600' : 'bg-gray-300'
            } ${loading ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
          >
            <span
              className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                formData.track_quantity ? 'translate-x-6' : 'translate-x-1'
              }`}
            />
          </button>
        </div>

        {/* Quantity Input (only if track_quantity is true) */}
        {formData.track_quantity && (
          <Input
            label="Jumlah Stok"
            name="quantity"
            type="number"
            value={formData.quantity}
            onChange={handleChange}
            placeholder="0"
            required
            disabled={loading}
            min="0"
            helperText="Jumlah stok produk yang tersedia"
          />
        )}

        {/* Form Actions */}
        <div className="flex flex-col-reverse sm:flex-row gap-3 pt-4">
          <Button
            type="button"
            variant="secondary"
            onClick={onClose}
            disabled={loading}
            className="w-full sm:w-auto"
          >
            Batal
          </Button>
          <Button
            type="submit"
            variant="primary"
            loading={loading}
            disabled={loading}
            className="w-full sm:w-auto"
          >
            {loading ? 'Menyimpan...' : (isEdit ? 'Update Produk' : 'Tambah Produk')}
          </Button>
        </div>
      </form>
    </Modal>
  );
};

export default ProductForm;
