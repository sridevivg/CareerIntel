import React from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { LogOut, ShieldCheck } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

export const Header: React.FC = () => {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const getPageTitle = () => {
    switch (location.pathname) {
      case '/dashboard':
        return 'Career Readiness Overview';
      case '/resumes':
        return 'Resume Management & AI Optimization';
      case '/jobs':
        return 'Job Description Intelligence';
      case '/analysis':
        return 'Resume-to-JD Match & ATS Diagnostics';
      case '/interviews':
        return 'Adaptive AI Mock Interview';
      case '/applications':
        return 'Job Application Pipeline Tracker';
      case '/feedback':
        return 'Rejection Intelligence & Roadmap';
      case '/profile':
        return 'Candidate Profile & Career Targets';
      default:
        return 'Career Intelligence Platform';
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <header className="h-16 bg-white border-b border-slate-200 px-6 flex items-center justify-between sticky top-0 z-20 shadow-2xs">
      <div className="flex items-center gap-3">
        <h2 className="text-base font-bold text-slate-900 tracking-tight">{getPageTitle()}</h2>
        <span className="px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
          <ShieldCheck className="w-3 h-3" /> System Connected
        </span>
      </div>

      <div className="flex items-center gap-3">
        {user && (
          <div className="flex items-center gap-2">
            <button
              onClick={() => navigate('/profile')}
              className="flex items-center gap-2 px-3 py-1.5 rounded-xl text-xs font-semibold text-slate-700 hover:text-slate-900 bg-white hover:bg-slate-50 border border-slate-200 transition-colors shadow-2xs cursor-pointer"
            >
              <div className="w-5 h-5 rounded-md bg-indigo-100 text-indigo-700 font-bold flex items-center justify-center text-[10px]">
                {user.full_name?.charAt(0) || 'U'}
              </div>
              <span className="max-w-[140px] truncate">{user.full_name}</span>
            </button>
            <button
              onClick={handleLogout}
              className="p-2 rounded-xl text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition-colors cursor-pointer border border-transparent hover:border-rose-200"
              title="Sign Out"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        )}
      </div>
    </header>
  );
};
