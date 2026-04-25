import { Tag, Edit2, Trash2, ToggleLeft, ToggleRight } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

const CategoryCard = ({ category, onEdit, onDelete }) => {
  const { user } = useAuth();
  
  const typeColors = {
    income: 'bg-green-100 text-green-800 border-green-200',
    expense: 'bg-red-100 text-red-800 border-red-200',
  };

  const typeLabels = {
    income: 'Pemasukan',
    expense: 'Pengeluaran',
  };

  return (
    <div className={`bg-white rounded-lg border-2 p-4 hover:shadow-md transition-shadow ${
      !category.is_active ? 'opacity-60' : ''
    }`}>
      <div className="flex items-start justify-between">
        <div className="flex-1">
          {/* Category Name */}
          <div className="flex items-center gap-2 mb-2">
            <Tag className="w-5 h-5 text-gray-400" />
            <h3 className="text-lg font-semibold text-gray-900">
              {category.name}
            </h3>
          </div>

          {/* Badges */}
          <div className="flex flex-wrap gap-2 mb-3">
            {/* Type Badge */}
            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${
              typeColors[category.type]
            }`}>
              {typeLabels[category.type]}
            </span>

            {/* Default Badge */}
            {category.is_default && (
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800 border border-blue-200">
                Default
              </span>
            )}

            {/* Custom Badge */}
            {!category.is_default && (
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-800 border border-purple-200">
                Custom
              </span>
            )}

            {/* Status Badge */}
            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${
              category.is_active
                ? 'bg-green-100 text-green-800 border-green-200'
                : 'bg-gray-100 text-gray-800 border-gray-200'
            }`}>
              {category.is_active ? 'Aktif' : 'Nonaktif'}
            </span>
          </div>

          {/* Created By */}
          {category.created_by_name && (
            <p className="text-sm text-gray-500">
              Dibuat oleh: {category.created_by_name}
            </p>
          )}
        </div>

        {/* Action Buttons */}
        <div className="flex items-center gap-2 ml-4">
          {/* Toggle Button - Only for custom categories and admin_merchant */}
          {/* {!category.is_default && user?.role === 'admin_merchant' && (
            <button
              onClick={() => onToggle(category)}
              className={`p-2 rounded-lg transition-colors ${
                category.is_active
                  ? 'text-green-600 hover:bg-green-50'
                  : 'text-gray-400 hover:bg-gray-50'
              }`}
              title={category.is_active ? 'Nonaktifkan' : 'Aktifkan'}
            >
              {category.is_active ? (
                <ToggleRight className="w-5 h-5" />
              ) : (
                <ToggleLeft className="w-5 h-5" />
              )}
            </button>
          )} */}

          {/* Edit Button - Only for custom categories and admin_merchant */}
          {!category.is_default && user?.role === 'admin_merchant' && (
            <button
              onClick={() => onEdit(category)}
              className="p-2 text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
              title="Edit"
            >
              <Edit2 className="w-5 h-5" />
            </button>
          )}

          {/* Delete Button - Only for custom categories and admin_merchant */}
          {!category.is_default && user?.role === 'admin_merchant' && (
            <button
              onClick={() => onDelete(category)}
              className="p-2 text-red-600 hover:bg-red-50 rounded-lg transition-colors"
              title="Hapus"
            >
              <Trash2 className="w-5 h-5" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default CategoryCard;
