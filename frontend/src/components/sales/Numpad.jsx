/**
 * Numpad Component
 * Touch-friendly numpad for mobile POS
 */

import { Delete } from 'lucide-react';

const Numpad = ({ onNumberClick, onClear, onBackspace }) => {
  const buttons = [
    { value: '1', label: '1' },
    { value: '2', label: '2' },
    { value: '3', label: '3' },
    { value: '4', label: '4' },
    { value: '5', label: '5' },
    { value: '6', label: '6' },
    { value: '7', label: '7' },
    { value: '8', label: '8' },
    { value: '9', label: '9' },
    { value: 'clear', label: 'C', action: onClear },
    { value: '0', label: '0' },
    { value: 'backspace', label: <Delete className="w-5 h-5 mx-auto" />, action: onBackspace },
  ];

  const handleClick = (button) => {
    if (button.action) {
      button.action();
    } else {
      onNumberClick(button.value);
    }
  };

  return (
    <div className="grid grid-cols-3 gap-2">
      {buttons.map((button) => (
        <button
          key={button.value}
          onClick={() => handleClick(button)}
          className={`
            h-14 rounded-lg font-semibold text-lg
            transition-all active:scale-95
            ${button.value === 'clear' || button.value === 'backspace'
              ? 'bg-gray-200 text-gray-700 hover:bg-gray-300 flex items-center justify-center'
              : 'bg-blue-600 text-white hover:bg-blue-700'
            }
          `}
        >
          {button.label}
        </button>
      ))}
    </div>
  );
};

export default Numpad;
