import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ToastProvider } from './context/ToastContext';
import PrivateRoute from './components/PrivateRoute';
import LoginPage from './pages/auth/LoginPage';
import RegisterPage from './pages/auth/RegisterPage';
import DashboardPage from './pages/dashboard/DashboardPage';
import TransactionListPage from './pages/transactions/TransactionListPage';
import ImportTransactionsPage from './pages/transactions/ImportTransactionsPage';
import ProfilePage from './pages/profile/ProfilePage';
import ChatbotPage from './pages/chatbot/ChatbotPage';
import ReportsPage from './pages/reports/ReportsPage';
import MerchantListPage from './pages/merchants/MerchantListPage';
import PendingUsersPage from './pages/merchants/PendingUsersPage';
import CategoryListPage from './pages/categories/CategoryListPage';
import ProductListPage from './pages/products/ProductListPage';
import SalesPage from './pages/sales/SalesPage';

function App() {
  return (
    <Router>
      <AuthProvider>
        <ToastProvider>
          <Routes>
            {/* Redirect root to login */}
            <Route path="/" element={<Navigate to="/login" replace />} />
            
            {/* Public routes */}
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            
          {/* Protected routes */}
          <Route
            path="/dashboard"
            element={
              <PrivateRoute>
                <DashboardPage />
              </PrivateRoute>
            }
          />
          <Route
            path="/transactions"
            element={
              <PrivateRoute>
                <TransactionListPage />
              </PrivateRoute>
            }
          />
          <Route
            path="/transactions/import"
            element={
              <PrivateRoute>
                <ImportTransactionsPage />
              </PrivateRoute>
            }
          />
          <Route
            path="/profile"
            element={
              <PrivateRoute>
                <ProfilePage />
              </PrivateRoute>
            }
          />
          <Route
            path="/chatbot"
            element={
              <PrivateRoute>
                <ChatbotPage />
              </PrivateRoute>
            }
          />
          <Route
            path="/reports"
            element={
              <PrivateRoute>
                <ReportsPage />
              </PrivateRoute>
            }
          />
          <Route
            path="/merchants"
            element={
              <PrivateRoute>
                <MerchantListPage />
              </PrivateRoute>
            }
          />
          <Route
            path="/pending-users"
            element={
              <PrivateRoute>
                <PendingUsersPage />
              </PrivateRoute>
            }
          />
          <Route
            path="/categories"
            element={
              <PrivateRoute>
                <CategoryListPage />
              </PrivateRoute>
            }
          />
          <Route
            path="/products"
            element={
              <PrivateRoute>
                <ProductListPage />
              </PrivateRoute>
            }
          />
          <Route
            path="/sales"
            element={
              <PrivateRoute>
                <SalesPage />
              </PrivateRoute>
            }
          />
            
            {/* Catch all - redirect to login */}
            <Route path="*" element={<Navigate to="/login" replace />} />
          </Routes>
        </ToastProvider>
      </AuthProvider>
    </Router>
  );
}

export default App;
