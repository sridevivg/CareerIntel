import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles,
  FileText,
  Briefcase,
  BarChart3,
  MessageSquareCode,
  ArrowRight,
  TrendingUp,
  Target,
  Zap,
  Kanban,
} from 'lucide-react';
import { useData } from '../context/DataContext';
import { api } from '../services/api/client';
import { useAuth } from '../context/AuthContext';
import { ScoreGauge } from '../components/ScoreGauge';
import type { ReadinessScore } from '../types';
import { Button } from '../components/ui/button';
import { LoadingState } from '../components/common/LoadingState';

export const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  const {
    resumes,
    jobs,
    analyses,
    applications,
    fetchResumes,
    fetchJobs,
    fetchAnalyses,
    fetchApplications,
  } = useData();

  const [readiness, setReadiness] = useState<ReadinessScore | null>(null);
  const [loading, setLoading] = useState(() => resumes.length === 0 && jobs.length === 0);

  useEffect(() => {
    const promises: Promise<any>[] = [];
    if (resumes.length === 0) promises.push(fetchResumes());
    if (jobs.length === 0) promises.push(fetchJobs());
    if (analyses.length === 0) promises.push(fetchAnalyses());
    if (applications.length === 0) promises.push(fetchApplications());

    if (promises.length > 0) {
      Promise.all(promises).finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, [fetchResumes, fetchJobs, fetchAnalyses, fetchApplications, resumes.length, jobs.length, analyses.length, applications.length]);

  useEffect(() => {
    if (analyses.length > 0 && !readiness) {
      const latest = analyses[0];
      api.getReadiness(latest.id).then((data) => setReadiness(data)).catch(() => null);
    }
  }, [analyses, readiness]);

  if (loading) {
    return <LoadingState message="Loading your career readiness overview..." />;
  }

  const defaultResume = resumes.find((r) => r.is_default) || resumes[0];
  const overallScore = readiness?.overall_score ?? (analyses[0]?.match?.overall_score ?? 0);
  const hasAnalysis = Boolean(readiness?.overall_score || analyses[0]?.match?.overall_score);
  const readinessLabel = readiness?.label || (hasAnalysis ? (overallScore >= 80 ? 'Strong Match' : overallScore >= 60 ? 'Good' : 'Needs Improvement') : 'Pending Analysis');

  return (
    <div className="space-y-8 animate-fade-in select-none">
      {/* Welcome Banner */}
      <div className="p-8 rounded-3xl bg-white border border-slate-200 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="space-y-2">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-indigo-50 border border-indigo-200 text-indigo-700 text-xs font-semibold">
            <Sparkles className="w-3.5 h-3.5" /> Candidate Career Readiness
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold text-slate-900 tracking-tight">
            Welcome back, {user?.full_name || 'Candidate'}! 👋
          </h1>
          <p className="text-slate-500 text-xs md:text-sm max-w-xl leading-relaxed">
            Your candidate intelligence overview. Optimize resumes, match with target roles, practice adaptive mock interviews, and track applications.
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Button
            onClick={() => navigate('/analysis')}
            className="gap-2"
          >
            <Zap className="w-4 h-4" /> Run Match Analysis
          </Button>
          <Button
            variant="secondary"
            onClick={() => navigate('/interviews')}
            className="gap-2"
          >
            <MessageSquareCode className="w-4 h-4 text-purple-600" /> Start Mock Interview
          </Button>
        </div>
      </div>

      {/* 4 Quick Stat Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 md:gap-5">
        <div
          onClick={() => navigate('/resumes')}
          className="p-5 rounded-2xl bg-white border border-slate-200 hover:border-slate-300 transition-all cursor-pointer shadow-xs group"
        >
          <div className="w-9 h-9 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center mb-3 group-hover:scale-105 transition-transform">
            <FileText className="w-4 h-4" />
          </div>
          <div className="text-2xl font-extrabold text-slate-900">{resumes.length}</div>
          <div className="text-xs text-slate-500 mt-0.5 font-medium">Uploaded Resumes</div>
        </div>

        <div
          onClick={() => navigate('/jobs')}
          className="p-5 rounded-2xl bg-white border border-slate-200 hover:border-slate-300 transition-all cursor-pointer shadow-xs group"
        >
          <div className="w-9 h-9 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center mb-3 group-hover:scale-105 transition-transform">
            <Briefcase className="w-4 h-4" />
          </div>
          <div className="text-2xl font-extrabold text-slate-900">{jobs.length}</div>
          <div className="text-xs text-slate-500 mt-0.5 font-medium">Saved Target Jobs</div>
        </div>

        <div
          onClick={() => navigate('/analysis')}
          className="p-5 rounded-2xl bg-white border border-slate-200 hover:border-slate-300 transition-all cursor-pointer shadow-xs group"
        >
          <div className="w-9 h-9 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center mb-3 group-hover:scale-105 transition-transform">
            <BarChart3 className="w-4 h-4" />
          </div>
          <div className="text-2xl font-extrabold text-slate-900">{analyses.length}</div>
          <div className="text-xs text-slate-500 mt-0.5 font-medium">Match Analyses</div>
        </div>

        <div
          onClick={() => navigate('/applications')}
          className="p-5 rounded-2xl bg-white border border-slate-200 hover:border-slate-300 transition-all cursor-pointer shadow-xs group"
        >
          <div className="w-9 h-9 rounded-xl bg-pink-50 text-pink-600 flex items-center justify-center mb-3 group-hover:scale-105 transition-transform">
            <Kanban className="w-4 h-4" />
          </div>
          <div className="text-2xl font-extrabold text-slate-900">{applications.length}</div>
          <div className="text-xs text-slate-500 mt-0.5 font-medium">Applications</div>
        </div>
      </div>

      {/* Main 2-Column: Career Readiness Composite + Candidate Action Launchpad */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Career Readiness Composite Score Card */}
        <div className="lg:col-span-1 bg-white border border-slate-200 rounded-3xl p-6 shadow-xs flex flex-col justify-between space-y-6">
          <div className="space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <Target className="w-4 h-4 text-indigo-600" />
                <h3 className="font-bold text-slate-900 text-sm">Career Readiness</h3>
              </div>
              <span className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold">
                AI Composite
              </span>
            </div>

            {hasAnalysis ? (
              <>
                <div className="py-2">
                  <ScoreGauge
                    score={overallScore}
                    label={readinessLabel}
                    sublabel="Overall Preparedness"
                    size="lg"
                  />
                </div>

                <div className="space-y-2 text-xs">
                  <div className="flex items-center justify-between p-2.5 rounded-xl bg-slate-50 border border-slate-100">
                    <span className="text-slate-600">Resume Health</span>
                    <span className="font-bold text-emerald-700">
                      {readiness?.resume_score !== undefined && readiness?.resume_score !== null ? `${readiness.resume_score}%` : 'N/A'}
                    </span>
                  </div>
                  <div className="flex items-center justify-between p-2.5 rounded-xl bg-slate-50 border border-slate-100">
                    <span className="text-slate-600">Job Match Score</span>
                    <span className="font-bold text-indigo-700">
                      {readiness?.match_score !== undefined && readiness?.match_score !== null ? `${readiness.match_score}%` : 'N/A'}
                    </span>
                  </div>
                  <div className="flex items-center justify-between p-2.5 rounded-xl bg-slate-50 border border-slate-100">
                    <span className="text-slate-600">Skill Proficiency</span>
                    <span className="font-bold text-purple-700">
                      {readiness?.skill_score !== undefined && readiness?.skill_score !== null ? `${readiness.skill_score}%` : 'N/A'}
                    </span>
                  </div>
                  <div className="flex items-center justify-between p-2.5 rounded-xl bg-slate-50 border border-slate-100">
                    <span className="text-slate-600">Mock Interview</span>
                    <span className="font-bold text-amber-800">
                      {readiness?.interview_score !== undefined && readiness?.interview_score !== null ? `${readiness.interview_score}%` : 'N/A'}
                    </span>
                  </div>
                </div>
              </>
            ) : (
              <div className="py-6 px-4 rounded-2xl bg-slate-50/80 border border-dashed border-slate-200 flex flex-col items-center justify-center text-center space-y-3.5">
                <div className="w-13 h-13 rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-600 shadow-2xs">
                  <Target className="w-6 h-6" />
                </div>
                <div className="space-y-1">
                  <div className="font-bold text-slate-800 text-sm">
                    Pending Analysis
                  </div>
                  <p className="text-xs text-slate-500 max-w-[220px] leading-relaxed pt-0.5">
                    Analyze your resume to generate your readiness score.
                  </p>
                </div>
                <Button
                  onClick={() => navigate('/analysis')}
                  size="sm"
                  className="gap-2 text-xs mt-1"
                >
                  <Zap className="w-3.5 h-3.5" /> Analyze Resume
                </Button>
              </div>
            )}
          </div>

          <p className="text-[10px] text-slate-400 leading-relaxed border-t border-slate-100 pt-3">
            Measures candidate preparedness based on available evidence. Does not represent hiring probability.
          </p>
        </div>

        {/* Guided Candidate Actions */}
        <div className="lg:col-span-2 bg-white border border-slate-200 rounded-3xl p-6 shadow-xs flex flex-col justify-between space-y-4">
          <div>
            <h3 className="text-sm font-bold text-slate-900 pb-3 border-b border-slate-100 flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-indigo-600" />
              Candidate Action Center
            </h3>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 pt-4">
              <div
                onClick={() => navigate('/resumes')}
                className="p-4 rounded-2xl bg-slate-50 border border-slate-200 hover:border-indigo-300 hover:bg-white transition-all cursor-pointer flex items-center justify-between shadow-2xs"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-xl bg-indigo-50 text-indigo-700 flex items-center justify-center font-bold text-xs">
                    1
                  </div>
                  <div>
                    <h4 className="text-xs font-bold text-slate-800">Upload & Improve Resume</h4>
                    <p className="text-[11px] text-slate-500">PDF/DOCX ATS audit</p>
                  </div>
                </div>
                <ArrowRight className="w-4 h-4 text-slate-400" />
              </div>

              <div
                onClick={() => navigate('/jobs')}
                className="p-4 rounded-2xl bg-slate-50 border border-slate-200 hover:border-purple-300 hover:bg-white transition-all cursor-pointer flex items-center justify-between shadow-2xs"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-xl bg-purple-50 text-purple-700 flex items-center justify-center font-bold text-xs">
                    2
                  </div>
                  <div>
                    <h4 className="text-xs font-bold text-slate-800">Add Target Job</h4>
                    <p className="text-[11px] text-slate-500">Extract requirements</p>
                  </div>
                </div>
                <ArrowRight className="w-4 h-4 text-slate-400" />
              </div>

              <div
                onClick={() => navigate('/analysis')}
                className="p-4 rounded-2xl bg-slate-50 border border-slate-200 hover:border-emerald-300 hover:bg-white transition-all cursor-pointer flex items-center justify-between shadow-2xs"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-xl bg-emerald-50 text-emerald-700 flex items-center justify-center font-bold text-xs">
                    3
                  </div>
                  <div>
                    <h4 className="text-xs font-bold text-slate-800">Analyze Match & Gaps</h4>
                    <p className="text-[11px] text-slate-500">Detailed skill matrix</p>
                  </div>
                </div>
                <ArrowRight className="w-4 h-4 text-slate-400" />
              </div>

              <div
                onClick={() => navigate('/interviews')}
                className="p-4 rounded-2xl bg-slate-50 border border-slate-200 hover:border-pink-300 hover:bg-white transition-all cursor-pointer flex items-center justify-between shadow-2xs"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-xl bg-pink-50 text-pink-700 flex items-center justify-center font-bold text-xs">
                    4
                  </div>
                  <div>
                    <h4 className="text-xs font-bold text-slate-800">Practice Mock Interview</h4>
                    <p className="text-[11px] text-slate-500">Dynamic AI coaching</p>
                  </div>
                </div>
                <ArrowRight className="w-4 h-4 text-slate-400" />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Section: Primary Resume & Recent Applications */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Primary Resume Box */}
        <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <h3 className="font-bold text-slate-900 text-sm flex items-center gap-2">
              <FileText className="w-4 h-4 text-indigo-600" /> Primary Resume
            </h3>
            <button
              onClick={() => navigate('/resumes')}
              className="text-xs text-indigo-600 hover:text-indigo-700 font-semibold cursor-pointer"
            >
              Manage Resumes &rarr;
            </button>
          </div>

          {defaultResume ? (
            <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 flex items-start justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-slate-800 text-xs">{defaultResume.original_filename}</span>
                  {defaultResume.is_default && (
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-indigo-50 text-indigo-700 border border-indigo-200">
                      Default
                    </span>
                  )}
                </div>
                <p className="text-[11px] text-slate-500 mt-1">
                  Status: <span className="text-emerald-700 capitalize font-medium">{defaultResume.parse_status}</span> &bull; {(defaultResume.file_size_bytes / 1024).toFixed(1)} KB
                </p>
                {defaultResume.parsed_data?.skills && (
                  <div className="flex flex-wrap gap-1.5 mt-3">
                    {defaultResume.parsed_data.skills.slice(0, 5).map((skill, idx) => (
                      <span key={idx} className="px-2.5 py-0.5 rounded-lg text-[10px] bg-white text-slate-700 border border-slate-200 font-medium">
                        {skill}
                      </span>
                    ))}
                    {defaultResume.parsed_data.skills.length > 5 && (
                      <span className="text-[10px] text-slate-400 self-center">
                        +{defaultResume.parsed_data.skills.length - 5} more
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="text-center py-6 text-slate-400 text-xs">
              No resumes uploaded yet.{' '}
              <button onClick={() => navigate('/resumes')} className="text-indigo-600 underline font-semibold cursor-pointer">
                Upload your first resume
              </button>
            </div>
          )}
        </div>

        {/* Recent Applications Tracker */}
        <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <h3 className="font-bold text-slate-900 text-sm flex items-center gap-2">
              <Kanban className="w-4 h-4 text-purple-600" /> Recent Applications
            </h3>
            <button
              onClick={() => navigate('/applications')}
              className="text-xs text-purple-600 hover:text-purple-700 font-semibold cursor-pointer"
            >
              View Pipeline &rarr;
            </button>
          </div>

          {applications.length > 0 ? (
            <div className="space-y-2.5">
              {applications.slice(0, 3).map((app) => (
                <div
                  key={app.id}
                  className="flex items-center justify-between p-3 rounded-2xl bg-slate-50 border border-slate-200 text-xs"
                >
                  <div>
                    <h5 className="font-semibold text-slate-800">{app.job_title || 'Position'}</h5>
                    <p className="text-[11px] text-slate-500">{app.company_name || 'Company'}</p>
                  </div>
                  <span
                    className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold ${
                      app.status === 'Selected'
                        ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                        : app.status === 'Interview'
                        ? 'bg-indigo-50 text-indigo-700 border border-indigo-200'
                        : app.status === 'Rejected'
                        ? 'bg-rose-50 text-rose-700 border border-rose-200'
                        : 'bg-slate-100 text-slate-700 border border-slate-200'
                    }`}
                  >
                    {app.status}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-6 text-slate-400 text-xs">
              No applications tracked yet.{' '}
              <button onClick={() => navigate('/applications')} className="text-purple-600 underline font-semibold cursor-pointer">
                Track your first application
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
