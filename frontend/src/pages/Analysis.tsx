import React, { useEffect, useState } from 'react';
import {
  Zap,
  BarChart3,
  CheckCircle2,
  AlertTriangle,
  Layers,
  Sparkles,
  RefreshCw,
} from 'lucide-react';
import confetti from 'canvas-confetti';
import { ScoreGauge } from '../components/ScoreGauge';
import { useData } from '../context/DataContext';
import { api } from '../services/api/client';
import type { SkillGapItem } from '../types';
import { Button } from '../components/ui/button';
import { LoadingState } from '../components/common/LoadingState';

export const Analysis: React.FC = () => {
  const {
    resumes,
    selectedResume,
    setSelectedResume,
    jobs,
    selectedJob,
    setSelectedJob,
    analyses,
    selectedAnalysis,
    setSelectedAnalysis,
    addAnalysis,
    fetchResumes,
    fetchJobs,
    fetchAnalyses,
  } = useData();

  // Selector state for new analysis
  const [selectedResumeId, setSelectedResumeId] = useState<string>(() => {
    return selectedResume?.id || (resumes.length > 0 ? (resumes.find((r) => r.is_default) || resumes[0]).id : '');
  });
  const [selectedJobId, setSelectedJobId] = useState<string>(() => {
    return selectedJob?.id || (jobs.length > 0 ? jobs[0].id : '');
  });

  const [runningAnalysis, setRunningAnalysis] = useState(false);
  const [loading, setLoading] = useState(() => resumes.length === 0 || jobs.length === 0);
  const [error, setError] = useState<string | null>(null);
  const [skillFilter, setSkillFilter] = useState<'all' | 'strong' | 'partial' | 'missing' | 'critical'>('all');

  useEffect(() => {
    const promises: Promise<any>[] = [];
    if (resumes.length === 0) promises.push(fetchResumes());
    if (jobs.length === 0) promises.push(fetchJobs());
    if (analyses.length === 0) promises.push(fetchAnalyses());

    if (promises.length > 0) {
      Promise.all(promises).finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, [fetchResumes, fetchJobs, fetchAnalyses, resumes.length, jobs.length, analyses.length]);

  // Sync selected IDs if not yet set and data arrives
  useEffect(() => {
    if (!selectedResumeId && resumes.length > 0) {
      const def = selectedResume?.id || (resumes.find((r) => r.is_default) || resumes[0]).id;
      setSelectedResumeId(def);
    }
  }, [resumes, selectedResume, selectedResumeId]);

  useEffect(() => {
    if (!selectedJobId && jobs.length > 0) {
      const def = selectedJob?.id || jobs[0].id;
      setSelectedJobId(def);
    }
  }, [jobs, selectedJob, selectedJobId]);

  const handleResumeSelect = (id: string) => {
    setSelectedResumeId(id);
    const matched = resumes.find((r) => r.id === id) || null;
    setSelectedResume(matched);

    // If an existing analysis for this pair exists, display it
    if (id && selectedJobId) {
      const existing = analyses.find((a) => a.resume_id === id && a.job_id === selectedJobId);
      if (existing) setSelectedAnalysis(existing);
    }
  };

  const handleJobSelect = (id: string) => {
    setSelectedJobId(id);
    const matched = jobs.find((j) => j.id === id) || null;
    setSelectedJob(matched);

    // If an existing analysis for this pair exists, display it
    if (selectedResumeId && id) {
      const existing = analyses.find((a) => a.resume_id === selectedResumeId && a.job_id === id);
      if (existing) setSelectedAnalysis(existing);
    }
  };

  const handleRunAnalysis = async () => {
    if (!selectedResumeId || !selectedJobId) {
      setError('Please select both a resume and a target job to analyze.');
      return;
    }

    setRunningAnalysis(true);
    setError(null);

    try {
      const result = await api.createAnalysis(selectedResumeId, selectedJobId);
      addAnalysis(result);

      if ((result.match?.overall_score || 0) >= 80) {
        confetti({
          particleCount: 80,
          spread: 70,
          origin: { y: 0.6 },
        });
      }
    } catch (err: any) {
      setError(err.message || 'Analysis failed to run.');
    } finally {
      setRunningAnalysis(false);
    }
  };

  if (loading) {
    return <LoadingState message="Loading match & ATS diagnostics..." />;
  }

  // Skill gaps filtered list
  const allSkills: SkillGapItem[] = selectedAnalysis?.skill_gaps || [];
  const filteredSkills = allSkills.filter((s) => {
    if (skillFilter === 'all') return true;
    return s.status === skillFilter;
  });

  return (
    <div className="space-y-8 animate-fade-in select-none">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
            Analysis & ATS Diagnostics
          </h1>
          <p className="text-xs md:text-sm text-slate-500 mt-1">
            Compare candidate resume against target job postings with deep semantic matching, ATS breakdown, and skill matrix.
          </p>
        </div>
      </div>

      {/* New Analysis Trigger Bar */}
      <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-xs space-y-4">
        <div className="flex items-center gap-2">
          <Zap className="w-4 h-4 text-indigo-600" />
          <h3 className="font-bold text-slate-900 text-sm">Run Match Analysis</h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-center">
          <div>
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1.5">
              Select Resume
            </label>
            <select
              value={selectedResumeId}
              onChange={(e) => handleResumeSelect(e.target.value)}
              className="w-full p-2.5 rounded-xl bg-white border border-slate-300 text-xs text-slate-800 focus:outline-none focus:border-indigo-500 shadow-xs"
            >
              {resumes.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.original_filename} {r.is_default ? '(Default)' : ''}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1.5">
              Select Target Job
            </label>
            <select
              value={selectedJobId}
              onChange={(e) => handleJobSelect(e.target.value)}
              className="w-full p-2.5 rounded-xl bg-white border border-slate-300 text-xs text-slate-800 focus:outline-none focus:border-indigo-500 shadow-xs"
            >
              {jobs.map((j) => (
                <option key={j.id} value={j.id}>
                  {j.job_title} ({j.company || 'Unknown'})
                </option>
              ))}
            </select>
          </div>

          <div className="md:pt-5">
            <Button
              onClick={handleRunAnalysis}
              disabled={runningAnalysis || !selectedResumeId || !selectedJobId}
              className="w-full h-10 gap-2"
            >
              {runningAnalysis ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Computing Analysis...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  <span>Run AI Match Analysis</span>
                </>
              )}
            </Button>
          </div>
        </div>

        {error && (
          <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}
      </div>

      {/* Main Analysis Display */}
      {selectedAnalysis ? (
        <div className="space-y-6">
          {/* Top Overview Gauges (Match, ATS, Health) */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Match Score */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs flex flex-col items-center justify-between space-y-4">
              <span className="text-xs uppercase font-bold text-indigo-700 tracking-wider">
                Resume &bull; JD Match Score
              </span>
              <ScoreGauge
                score={selectedAnalysis.match?.overall_score || 0}
                label={
                  (selectedAnalysis.match?.overall_score || 0) >= 80
                    ? 'Strong Match'
                    : 'Moderate Match'
                }
                size="lg"
              />
              <div className="grid grid-cols-2 gap-2 w-full pt-3 border-t border-slate-100 text-[11px]">
                <div className="text-center p-2 rounded-xl bg-slate-50 border border-slate-100">
                  <span className="text-slate-500 block text-[10px]">Skill Match</span>
                  <span className="font-bold text-indigo-700">
                    {selectedAnalysis.match?.skill_match || 0}%
                  </span>
                </div>
                <div className="text-center p-2 rounded-xl bg-slate-50 border border-slate-100">
                  <span className="text-slate-500 block text-[10px]">Keyword Cov.</span>
                  <span className="font-bold text-indigo-700">
                    {selectedAnalysis.match?.keyword_coverage || 0}%
                  </span>
                </div>
              </div>
            </div>

            {/* ATS Compatibility Score */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs flex flex-col items-center justify-between space-y-4">
              <span className="text-xs uppercase font-bold text-purple-700 tracking-wider">
                ATS Compatibility
              </span>
              <ScoreGauge
                score={selectedAnalysis.ats?.overall_score || 0}
                label="ATS Screening"
                size="lg"
              />
              <div className="grid grid-cols-2 gap-2 w-full pt-3 border-t border-slate-100 text-[11px]">
                <div className="text-center p-2 rounded-xl bg-slate-50 border border-slate-100">
                  <span className="text-slate-500 block text-[10px]">Structure</span>
                  <span className="font-bold text-purple-700">
                    {selectedAnalysis.ats?.structure || 0}%
                  </span>
                </div>
                <div className="text-center p-2 rounded-xl bg-slate-50 border border-slate-100">
                  <span className="text-slate-500 block text-[10px]">Formatting</span>
                  <span className="font-bold text-purple-700">
                    {selectedAnalysis.ats?.formatting || 0}%
                  </span>
                </div>
              </div>
            </div>

            {/* Resume Health Score */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs flex flex-col items-center justify-between space-y-4">
              <span className="text-xs uppercase font-bold text-emerald-700 tracking-wider">
                Resume Health
              </span>
              <ScoreGauge
                score={selectedAnalysis.resume_health?.overall_score || 0}
                label="Document Grade"
                size="lg"
              />
              <div className="grid grid-cols-2 gap-2 w-full pt-3 border-t border-slate-100 text-[11px]">
                <div className="text-center p-2 rounded-xl bg-slate-50 border border-slate-100">
                  <span className="text-slate-500 block text-[10px]">Experience</span>
                  <span className="font-bold text-emerald-700">
                    {selectedAnalysis.resume_health?.section_scores?.experience ?? (selectedAnalysis.match?.experience_match || 0)}%
                  </span>
                </div>
                <div className="text-center p-2 rounded-xl bg-slate-50 border border-slate-100">
                  <span className="text-slate-500 block text-[10px]">Completeness</span>
                  <span className="font-bold text-emerald-700">
                    {selectedAnalysis.ats?.section_completeness || 0}%
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Skill Gap Analysis Matrix */}
          <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-3 border-b border-slate-100 gap-3">
              <div>
                <h3 className="font-bold text-slate-900 text-sm flex items-center gap-2">
                  <Layers className="w-4 h-4 text-indigo-600" />
                  Skill Gap & Evidence Matrix ({allSkills.length})
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Detailed comparison of requirements vs resume content with evidence quotes.
                </p>
              </div>

              {/* Filter Tabs */}
              <div className="flex flex-wrap gap-1 bg-slate-100 p-1 rounded-xl border border-slate-200">
                {(['all', 'strong', 'partial', 'missing', 'critical'] as const).map((filter) => (
                  <button
                    key={filter}
                    onClick={() => setSkillFilter(filter)}
                    className={`px-3 py-1 rounded-lg text-xs font-semibold capitalize transition-colors cursor-pointer ${
                      skillFilter === filter
                        ? 'bg-white text-indigo-700 shadow-xs font-bold'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    {filter}
                  </button>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
              {filteredSkills.map((gap, idx) => (
                <div
                  key={idx}
                  className="p-4 rounded-2xl bg-slate-50 border border-slate-200 space-y-2 text-xs"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900 text-sm">{gap.skill}</span>
                    <span
                      className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase ${
                        gap.status === 'strong'
                          ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                          : gap.status === 'partial'
                          ? 'bg-amber-50 text-amber-800 border border-amber-200'
                          : gap.status === 'critical'
                          ? 'bg-rose-50 text-rose-700 border border-rose-200'
                          : 'bg-slate-200 text-slate-700'
                      }`}
                    >
                      {gap.status}
                    </span>
                  </div>

                  {gap.reason && (
                    <p className="text-slate-600 text-[11px] leading-relaxed">
                      <strong>Reason:</strong> {gap.reason}
                    </p>
                  )}

                  {gap.recommendation && (
                    <p className="text-indigo-700 text-[11px] bg-indigo-50/70 p-2.5 rounded-xl border border-indigo-100">
                      💡 <strong>Recommendation:</strong> {gap.recommendation}
                    </p>
                  )}
                </div>
              ))}

              {filteredSkills.length === 0 && (
                <div className="col-span-2 py-8 text-center text-slate-400 text-xs">
                  No skills matching the "{skillFilter}" filter.
                </div>
              )}
            </div>
          </div>

          {/* ATS Insights & Recommendations */}
          {selectedAnalysis.ats && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Working Well */}
              <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-3">
                <h4 className="font-bold text-emerald-700 text-xs uppercase tracking-wider flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" /> ATS Strengths & Passed Checks
                </h4>
                <ul className="space-y-2 text-xs text-slate-600">
                  {selectedAnalysis.ats.working_well?.map((item, idx) => (
                    <li key={idx} className="flex items-start gap-2">
                      <span className="text-emerald-600 font-bold mt-0.5">&bull;</span>
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Recommendations */}
              <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-3">
                <h4 className="font-bold text-amber-800 text-xs uppercase tracking-wider flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 text-amber-600" /> Optimization Recommendations
                </h4>
                <ul className="space-y-2 text-xs text-slate-600">
                  {selectedAnalysis.ats.recommendations?.map((item, idx) => (
                    <li key={idx} className="flex items-start gap-2">
                      <span className="text-amber-600 font-bold mt-0.5">&bull;</span>
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="p-16 rounded-3xl bg-white border border-slate-200 text-center text-slate-400 space-y-3 shadow-xs">
          <BarChart3 className="w-10 h-10 text-indigo-400 mx-auto" />
          <h3 className="text-base font-bold text-slate-800">No Analysis Selected</h3>
          <p className="text-xs text-slate-500 max-w-sm mx-auto">
            Choose a resume and job above, then click "Run AI Match Analysis" to generate match & ATS scores.
          </p>
        </div>
      )}
    </div>
  );
};
