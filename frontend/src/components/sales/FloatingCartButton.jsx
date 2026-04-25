/**
 * Floating Cart Button
 * Fixed position button for mobile cart access
 * Only visible on mobile (< 1024px)
 */

import { ShoppingCart } from 'lucide-react';

const FloatingCartButton = ({ itemCount, onClick }) => {
  return (
    <button
      onClick={onClick}
      className="
        fixed bottom-6 right-6 z-50
        w-14 h-14 rounded-full
        bg-blue-600 hover:bg-blue-700
        text-white shadow-lg
        flex items-center justify-center
        transition-all duration-200
        hover:scale-110 active:scale-95
        lg:hidden
      "
      aria-label="Open cart"
    >
      <ShoppingCart className="w-6 h-6" />
      
      {/* Badge */}
      {itemCount > 0 && (
        <span className="
          absolute -top-1 -right-1
          w-6 h-6 rounded-full
          bg-red-500 text-white
          text-xs font-bold
          flex items-center justify-center
          animate-pulse
        ">
          {itemCount > 99 ? '99+' : itemCount}
        </span>
      )}
    </button>
  );
};

export default FloatingCartButton;
