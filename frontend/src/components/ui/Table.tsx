import { ReactNode } from 'react';
import clsx from '../../utils/clsx';

interface TableProps {
  children: ReactNode;
  className?: string;
}

export function Table({ children, className }: TableProps) {
  return (
    <div className="w-full overflow-auto">
      <table className={clsx('w-full text-left border-collapse', className)}>
        {children}
      </table>
    </div>
  );
}

export function TableHeader({ children }: { children: ReactNode }) {
  return <thead className="bg-white/20 backdrop-blur-sm border-b border-white/40">{children}</thead>;
}

export function TableRow({ children, className, onClick }: { children?: ReactNode; className?: string; onClick?: () => void }) {
  return <tr onClick={onClick} className={clsx('border-b border-white/20 hover:bg-white/30 transition-all duration-200', className)}>{children}</tr>;
}

export function TableHead({ children, className }: { children?: ReactNode; className?: string }) {
  return (
    <th className={clsx('px-6 py-3 text-xs font-medium text-text-secondary uppercase tracking-wider', className)}>
      {children}
    </th>
  );
}

export function TableBody({ children }: { children?: ReactNode }) {
  return <tbody className="bg-transparent divide-y divide-white/20">{children}</tbody>;
}

export function TableCell({ children, className, colSpan }: { children?: ReactNode; className?: string; colSpan?: number }) {
  return (
    <td colSpan={colSpan} className={clsx('px-6 py-4 whitespace-nowrap text-sm text-text-primary', className)}>
      {children}
    </td>
  );
}
