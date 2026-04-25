import { createContext, useContext, useState, useEffect } from 'react';
import authService from '../services/authService';

const AuthContext = createContext(null);

// eslint-disable-next-line react-refresh/only-export-components
export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  // Initialize auth state from localStorage
  useEffect(() => {
    const initAuth = () => {
      const token = authService.getToken();
      const savedUser = authService.getCurrentUser();
      
      if (token && savedUser) {
        setUser(savedUser);
        setIsAuthenticated(true);
      }
      
      setLoading(false);
    };

    initAuth();
  }, []);

  // Check if user has specific permission
  const hasPermission = (permission) => {
    if (!user || !user.permissions) return false;
    return user.permissions.includes(permission);
  };

  // Check if user has specific role
  const hasRole = (role) => {
    if (!user || !user.role) return false;
    if (Array.isArray(role)) {
      return role.includes(user.role);
    }
    return user.role === role;
  };

  // Check if user is super admin
  const isSuperAdmin = () => {
    return hasRole('super_admin');
  };

  // Check if user is admin merchant
  const isAdminMerchant = () => {
    return hasRole('admin_merchant');
  };

  // Check if user is accountant
  const isAccountant = () => {
    return hasRole('accountant_merchant');
  };

  // Check if user can modify (update/delete) transactions
  const canModifyTransaction = () => {
    return hasRole('admin_merchant');
  };

  // Check if user can manage categories
  const canManageCategories = () => {
    return hasRole(['super_admin', 'admin_merchant']);
  };

  // Check if user can manage merchants
  const canManageMerchants = () => {
    return hasRole('super_admin');
  };

  // Login function
  const login = async (credentials) => {
    try {
      const data = await authService.login(credentials);
      setUser(data.user);
      setIsAuthenticated(true);
      return { success: true, data };
    } catch (error) {
      return { 
        success: false, 
        error: error.message || 'Login gagal. Silakan coba lagi.' 
      };
    }
  };

  // Register function
  const register = async (userData) => {
    try {
      const data = await authService.register(userData);
      // Auto login after successful registration
      if (data.token) {
        localStorage.setItem('token', data.token);
        localStorage.setItem('user', JSON.stringify(data.user));
        setUser(data.user);
        setIsAuthenticated(true);
      }
      return { success: true, data };
    } catch (error) {
      return { 
        success: false, 
        error: error.message || 'Registrasi gagal. Silakan coba lagi.' 
      };
    }
  };

  // Logout function
  const logout = async () => {
    try {
      await authService.logout();
    } finally {
      setUser(null);
      setIsAuthenticated(false);
    }
  };

  // Update profile function
  const updateProfile = async (profileData) => {
    try {
      const data = await authService.updateProfile(profileData);
      setUser(data.user);
      return { success: true, data };
    } catch (error) {
      return { 
        success: false, 
        error: error.message || 'Update profil gagal. Silakan coba lagi.' 
      };
    }
  };

  // Change password function
  const changePassword = async (passwordData) => {
    try {
      const data = await authService.changePassword(passwordData);
      return { success: true, data };
    } catch (error) {
      return { 
        success: false, 
        error: error.message || 'Ubah password gagal. Silakan coba lagi.' 
      };
    }
  };

  const value = {
    user,
    loading,
    isAuthenticated,
    login,
    register,
    logout,
    updateProfile,
    changePassword,
    // Permission & Role checks
    hasPermission,
    hasRole,
    isSuperAdmin,
    isAdminMerchant,
    isAccountant,
    canModifyTransaction,
    canManageCategories,
    canManageMerchants,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export default AuthContext;
