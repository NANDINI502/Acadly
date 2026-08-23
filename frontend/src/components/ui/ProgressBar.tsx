import clsx from '../../utils/clsx';

interface ProgressBarProps {
  progress: number;
  className?: string;
  showLabel?: boolean;
}

export function ProgressBar({ progress, className, showLabel = true }: ProgressBarProps) {
  const safeProgress = Math.min(Math.max(progress, 0), 100);
  
  return (
    <div className={clsx('w-full', className)}>
      {showLabel && (
        <div className="flex justify-between mb-1">
          <span className="text-sm font-medium text-text-primary">Progress</span>
          <span className="text-sm font-medium text-text-secondary">{Math.round(safeProgress)}%</span>
        </div>
      )}
      <div className="w-full bg-surface-sunken rounded-full h-2.5 overflow-hidden">
        <div 
          className="bg-accent h-2.5 rounded-full transition-all duration-300 ease-in-out" 
          style={{ width: `${safeProgress}%` }}
        ></div>
      </div>
    </div>
  );
}
