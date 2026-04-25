import { useAuth } from '../../context/AuthContext';

/**
 * ProtectedComponent
 * Conditionally renders children based on user permissions or roles
 * If user doesn't have access, component is not rendered at all (hidden)
 * 
 * Usage:
 * <ProtectedComponent permission="transaction:delete">
 *   <button>Delete</button>
 * </ProtectedComponent>
 * 
 * <ProtectedComponent role="admin_merchant">
 *   <button>Edit</button>
 * </ProtectedComponent>
 * 
 * <ProtectedComponent role={['super_admin', 'admin_merchant']}>
 *   <button>Manage</button>
 * </ProtectedComponent>
 */
const ProtectedComponent = ({ 
  children, 
  permission, 
  role, 
  fallback = null 
}) => {
  const { hasPermission, hasRole } = useAuth();

  // Check permission if provided
  if (permission && !hasPermission(permission)) {
    return fallback;
  }

  // Check role if provided
  if (role && !hasRole(role)) {
    return fallback;
  }

  // If all checks pass, render children
  return children;
};

export default ProtectedComponent;
