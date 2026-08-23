import { TextareaHTMLAttributes, forwardRef } from 'react';
import clsx from '../../utils/clsx';

interface TextareaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string;
  error?: string;
  helperText?: string;
}

export const Textarea = forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ className, label, error, helperText, ...props }, ref) => {
    return (
      <div className="w-full">
        {label && (
          <label className="block text-sm font-medium text-text-primary mb-1">
            {label}
          </label>
        )}
        <textarea
          ref={ref}
          className={clsx(
            'block w-full rounded-md border bg-surface-raised px-3 py-2 text-text-primary focus:outline-none focus:ring-2 focus:ring-accent sm:text-sm transition-colors resize-y min-h-[100px]',
            error ? 'border-danger focus:border-danger' : 'border-border focus:border-accent hover:border-text-muted',
            className
          )}
          {...props}
        />
        {error && (
          <p className="mt-1 text-sm text-danger">{error}</p>
        )}
        {helperText && !error && (
          <p className="mt-1 text-sm text-text-secondary">{helperText}</p>
        )}
      </div>
    );
  }
);
Textarea.displayName = 'Textarea';
