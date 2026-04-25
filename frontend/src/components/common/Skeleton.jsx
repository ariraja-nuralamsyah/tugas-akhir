const Skeleton = ({ 
  width = 'w-full',
  height = 'h-4',
  className = '',
  variant = 'default'
}) => {
  const variants = {
    default: 'rounded',
    circle: 'rounded-full',
    text: 'rounded',
    card: 'rounded-lg',
  };

  return (
    <div 
      className={`
        ${width} ${height} ${variants[variant]} 
        bg-gray-200 animate-shimmer ${className}
      `}
    />
  );
};

// Skeleton for transaction card
export const TransactionSkeleton = () => {
  return (
    <div className="bg-white p-4 rounded-lg border border-gray-200">
      <div className="flex items-center justify-between">
        <div className="flex-1">
          <Skeleton width="w-32" height="h-5" className="mb-2" />
          <Skeleton width="w-24" height="h-4" />
        </div>
        <div className="text-right">
          <Skeleton width="w-28" height="h-6" className="mb-2" />
          <Skeleton width="w-20" height="h-4" />
        </div>
      </div>
    </div>
  );
};

// Skeleton for summary card
export const SummaryCardSkeleton = () => {
  return (
    <div className="bg-white p-6 rounded-lg border border-gray-200">
      <div className="flex items-center justify-between mb-4">
        <Skeleton variant="circle" width="w-12" height="h-12" />
        <Skeleton width="w-16" height="h-6" />
      </div>
      <Skeleton width="w-24" height="h-4" className="mb-2" />
      <Skeleton width="w-32" height="h-8" className="mb-1" />
      <Skeleton width="w-20" height="h-4" />
    </div>
  );
};

export default Skeleton;
