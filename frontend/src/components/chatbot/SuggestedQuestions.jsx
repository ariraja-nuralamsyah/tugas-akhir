import { Sparkles } from 'lucide-react';

const SuggestedQuestions = ({ suggestions = [], onSelect, loading = false }) => {
  if (loading) {
    return (
      <div className="flex gap-2 flex-wrap">
        {[...Array(3)].map((_, i) => (
          <div
            key={i}
            className="h-9 w-32 bg-gray-200 rounded-full animate-pulse"
          />
        ))}
      </div>
    );
  }

  if (suggestions.length === 0) {
    return null;
  }

  return (
    <div className="space-y-2">
      <div className="flex items-center gap-2 text-sm text-gray-600">
        <Sparkles className="w-4 h-4" />
        <span className="font-medium">Pertanyaan yang disarankan:</span>
      </div>
      
      <div className="flex gap-2 flex-wrap">
        {suggestions.map((suggestion, index) => (
          <button
            key={index}
            onClick={() => onSelect(suggestion)}
            className="px-4 py-2 bg-blue-50 hover:bg-blue-100 text-blue-700 text-sm rounded-full border border-blue-200 transition-colors duration-200 hover:shadow-sm"
          >
            {suggestion}
          </button>
        ))}
      </div>
    </div>
  );
};

export default SuggestedQuestions;
