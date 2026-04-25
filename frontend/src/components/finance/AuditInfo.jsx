import PropTypes from 'prop-types';
import { Clock, User, Edit } from 'lucide-react';

/**
 * AuditInfo Component
 * Displays audit trail information for a transaction
 */
const AuditInfo = ({ transaction }) => {
  const formatDateTime = (dateString) => {
    if (!dateString) return 'N/A';
    
    try {
      const date = new Date(dateString);
      return new Intl.DateTimeFormat('id-ID', {
        dateStyle: 'medium',
        timeStyle: 'short'
      }).format(date);
    } catch {
      return dateString;
    }
  };

  const hasAuditInfo = transaction?.created_by_name || transaction?.created_at;
  const hasUpdateInfo = transaction?.updated_by_name || transaction?.updated_at;

  if (!hasAuditInfo) {
    return null;
  }

  return (
    <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 space-y-3">
      <h4 className="text-sm font-semibold text-gray-700 mb-2">Informasi Audit</h4>
      
      {/* Created Info */}
      <div className="flex items-start gap-3">
        <div className="p-2 bg-blue-100 rounded-lg">
          <User className="w-4 h-4 text-blue-600" />
        </div>
        <div className="flex-1">
          <p className="text-sm font-medium text-gray-900">Dibuat oleh</p>
          <p className="text-sm text-gray-600">{transaction.created_by_name || 'Unknown'}</p>
          {transaction.created_at && (
            <div className="flex items-center gap-1 mt-1">
              <Clock className="w-3 h-3 text-gray-400" />
              <p className="text-xs text-gray-500">{formatDateTime(transaction.created_at)}</p>
            </div>
          )}
        </div>
      </div>

      {/* Updated Info */}
      {hasUpdateInfo && (
        <div className="flex items-start gap-3 pt-3 border-t border-gray-200">
          <div className="p-2 bg-orange-100 rounded-lg">
            <Edit className="w-4 h-4 text-orange-600" />
          </div>
          <div className="flex-1">
            <p className="text-sm font-medium text-gray-900">Terakhir diubah oleh</p>
            <p className="text-sm text-gray-600">{transaction.updated_by_name || 'Unknown'}</p>
            {transaction.updated_at && (
              <div className="flex items-center gap-1 mt-1">
                <Clock className="w-3 h-3 text-gray-400" />
                <p className="text-xs text-gray-500">{formatDateTime(transaction.updated_at)}</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

AuditInfo.propTypes = {
  transaction: PropTypes.shape({
    created_by_name: PropTypes.string,
    created_at: PropTypes.string,
    updated_by_name: PropTypes.string,
    updated_at: PropTypes.string,
  })
};

export default AuditInfo;
