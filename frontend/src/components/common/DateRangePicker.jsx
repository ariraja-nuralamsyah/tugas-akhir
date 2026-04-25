import { useState } from 'react';
import { Calendar, X } from 'lucide-react';
import { format, startOfDay, endOfDay, startOfWeek, endOfWeek, startOfMonth, endOfMonth, startOfYear, endOfYear, subDays, subWeeks, subMonths, subYears } from 'date-fns';

/**
 * DateRangePicker Component
 * Custom date range picker compatible with React 19
 * Uses native HTML date inputs with quick filter buttons
 */
const DateRangePicker = ({ startDate, endDate, onChange, onClear }) => {
  const [showQuickFilters, setShowQuickFilters] = useState(false);

  // Format date for input (YYYY-MM-DD)
  const formatForInput = (date) => {
    if (!date) return '';
    return format(new Date(date), 'yyyy-MM-dd');
  };

  // Handle start date change
  const handleStartDateChange = (e) => {
    const value = e.target.value;
    if (value) {
      const date = startOfDay(new Date(value));
      onChange({ startDate: date, endDate });
    } else {
      onChange({ startDate: null, endDate });
    }
  };

  // Handle end date change
  const handleEndDateChange = (e) => {
    const value = e.target.value;
    if (value) {
      const date = endOfDay(new Date(value));
      onChange({ startDate, endDate: date });
    } else {
      onChange({ startDate, endDate: null });
    }
  };

  // Quick filter presets
  const quickFilters = [
    {
      label: 'Hari Ini',
      getValue: () => ({
        startDate: startOfDay(new Date()),
        endDate: endOfDay(new Date())
      })
    },
    {
      label: 'Kemarin',
      getValue: () => ({
        startDate: startOfDay(subDays(new Date(), 1)),
        endDate: endOfDay(subDays(new Date(), 1))
      })
    },
    {
      label: 'Minggu Ini',
      getValue: () => ({
        startDate: startOfWeek(new Date(), { weekStartsOn: 1 }),
        endDate: endOfWeek(new Date(), { weekStartsOn: 1 })
      })
    },
    {
      label: 'Minggu Lalu',
      getValue: () => {
        const lastWeek = subWeeks(new Date(), 1);
        return {
          startDate: startOfWeek(lastWeek, { weekStartsOn: 1 }),
          endDate: endOfWeek(lastWeek, { weekStartsOn: 1 })
        };
      }
    },
    {
      label: 'Bulan Ini',
      getValue: () => ({
        startDate: startOfMonth(new Date()),
        endDate: endOfMonth(new Date())
      })
    },
    {
      label: 'Bulan Lalu',
      getValue: () => {
        const lastMonth = subMonths(new Date(), 1);
        return {
          startDate: startOfMonth(lastMonth),
          endDate: endOfMonth(lastMonth)
        };
      }
    },
    {
      label: 'Tahun Ini',
      getValue: () => ({
        startDate: startOfYear(new Date()),
        endDate: endOfYear(new Date())
      })
    },
    {
      label: 'Tahun Lalu',
      getValue: () => {
        const lastYear = subYears(new Date(), 1);
        return {
          startDate: startOfYear(lastYear),
          endDate: endOfYear(lastYear)
        };
      }
    }
  ];

  // Apply quick filter
  const applyQuickFilter = (filter) => {
    const { startDate, endDate } = filter.getValue();
    onChange({ startDate, endDate });
    setShowQuickFilters(false);
  };

  // Format display date
  const formatDisplay = (date) => {
    if (!date) return '';
    return format(new Date(date), 'dd/MM/yyyy');
  };

  const hasDateRange = startDate || endDate;

  return (
    <div className="relative">
      <div className="flex items-center gap-2 flex-wrap">
        {/* Start Date Input */}
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium text-gray-700">Dari:</label>
          <input
            type="date"
            value={formatForInput(startDate)}
            onChange={handleStartDateChange}
            max={formatForInput(endDate || new Date())}
            className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>

        {/* End Date Input */}
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium text-gray-700">Sampai:</label>
          <input
            type="date"
            value={formatForInput(endDate)}
            onChange={handleEndDateChange}
            min={formatForInput(startDate)}
            max={formatForInput(new Date())}
            className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>

        {/* Quick Filters Button */}
        <button
          type="button"
          onClick={() => setShowQuickFilters(!showQuickFilters)}
          className="px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors flex items-center gap-2"
        >
          <Calendar className="w-4 h-4" />
          <span>Filter Cepat</span>
        </button>

        {/* Clear Button */}
        {hasDateRange && (
          <button
            type="button"
            onClick={onClear}
            className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors flex items-center gap-2"
          >
            <X className="w-4 h-4" />
            <span>Hapus Filter</span>
          </button>
        )}
      </div>

      {/* Display Selected Range */}
      {hasDateRange && (
        <div className="mt-2 text-sm text-gray-600">
          <span className="font-medium">Periode: </span>
          {startDate && <span>{formatDisplay(startDate)}</span>}
          {startDate && endDate && <span> - </span>}
          {endDate && <span>{formatDisplay(endDate)}</span>}
        </div>
      )}

      {/* Quick Filters Dropdown */}
      {showQuickFilters && (
        <div className="absolute top-full left-0 mt-2 bg-white border border-gray-200 rounded-lg shadow-lg z-10 min-w-[200px]">
          <div className="p-2">
            <div className="text-sm font-medium text-gray-700 px-3 py-2">
              Filter Cepat
            </div>
            <div className="space-y-1">
              {quickFilters.map((filter, index) => (
                <button
                  key={index}
                  type="button"
                  onClick={() => applyQuickFilter(filter)}
                  className="w-full text-left px-3 py-2 text-sm text-gray-700 hover:bg-gray-100 rounded transition-colors"
                >
                  {filter.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Backdrop to close dropdown */}
      {showQuickFilters && (
        <div
          className="fixed inset-0 z-0"
          onClick={() => setShowQuickFilters(false)}
        />
      )}
    </div>
  );
};

export default DateRangePicker;
