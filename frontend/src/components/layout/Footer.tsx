import React from 'react';
import { Sparkles } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="bg-white border-t border-slate-200 py-12 px-6 select-none">
      <div className="max-w-[1200px] mx-auto flex flex-col md:flex-row items-center justify-between gap-6 text-xs text-slate-500">
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-lg bg-indigo-600 flex items-center justify-center text-white">
            <Sparkles className="w-3.5 h-3.5" />
          </div>
          <span className="font-extrabold text-slate-900 text-sm tracking-tight">CareerIntel</span>
          <span className="text-slate-400">&bull; AI-Powered Candidate Career Platform</span>
        </div>

        <div className="flex items-center gap-6 font-medium">
          <a href="#features" className="hover:text-indigo-600 transition-colors">
            Features
          </a>
          <a href="#ats" className="hover:text-indigo-600 transition-colors">
            ATS Engine
          </a>
          <a href="#mock-interview" className="hover:text-indigo-600 transition-colors">
            Mock Interview
          </a>
        </div>

        <div className="text-[11px] text-slate-400">
          &copy; {new Date().getFullYear()} CareerIntel Platform. All rights reserved.
        </div>
      </div>
    </footer>
  );
};
