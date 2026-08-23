import { useRef } from 'react';
import { useAntiPaste } from '../../hooks/useAntiPaste';
import clsx from '../../utils/clsx';

interface AnswerInputProps {
  value: string;
  onChange: (value: string) => void;
  status: 'idle' | 'saving' | 'saved' | 'error';
  disabled?: boolean;
}

export function AnswerInput({ value, onChange, status, disabled }: AnswerInputProps) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  
  // Use anti-paste hook
  useAntiPaste(textareaRef);

  return (
    <div className="relative">
      <div className="flex justify-between mb-2">
        <label className="block text-sm font-medium text-text-primary">
          Your Answer
        </label>
        <span className={clsx(
          'text-xs font-medium transition-opacity',
          status === 'saving' ? 'text-accent opacity-100' :
          status === 'saved' ? 'text-success opacity-100' :
          status === 'error' ? 'text-danger opacity-100' : 'opacity-0'
        )}>
          {status === 'saving' && 'Saving...'}
          {status === 'saved' && 'Saved'}
          {status === 'error' && 'Save failed'}
        </span>
      </div>
      <textarea
        ref={textareaRef}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        disabled={disabled}
        placeholder="Type your answer here..."
        className={clsx(
          'w-full h-64 p-4 bg-surface-raised border rounded-lg resize-y focus:outline-none focus:ring-2 focus:ring-accent transition-colors',
          status === 'error' ? 'border-danger' : 'border-border',
          disabled ? 'opacity-50 cursor-not-allowed bg-surface-sunken' : ''
        )}
      />
      <div className="mt-2 text-xs text-text-muted flex items-center">
        <svg className="w-4 h-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
        </svg>
        Copy-pasting is disabled for this assignment
      </div>
    </div>
  );
}
