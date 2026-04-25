import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Card from '../../components/common/Card';
import Alert from '../../components/common/Alert';
import { LogIn } from 'lucide-react';

const LoginPage = () => {
  const navigate = useNavigate();
  const { login } = useAuth();
  const toast = useToast();
  
  const [formData, setFormData] = useState({
    email: '',
    password: '',
  });
  
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [alert, setAlert] = useState(null);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    // Clear field error when user starts typing, but keep alert
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
    // // Don't clear alert here - let it persist until user closes it or submits again
  };

  const validateForm = () => {
    const newErrors = {};
    
    // Email validation
    if (!formData.email) {
      newErrors.email = 'Email harus diisi';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Format email tidak valid';
    }
    
    // Password validation
    if (!formData.password) {
      newErrors.password = 'Password harus diisi';
    } else if (formData.password.length < 8) {
      newErrors.password = 'Password minimal 8 karakter';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validate form
    if (!validateForm()) {
      return;
    }
    
    // Only clear alert after validation passes
    setAlert(null);
    setLoading(true);
    
    try {
      const result = await login({
        email: formData.email,
        password: formData.password,
      });
      
      if (result.success) {
        // Check user role and redirect accordingly
        const userRole = result.data?.user?.role;
        
        if (userRole === 'super_admin') {
          toast.success('Login berhasil! Mengalihkan ke halaman merchants...');
          setTimeout(() => {
            navigate('/merchants');
          }, 500);
        } else {
          toast.success('Login berhasil! Mengalihkan ke dashboard...');
          setTimeout(() => {
            navigate('/dashboard');
          }, 500);
        }
      } else {
        // Only use Alert for errors, not toast (to prevent error showing on dashboard)
        setAlert({
          type: 'error',
          message: result.error
        });
        setLoading(false);
      }
    } catch {
      const errorMsg = 'Terjadi kesalahan. Silakan coba lagi.';
      // Only use Alert for errors, not toast
      setAlert({
        type: 'error',
        message: errorMsg
      });
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4 sm:p-6 lg:p-8">
      <div className="w-full max-w-md">
        <div className="text-center mb-6 sm:mb-8">
          <div className="inline-flex items-center justify-center w-14 h-14 sm:w-16 sm:h-16 bg-blue-600 rounded-full mb-3 sm:mb-4">
            <LogIn className="w-7 h-7 sm:w-8 sm:h-8 text-white" />
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 mb-2">
            Selamat Datang
          </h1>
          <p className="text-sm sm:text-base text-gray-600">
            Masuk ke akun Anda untuk melanjutkan
          </p>
        </div>

        <Card>
          {alert && (
            <Alert
              type={alert.type}
              message={alert.message}
              onClose={() => setAlert(null)}
              className="mb-4 sm:mb-6"
            />
          )}

          <form onSubmit={handleSubmit} className="space-y-3 sm:space-y-4">
            <Input
              label="Email"
              type="email"
              name="email"
              value={formData.email}
              onChange={handleChange}
              placeholder="nama@email.com"
              error={errors.email}
              required
              disabled={loading}
            />

            <Input
              label="Password"
              type="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              placeholder="Masukkan password"
              error={errors.password}
              required
              disabled={loading}
            />

            <Button
              type="submit"
              variant="primary"
              className="w-full text-sm sm:text-base"
              loading={loading}
              disabled={loading}
            >
              Masuk
            </Button>
          </form>

          <div className="mt-4 sm:mt-6 text-center">
            <p className="text-xs sm:text-sm text-gray-600">
              Belum punya akun?{' '}
              <Link
                to="/register"
                className="text-blue-600 hover:text-blue-700 font-medium"
              >
                Daftar sekarang
              </Link>
            </p>
          </div>
        </Card>

        <p className="text-center text-xs sm:text-sm text-gray-600 mt-4 sm:mt-6">
          © 2025 UMKM Financial Companion
        </p>
      </div>
    </div>
  );
};

export default LoginPage;
