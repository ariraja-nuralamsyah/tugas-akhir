import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Card from '../../components/common/Card';
import Alert from '../../components/common/Alert';
import { UserPlus, ArrowRight, ArrowLeft, Building2, Users, CheckCircle, Key } from 'lucide-react';
import merchantService from '../../services/merchantService';

const RegisterPage = () => {
  const navigate = useNavigate();
  const { register } = useAuth();
  const { showToast } = useToast();
  
  const [currentStep, setCurrentStep] = useState(1);
  const [registrationType, setRegistrationType] = useState(null); // 'create' or 'join'
  
  const [formData, setFormData] = useState({
    // Step 1: Basic Info
    name: '',
    email: '',
    password: '',
    confirmPassword: '',
    
    // Step 3a: Create Merchant
    merchantName: '',
    merchantEmail: '',
    merchantPhone: '',
    merchantAddress: '',
    
    // Step 3b: Join Merchant
    merchantCode: '',
  });
  
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [alert, setAlert] = useState(null);
  const [verifiedMerchant, setVerifiedMerchant] = useState(null);
  const [successData, setSuccessData] = useState(null);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const validateStep1 = () => {
    const newErrors = {};
    
    if (!formData.name) {
      newErrors.name = 'Nama harus diisi';
    } else if (formData.name.length < 3) {
      newErrors.name = 'Nama minimal 3 karakter';
    }
    
    if (!formData.email) {
      newErrors.email = 'Email harus diisi';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Format email tidak valid';
    }
    
    if (!formData.password) {
      newErrors.password = 'Password harus diisi';
    } else if (formData.password.length < 8) {
      newErrors.password = 'Password minimal 8 karakter';
    }
    
    if (!formData.confirmPassword) {
      newErrors.confirmPassword = 'Konfirmasi password harus diisi';
    } else if (formData.password !== formData.confirmPassword) {
      newErrors.confirmPassword = 'Password tidak cocok';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const validateStep3Create = () => {
    const newErrors = {};
    
    if (!formData.merchantName) {
      newErrors.merchantName = 'Nama merchant harus diisi';
    }
    
    if (!formData.merchantEmail) {
      newErrors.merchantEmail = 'Email merchant harus diisi';
    } else if (!/\S+@\S+\.\S+/.test(formData.merchantEmail)) {
      newErrors.merchantEmail = 'Format email tidak valid';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const validateStep3Join = async () => {
    const newErrors = {};
    
    if (!formData.merchantCode) {
      newErrors.merchantCode = 'Kode merchant harus diisi';
      setErrors(newErrors);
      return false;
    }
    
    // Verify merchant code
    try {
      setLoading(true);
      const response = await merchantService.verifyMerchantCode(formData.merchantCode);
      setVerifiedMerchant(response.data);
      setLoading(false);
      return true;
    } catch (error) {
      newErrors.merchantCode = error.message || 'Kode merchant tidak valid';
      setErrors(newErrors);
      setLoading(false);
      return false;
    }
  };

  const handleNext = async () => {
    setAlert(null);
    
    if (currentStep === 1) {
      if (validateStep1()) {
        setCurrentStep(2);
      }
    } else if (currentStep === 2) {
      if (registrationType) {
        setCurrentStep(3);
      } else {
        setAlert({
          type: 'error',
          message: 'Pilih salah satu opsi registrasi'
        });
      }
    } else if (currentStep === 3) {
      if (registrationType === 'create') {
        if (validateStep3Create()) {
          await handleSubmitCreate();
        }
      } else {
        const isValid = await validateStep3Join();
        if (isValid) {
          await handleSubmitJoin();
        }
      }
    }
  };

  const handleBack = () => {
    setAlert(null);
    setErrors({});
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1);
    }
  };

  const handleSubmitCreate = async () => {
    setLoading(true);
    setAlert(null);
    
    try {
      const result = await register({
        name: formData.name,
        email: formData.email,
        password: formData.password,
        registration_type: 'create_merchant',
        merchant_data: {
          name: formData.merchantName,
          email: formData.merchantEmail,
          phone: formData.merchantPhone,
          address: formData.merchantAddress,
        }
      });
      
      if (result.success) {
        setSuccessData({
          type: 'create',
          merchantCode: result.data?.merchant?.merchant_code,
          merchantName: result.data?.merchant?.name,
        });
        setCurrentStep(4);
      } else {
        setAlert({
          type: 'error',
          message: result.error
        });
      }
    } catch {
      setAlert({
        type: 'error',
        message: 'Terjadi kesalahan. Silakan coba lagi.'
      });
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitJoin = async () => {
    setLoading(true);
    setAlert(null);
    
    try {
      const result = await register({
        name: formData.name,
        email: formData.email,
        password: formData.password,
        registration_type: 'join_merchant',
        merchant_code: formData.merchantCode,
      });
      
      if (result.success) {
        setSuccessData({
          type: 'join',
          merchantName: verifiedMerchant?.name,
        });
        setCurrentStep(4);
      } else {
        setAlert({
          type: 'error',
          message: result.error
        });
      }
    } catch {
      setAlert({
        type: 'error',
        message: 'Terjadi kesalahan. Silakan coba lagi.'
      });
    } finally {
      setLoading(false);
    }
  };

  const handleGoToLogin = () => {
    // Reset all form state
    setFormData({
      name: '',
      email: '',
      password: '',
      confirmPassword: '',
      merchantName: '',
      merchantEmail: '',
      merchantPhone: '',
      merchantAddress: '',
      merchantCode: '',
    });
    setErrors({});
    setAlert(null);
    setCurrentStep(1);
    setRegistrationType(null);
    setVerifiedMerchant(null);
    setSuccessData(null);
    setLoading(false);
    
    // Show toast and navigate with replace to prevent back navigation
    showToast('Silakan login dengan akun Anda', 'info');
    
    // Use setTimeout to ensure state is reset before navigation
    setTimeout(() => {
      navigate('/login', { replace: true });
    }, 100);
  };

  const getPasswordStrength = () => {
    const password = formData.password;
    if (!password) return null;
    
    let strength = 0;
    if (password.length >= 8) strength++;
    if (/[a-z]/.test(password)) strength++;
    if (/[A-Z]/.test(password)) strength++;
    if (/\d/.test(password)) strength++;
    if (/[^a-zA-Z\d]/.test(password)) strength++;
    
    if (strength <= 2) return { label: 'Lemah', color: 'bg-red-500', width: '33%' };
    if (strength <= 3) return { label: 'Sedang', color: 'bg-yellow-500', width: '66%' };
    return { label: 'Kuat', color: 'bg-green-500', width: '100%' };
  };

  const passwordStrength = getPasswordStrength();

  // Step 1: Basic Info
  const renderStep1 = () => (
    <>
      <div className="mb-6">
        <h2 className="text-xl font-bold text-gray-900 mb-2">Informasi Dasar</h2>
        <p className="text-sm text-gray-600">Masukkan informasi akun Anda</p>
      </div>

      <div className="space-y-4">
        <Input
          label="Nama Lengkap"
          type="text"
          name="name"
          value={formData.name}
          onChange={handleChange}
          placeholder="Masukkan nama lengkap"
          error={errors.name}
          required
          disabled={loading}
        />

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

        <div>
          <Input
            label="Password"
            type="password"
            name="password"
            value={formData.password}
            onChange={handleChange}
            placeholder="Minimal 8 karakter"
            error={errors.password}
            required
            disabled={loading}
          />
          
          {passwordStrength && (
            <div className="mt-2">
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs text-gray-600">Kekuatan Password:</span>
                <span className="text-xs font-medium">{passwordStrength.label}</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className={`${passwordStrength.color} h-2 rounded-full transition-all duration-300`}
                  style={{ width: passwordStrength.width }}
                ></div>
              </div>
            </div>
          )}
        </div>

        <Input
          label="Konfirmasi Password"
          type="password"
          name="confirmPassword"
          value={formData.confirmPassword}
          onChange={handleChange}
          placeholder="Ulangi password"
          error={errors.confirmPassword}
          required
          disabled={loading}
        />
      </div>
    </>
  );

  // Step 2: Choose Type
  const renderStep2 = () => (
    <>
      <div className="mb-6">
        <h2 className="text-xl font-bold text-gray-900 mb-2">Pilih Tipe Registrasi</h2>
        <p className="text-sm text-gray-600">Apakah Anda ingin membuat merchant baru atau bergabung dengan merchant yang sudah ada?</p>
      </div>

      <div className="space-y-4">
        <button
          type="button"
          onClick={() => setRegistrationType('create')}
          className={`w-full p-6 border-2 rounded-lg transition-all ${
            registrationType === 'create'
              ? 'border-blue-500 bg-blue-50'
              : 'border-gray-200 hover:border-gray-300'
          }`}
        >
          <div className="flex items-start gap-4">
            <div className={`w-12 h-12 rounded-full flex items-center justify-center ${
              registrationType === 'create' ? 'bg-blue-500' : 'bg-gray-200'
            }`}>
              <Building2 className={`w-6 h-6 ${
                registrationType === 'create' ? 'text-white' : 'text-gray-600'
              }`} />
            </div>
            <div className="flex-1 text-left">
              <h3 className="font-semibold text-gray-900 mb-1">Buat Merchant Baru</h3>
              <p className="text-sm text-gray-600">
                Daftar sebagai admin merchant dan buat merchant baru untuk bisnis Anda
              </p>
            </div>
          </div>
        </button>

        <button
          type="button"
          onClick={() => setRegistrationType('join')}
          className={`w-full p-6 border-2 rounded-lg transition-all ${
            registrationType === 'join'
              ? 'border-blue-500 bg-blue-50'
              : 'border-gray-200 hover:border-gray-300'
          }`}
        >
          <div className="flex items-start gap-4">
            <div className={`w-12 h-12 rounded-full flex items-center justify-center ${
              registrationType === 'join' ? 'bg-blue-500' : 'bg-gray-200'
            }`}>
              <Users className={`w-6 h-6 ${
                registrationType === 'join' ? 'text-white' : 'text-gray-600'
              }`} />
            </div>
            <div className="flex-1 text-left">
              <h3 className="font-semibold text-gray-900 mb-1">Gabung Merchant</h3>
              <p className="text-sm text-gray-600">
                Bergabung dengan merchant yang sudah ada menggunakan kode merchant
              </p>
            </div>
          </div>
        </button>
      </div>
    </>
  );

  // Step 3a: Create Merchant
  const renderStep3Create = () => (
    <>
      <div className="mb-6">
        <h2 className="text-xl font-bold text-gray-900 mb-2">Informasi Merchant</h2>
        <p className="text-sm text-gray-600">Masukkan detail merchant Anda</p>
      </div>

      <div className="space-y-4">
        <Input
          label="Nama Merchant"
          type="text"
          name="merchantName"
          value={formData.merchantName}
          onChange={handleChange}
          placeholder="Contoh: Toko Sumber Rejeki"
          error={errors.merchantName}
          required
          disabled={loading}
        />

        <Input
          label="Email Merchant"
          type="email"
          name="merchantEmail"
          value={formData.merchantEmail}
          onChange={handleChange}
          placeholder="merchant@email.com"
          error={errors.merchantEmail}
          required
          disabled={loading}
        />

        <Input
          label="Nomor Telepon"
          type="tel"
          name="merchantPhone"
          value={formData.merchantPhone}
          onChange={handleChange}
          placeholder="081234567890 (opsional)"
          disabled={loading}
        />

        <Input
          label="Alamat"
          type="text"
          name="merchantAddress"
          value={formData.merchantAddress}
          onChange={handleChange}
          placeholder="Alamat lengkap merchant (opsional)"
          disabled={loading}
        />
      </div>
    </>
  );

  // Step 3b: Join Merchant
  const renderStep3Join = () => (
    <>
      <div className="mb-6">
        <h2 className="text-xl font-bold text-gray-900 mb-2">Kode Merchant</h2>
        <p className="text-sm text-gray-600">Masukkan kode merchant yang diberikan oleh admin</p>
      </div>

      <div className="space-y-4">
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
          <div className="flex items-start gap-3">
            <Key className="w-5 h-5 text-blue-600 mt-0.5" />
            <div className="flex-1">
              <p className="text-sm font-medium text-blue-900 mb-1">Tentang Kode Merchant</p>
              <p className="text-xs text-blue-700">
                Kode merchant adalah kode unik (format: MRC-XXXX) yang diberikan oleh admin merchant. 
                Hubungi admin merchant Anda untuk mendapatkan kode ini.
              </p>
            </div>
          </div>
        </div>

        <Input
          label="Kode Merchant"
          type="text"
          name="merchantCode"
          value={formData.merchantCode}
          onChange={handleChange}
          placeholder="MRC-XXXX"
          error={errors.merchantCode}
          required
          disabled={loading}
        />

        {verifiedMerchant && (
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <div className="flex items-start gap-3">
              <CheckCircle className="w-5 h-5 text-green-600 mt-0.5" />
              <div className="flex-1">
                <p className="text-sm font-medium text-green-900 mb-1">Kode Valid!</p>
                <p className="text-xs text-green-700">
                  Anda akan bergabung dengan merchant: <strong>{verifiedMerchant.name}</strong>
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </>
  );

  // Step 4: Success
  const renderStep4 = () => (
    <div className="text-center py-8">
      <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-6">
        <CheckCircle className="w-12 h-12 text-green-600" />
      </div>

      {successData?.type === 'create' ? (
        <>
          <h2 className="text-2xl font-bold text-gray-900 mb-3">
            Registrasi Berhasil!
          </h2>
          <p className="text-gray-600 mb-6">
            Merchant <strong>{successData.merchantName}</strong> telah berhasil dibuat.
          </p>

          <div className="bg-blue-50 border-2 border-blue-200 rounded-lg p-6 mb-6">
            <p className="text-sm font-medium text-gray-900 mb-3">Kode Merchant Anda:</p>
            <code className="text-3xl font-bold text-blue-600 bg-white px-6 py-3 rounded-lg border-2 border-blue-300 inline-block">
              {successData.merchantCode}
            </code>
            <p className="text-xs text-gray-600 mt-3">
              Simpan kode ini dengan aman. Bagikan kepada user yang ingin bergabung ke merchant Anda.
            </p>
          </div>

          <p className="text-sm text-gray-600 mb-6">
            Anda dapat melihat kode ini kapan saja di halaman Profile.
          </p>
        </>
      ) : (
        <>
          <h2 className="text-2xl font-bold text-gray-900 mb-3">
            Permintaan Terkirim!
          </h2>
          <p className="text-gray-600 mb-6">
            Permintaan bergabung ke merchant <strong>{successData.merchantName}</strong> telah terkirim.
          </p>

          <div className="bg-yellow-50 border-2 border-yellow-200 rounded-lg p-6 mb-6">
            <p className="text-sm font-medium text-gray-900 mb-2">Menunggu Aktivasi</p>
            <p className="text-sm text-gray-600">
              Akun Anda akan diaktivasi oleh admin merchant. Anda akan dapat login setelah akun diaktivasi.
            </p>
          </div>
        </>
      )}

      <Button
        onClick={handleGoToLogin}
        variant="primary"
        className="w-full"
      >
        Lanjut ke Login
      </Button>
    </div>
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <div className="w-full max-w-2xl">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-blue-600 rounded-full mb-4">
            <UserPlus className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Buat Akun Baru
          </h1>
          <p className="text-gray-600">
            Daftar untuk mulai mengelola keuangan UMKM Anda
          </p>
        </div>

        {/* Progress Steps */}
        {currentStep < 4 && (
          <div className="mb-8">
            <div className="flex items-center justify-center gap-2">
              {[1, 2, 3].map((step) => (
                <div key={step} className="flex items-center">
                  <div className={`w-10 h-10 rounded-full flex items-center justify-center font-semibold ${
                    currentStep >= step
                      ? 'bg-blue-600 text-white'
                      : 'bg-gray-200 text-gray-600'
                  }`}>
                    {step}
                  </div>
                  {step < 3 && (
                    <div className={`w-12 h-1 mx-2 ${
                      currentStep > step ? 'bg-blue-600' : 'bg-gray-200'
                    }`} />
                  )}
                </div>
              ))}
            </div>
            <div className="flex justify-center gap-16 mt-2">
              <span className="text-xs text-gray-600">Info Dasar</span>
              <span className="text-xs text-gray-600">Pilih Tipe</span>
              <span className="text-xs text-gray-600">Detail</span>
            </div>
          </div>
        )}

        <Card>
          {alert && (
            <Alert
              type={alert.type}
              message={alert.message}
              onClose={() => setAlert(null)}
              className="mb-6"
            />
          )}

          <form onSubmit={(e) => e.preventDefault()}>
            {currentStep === 1 && renderStep1()}
            {currentStep === 2 && renderStep2()}
            {currentStep === 3 && registrationType === 'create' && renderStep3Create()}
            {currentStep === 3 && registrationType === 'join' && renderStep3Join()}
            {currentStep === 4 && renderStep4()}

            {currentStep < 4 && (
              <div className="flex gap-3 mt-6">
                {currentStep > 1 && (
                  <Button
                    type="button"
                    onClick={handleBack}
                    variant="outline"
                    disabled={loading}
                    className="flex items-center gap-2"
                  >
                    <ArrowLeft className="w-4 h-4" />
                    Kembali
                  </Button>
                )}
                <Button
                  type="button"
                  onClick={handleNext}
                  variant="primary"
                  className="flex-1 flex items-center justify-center gap-2"
                  loading={loading}
                  disabled={loading}
                >
                  {currentStep === 3 ? 'Daftar' : 'Lanjut'}
                  {currentStep < 3 && <ArrowRight className="w-4 h-4" />}
                </Button>
              </div>
            )}
          </form>

          {currentStep < 4 && (
            <div className="mt-6 text-center">
              <p className="text-sm text-gray-600">
                Sudah punya akun?{' '}
                <Link
                  to="/login"
                  className="text-blue-600 hover:text-blue-700 font-medium"
                >
                  Masuk di sini
                </Link>
              </p>
            </div>
          )}
        </Card>

        <p className="text-center text-sm text-gray-600 mt-6">
          © 2025 UMKM Financial Companion
        </p>
      </div>
    </div>
  );
};

export default RegisterPage;
