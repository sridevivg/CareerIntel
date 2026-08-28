import React from 'react';
import { RefreshCw, Sparkles } from 'lucide-react';

interface LoadingStateProps {
  message?: string;
  description?: string;
}

export const LoadingState: React.FC<LoadingStateProps> = ({
  message = 'Loading data...',
  description = 'Connecting to CareerIntel AI engine',
}) => {
  return (
    <div className="flex flex-col items-center justify-center p-12 text-center rounded-3xl bg-white border border-slate-200 shadow-xs animate-fade-in my-6">
      <div className="relative mb-4">
        <div className="w-12 h-12 rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-600 shadow-xs">
          <RefreshCw className="w-6 h-6 animate-spin" />
        </div>
        <div className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-purple-100 flex items-center justify-center text-purple-600">
          <Sparkles className="w-2.5 h-2.5" />
        </div>
      </div>
      <h4 className="text-sm font-bold text-slate-800 tracking-tight">{message}</h4>
      {description && <p className="text-xs text-slate-500 mt-1 max-w-sm">{description}</p>}
    </div>
  );
};
