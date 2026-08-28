import React from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: 'default' | 'secondary' | 'success' | 'warning' | 'destructive' | 'pastelLavender' | 'pastelBlue' | 'pastelEmerald' | 'pastelAmber' | 'pastelPink';
}

export const Badge: React.FC<BadgeProps> = ({ className, variant = 'default', children, ...props }) => {
  const baseStyles = 'inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-semibold transition-colors border select-none';

  const variants = {
    default: 'bg-indigo-50 text-indigo-700 border-indigo-200',
    secondary: 'bg-slate-100 text-slate-700 border-slate-200',
    success: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    warning: 'bg-amber-50 text-amber-800 border-amber-200',
    destructive: 'bg-rose-50 text-rose-700 border-rose-200',
    pastelLavender: 'bg-[#EDE9FE] text-[#5B21B6] border-[#DDD6FE]',
    pastelBlue: 'bg-[#DBEAFE] text-[#1E40AF] border-[#BFDBFE]',
    pastelEmerald: 'bg-[#DCFCE7] text-[#166534] border-[#BBF7D0]',
    pastelAmber: 'bg-[#FEF3C7] text-[#92400E] border-[#FDE68A]',
    pastelPink: 'bg-[#FCE7F3] text-[#9D174D] border-[#FBCFE8]',
  };

  return (
    <span className={twMerge(clsx(baseStyles, variants[variant], className))} {...props}>
      {children}
    </span>
  );
};
