import React from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'destructive' | 'success' | 'pastelLavender' | 'pastelBlue';
  size?: 'sm' | 'md' | 'lg' | 'icon';
  isLoading?: boolean;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', isLoading = false, children, disabled, ...props }, ref) => {
    const baseStyles = 'inline-flex items-center justify-center font-semibold transition-all duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:opacity-50 disabled:pointer-events-none cursor-pointer select-none';

    const variants = {
      primary: 'bg-indigo-600 hover:bg-indigo-700 text-white shadow-xs focus-visible:ring-indigo-500 rounded-xl',
      secondary: 'bg-white hover:bg-slate-50 text-slate-700 border border-slate-200 shadow-xs focus-visible:ring-slate-300 rounded-xl',
      outline: 'bg-transparent hover:bg-slate-100/70 text-slate-700 border border-slate-200 focus-visible:ring-slate-300 rounded-xl',
      ghost: 'bg-transparent hover:bg-slate-100 text-slate-600 hover:text-slate-900 rounded-xl',
      destructive: 'bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 focus-visible:ring-rose-400 rounded-xl',
      success: 'bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-200 focus-visible:ring-emerald-400 rounded-xl',
      pastelLavender: 'bg-[#EDE9FE] hover:bg-[#DDD6FE] text-[#5B21B6] border border-[#DDD6FE] focus-visible:ring-[#8B5CF6] rounded-xl',
      pastelBlue: 'bg-[#DBEAFE] hover:bg-[#BFDBFE] text-[#1E40AF] border border-[#BFDBFE] focus-visible:ring-[#3B82F6] rounded-xl',
    };

    const sizes = {
      sm: 'h-8 px-3 text-xs gap-1.5',
      md: 'h-9 px-4 text-xs md:text-sm gap-2',
      lg: 'h-11 px-6 text-sm md:text-base gap-2.5',
      icon: 'h-9 w-9 p-0',
    };

    return (
      <button
        ref={ref}
        disabled={disabled || isLoading}
        className={twMerge(clsx(baseStyles, variants[variant], sizes[size], className))}
        {...props}
      >
        {isLoading ? (
          <div className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin shrink-0" />
        ) : null}
        {children}
      </button>
    );
  }
);

Button.displayName = 'Button';
