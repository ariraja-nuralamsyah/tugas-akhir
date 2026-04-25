import { useState, useEffect } from 'react';
import Modal from '../common/Modal';
import Input from '../common/Input';
import Button from '../common/Button';
import OTPInput from '../auth/OTPInput';
import { useToast } from '../../context/ToastContext';
import authService from '../../services/authService';
import { Mail, Lock, CheckCircle, ArrowLeft } from 'lucide-react';

const ChangePasswordModal = ({ isOpen, onClose }) => {
  const toast = useToast();

  // Step management (1: Request OTP, 2: Enter OTP, 3: New Password)
  const [step, setStep] = useState(1);
  
  // Form data
  const [otpCode, setOtpCode] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  
  // UI states
  const [loading, setLoading] = useState(false);
  const [errors, setErrors] = useState({});
  const [countdown, setCountdown] = useState(300); // 5 minutes in seconds
  const [isCountdownActive, setIsCountdownActive] = useState(false);

  // Reset state when modal opens/closes
  useEffect(() => {
    if (isOpen) {
      setStep(1);
      setOtpCode('');
      setNewPassword('');
      setConfirmPassword('');
      setErrors({});
      setCountdown(300);
      setIsCountdownActive(false);
    }
  }, [isOpen]);

  // Countdown timer
  useEffect(() => {
    let interval;
    if (isCountdownActive && countdown > 0) {
      interval = setInterval(() => {
        setCountdown(prev => prev - 1);
      }, 1000);
    } else if (countdown === 0) {
      setIsCountdownActive(false);
      toast.error('Kode OTP telah kadaluarsa. Silakan minta kode baru.');
    }
    return () => clearInterval(interval);
  }, [isCountdownActive, countdown, toast]);

  // Format countdown as MM:SS
  const formatCountdown = () => {
    const minutes = Math.floor(countdown / 60);
    const seconds = countdown % 60;
    return `${minutes}:${seconds.toString().padStart(2, '0')}`;
  };

  // Step 1: Request OTP
  const handleRequestOTP = async () => {
    setLoading(true);
    setErrors({});

    try {
      await authService.requestOTP();
      toast.success('Kode OTP telah dikirim ke email Anda');
      setStep(2);
      setCountdown(300); // Reset to 5 minutes
      setIsCountdownActive(true);
    } catch (error) {
      const errorMessage = error.data?.message || 'Gagal mengirim OTP';
      setErrors({ submit: errorMessage });
      toast.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  // Step 2: Verify OTP
  const handleVerifyOTP = async () => {
    if (otpCode.length !== 6) {
      setErrors({ otp: 'Kode OTP harus 6 digit' });
      return;
    }

    setLoading(true);
    setErrors({});

    try {
      await authService.verifyOTP(otpCode);
      toast.success('Kode OTP valid');
      setStep(3);
    } catch (error) {
      const errorMessage = error.data?.message || 'Kode OTP salah';
      setErrors({ otp: errorMessage });
      toast.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  // Step 3: Change Password
  const handleChangePassword = async () => {
    // Validate password
    const newErrors = {};

    if (!newPassword) {
      newErrors.newPassword = 'Password baru harus diisi';
    } else if (newPassword.length < 8) {
      newErrors.newPassword = 'Password minimal 8 karakter';
    }

    if (!confirmPassword) {
      newErrors.confirmPassword = 'Konfirmasi password harus diisi';
    } else if (newPassword !== confirmPassword) {
      newErrors.confirmPassword = 'Password tidak cocok';
    }

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setLoading(true);
    setErrors({});

    try {
      await authService.changePasswordWithOTP(otpCode, newPassword);
      toast.success('Password berhasil diubah! Silakan login dengan password baru.');
      onClose();
    } catch (error) {
      const errorMessage = error.data?.message || 'Gagal mengubah password';
      setErrors({ submit: errorMessage });
      toast.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  // Resend OTP
  const handleResendOTP = async () => {
    setLoading(true);
    setErrors({});

    try {
      await authService.requestOTP();
      toast.success('Kode OTP baru telah dikirim');
      setOtpCode(''); // Clear OTP input
      setCountdown(300); // Reset countdown
      setIsCountdownActive(true);
    } catch (error) {
      const errorMessage = error.data?.message || 'Gagal mengirim OTP';
      toast.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  // Get password strength
  const getPasswordStrength = (password) => {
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

  const passwordStrength = getPasswordStrength(newPassword);

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Ubah Password dengan OTP"
      size="md"
    >
      <div className="space-y-6">
        {/* Progress Steps */}
        <div className="flex items-center justify-between mb-6">
          {[1, 2, 3].map((s) => (
            <div key={s} className="flex items-center flex-1">
              <div
                className={`
                  w-10 h-10 rounded-full flex items-center justify-center font-semibold
                  ${step >= s ? 'bg-blue-500 text-white' : 'bg-gray-200 text-gray-500'}
                  transition-all duration-300
                `}
              >
                {step > s ? <CheckCircle className="w-6 h-6" /> : s}
              </div>
              {s < 3 && (
                <div
                  className={`
                    flex-1 h-1 mx-2
                    ${step > s ? 'bg-blue-500' : 'bg-gray-200'}
                    transition-all duration-300
                  `}
                />
              )}
            </div>
          ))}
        </div>

        {/* Step 1: Request OTP */}
        {step === 1 && (
          <div className="space-y-4">
            <div className="text-center py-6">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-blue-100 rounded-full mb-4">
                <Mail className="w-8 h-8 text-blue-600" />
              </div>
              <h3 className="text-lg font-semibold mb-2">Verifikasi Email</h3>
              <p className="text-gray-600 text-sm">
                Kode OTP akan dikirim ke email Anda untuk verifikasi identitas sebelum mengubah password.
              </p>
            </div>

            {errors.submit && (
              <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
                <p className="text-sm text-red-600">{errors.submit}</p>
              </div>
            )}

            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
              <p className="text-xs text-yellow-800">
                <strong>⚠️ Penting:</strong> Kode OTP berlaku selama 5 menit dan maksimal 3 kali percobaan.
              </p>
            </div>

            <Button
              type="button"
              variant="primary"
              onClick={handleRequestOTP}
              loading={loading}
              disabled={loading}
              className="w-full"
            >
              Kirim Kode OTP
            </Button>

            <Button
              type="button"
              variant="outline"
              onClick={onClose}
              disabled={loading}
              className="w-full"
            >
              Batal
            </Button>
          </div>
        )}

        {/* Step 2: Enter OTP */}
        {step === 2 && (
          <div className="space-y-4">
            <div className="text-center py-4">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-green-100 rounded-full mb-4">
                <Lock className="w-8 h-8 text-green-600" />
              </div>
              <h3 className="text-lg font-semibold mb-2">Masukkan Kode OTP</h3>
              <p className="text-gray-600 text-sm mb-4">
                Kode OTP telah dikirim ke email Anda
              </p>
              
              {isCountdownActive && (
                <div className="inline-flex items-center gap-2 px-4 py-2 bg-blue-50 rounded-lg">
                  <span className="text-sm text-gray-600">Berlaku selama:</span>
                  <span className="text-lg font-bold text-blue-600">{formatCountdown()}</span>
                </div>
              )}
            </div>

            <div className="py-4">
              <OTPInput
                length={6}
                value={otpCode}
                onChange={setOtpCode}
                disabled={loading}
              />
            </div>

            {errors.otp && (
              <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
                <p className="text-sm text-red-600 text-center">{errors.otp}</p>
              </div>
            )}

            <div className="flex gap-3">
              <Button
                type="button"
                variant="outline"
                onClick={() => setStep(1)}
                disabled={loading}
                className="flex-1 flex items-center justify-center"
              >
                <ArrowLeft className="w-4 h-4 mr-2" />
                Kembali
              </Button>
              <Button
                type="button"
                variant="primary"
                onClick={handleVerifyOTP}
                loading={loading}
                disabled={loading || otpCode.length !== 6}
                className="flex-1"
              >
                Verifikasi OTP
              </Button>
            </div>

            <button
              type="button"
              onClick={handleResendOTP}
              disabled={loading || (isCountdownActive && countdown > 240)} // Can resend after 1 minute
              className="w-full text-sm text-blue-600 hover:text-blue-700 disabled:text-gray-400 disabled:cursor-not-allowed"
            >
              Kirim Ulang Kode OTP
            </button>
          </div>
        )}

        {/* Step 3: New Password */}
        {step === 3 && (
          <div className="space-y-4">
            <div className="text-center py-4">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-purple-100 rounded-full mb-4">
                <Lock className="w-8 h-8 text-purple-600" />
              </div>
              <h3 className="text-lg font-semibold mb-2">Password Baru</h3>
              <p className="text-gray-600 text-sm">
                Masukkan password baru Anda
              </p>
            </div>

            <div>
              <Input
                label="Password Baru"
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="Minimal 8 karakter"
                error={errors.newPassword}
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
              label="Konfirmasi Password Baru"
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              placeholder="Ulangi password baru"
              error={errors.confirmPassword}
              required
              disabled={loading}
            />

            {errors.submit && (
              <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
                <p className="text-sm text-red-600">{errors.submit}</p>
              </div>
            )}

            <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
              <p className="text-xs text-blue-800">
                <strong>Tips:</strong> Gunakan kombinasi huruf besar, huruf kecil, angka, dan simbol untuk password yang lebih kuat.
              </p>
            </div>

            <div className="flex gap-3">
              <Button
                type="button"
                variant="outline"
                onClick={() => setStep(2)}
                disabled={loading}
                className="flex-1 flex items-center justify-center"
              >
                <ArrowLeft className="w-4 h-4 mr-2" />
                Kembali
              </Button>
              <Button
                type="button"
                variant="primary"
                onClick={handleChangePassword}
                loading={loading}
                disabled={loading}
                className="flex-1"
              >
                Ubah Password
              </Button>
            </div>
          </div>
        )}
      </div>
    </Modal>
  );
};

export default ChangePasswordModal;
