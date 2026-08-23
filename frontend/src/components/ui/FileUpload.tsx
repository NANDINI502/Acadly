import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import clsx from '../../utils/clsx';

interface FileUploadProps {
  onFileSelect: (file: File) => void;
  accept?: Record<string, string[]>;
  maxSize?: number;
  label?: string;
  description?: string;
  className?: string;
}

export function FileUpload({ onFileSelect, accept, maxSize = 10485760, label, description, className }: FileUploadProps) {
  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      onFileSelect(acceptedFiles[0]);
    }
  }, [onFileSelect]);

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept,
    maxSize,
    multiple: false
  });

  return (
    <div className={className}>
      {label && <label className="block text-sm font-medium text-text-primary mb-2">{label}</label>}
      <div
        {...getRootProps()}
        className={clsx(
          'border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors',
          isDragActive ? 'border-accent bg-accent/5' : 'border-border hover:border-text-muted hover:bg-surface-sunken',
          isDragReject && 'border-danger bg-danger/5'
        )}
      >
        <input {...getInputProps()} />
        <div className="flex flex-col items-center justify-center space-y-2">
          <svg className="w-8 h-8 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          {isDragActive ? (
            <p className="text-accent font-medium">Drop the student roster here ...</p>
          ) : (
            <div className="text-text-secondary text-sm">
              <span className="font-medium text-accent hover:underline">Click to upload</span> or drag and drop roster
            </div>
          )}
          <p className="text-xs text-text-muted">
            {description || `Excel (.xlsx, .xls) or CSV (.csv) up to ${Math.round(maxSize / 1024 / 1024)}MB`}
          </p>
        </div>
      </div>
    </div>
  );
}
