import React, { useEffect, useState } from 'react';
import {
  Sparkles,
  AlertCircle,
  ShieldCheck,
  Zap,
  RefreshCw,
  CheckSquare,
  Square,
  ListTodo,
} from 'lucide-react';
import { useData } from '../context/DataContext';
import { api } from '../services/api/client';
import type { FeedbackResponse } from '../types';
import { Button } from '../components/ui/button';
import { Textarea } from '../components/ui/textarea';
import { LoadingState } from '../components/common/LoadingState';

export const Feedback: React.FC = () => {
  const {
    applications,
    analyses,
    fetchApplications,
    fetchAnalyses,
  } = useData();

  const [feedback, setFeedback] = useState<FeedbackResponse | null>(null);

  // Form states
  const [selectedAppId, setSelectedAppId] = useState<string>(() => {
    const rejected = applications.find((a) => a.status === 'Rejected') || applications[0];
    return rejected ? rejected.id : '';
  });
  const [selectedAnalysisId, setSelectedAnalysisId] = useState<string>(() => {
    return analyses.length > 0 ? analyses[0].id : '';
  });
  const [confirmedText, setConfirmedText] = useState<string>('');
  const [loading, setLoading] = useState(() => applications.length === 0 && analyses.length === 0);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Local state for checked roadmap items
  const [completedRoadmap, setCompletedRoadmap] = useState<Record<number, boolean>>({});

  useEffect(() => {
    const promises: Promise<any>[] = [];
    if (applications.length === 0) promises.push(fetchApplications());
    if (analyses.length === 0) promises.push(fetchAnalyses());

    if (promises.length > 0) {
      Promise.all(promises).finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, [fetchApplications, fetchAnalyses, applications.length, analyses.length]);

  useEffect(() => {
    if (!selectedAppId && applications.length > 0) {
      const rejected = applications.find((a) => a.status === 'Rejected') || applications[0];
      if (rejected) setSelectedAppId(rejected.id);
    }
  }, [applications, selectedAppId]);

  useEffect(() => {
    if (!selectedAnalysisId && analyses.length > 0) {
      setSelectedAnalysisId(analyses[0].id);
    }
  }, [analyses, selectedAnalysisId]);

  const handleGenerateFeedback = async () => {
    setGenerating(true);
    setError(null);
    try {
      const data = await api.createFeedback({
        application_id: selectedAppId || undefined,
        analysis_id: selectedAnalysisId || undefined,
        confirmed_feedback_text: confirmedText || undefined,
      });
      setFeedback(data);
      setCompletedRoadmap({});
    } catch (err: any) {
      setError(err.message || 'Failed to generate rejection intelligence');
    } finally {
      setGenerating(false);
    }
  };

  const toggleRoadmapItem = (index: number) => {
    setCompletedRoadmap((prev) => ({
      ...prev,
      [index]: !prev[index],
    }));
  };

  if (loading) {
    return <LoadingState message="Loading rejection intelligence engine..." />;
  }

  return (
    <div className="space-y-8 animate-fade-in select-none">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          Rejection Intelligence & Roadmap
        </h1>
        <p className="text-xs md:text-sm text-slate-500 mt-1">
          Turn application rejections into actionable growth. Clear separation between confirmed employer notes and AI inferences.
        </p>
      </div>

      {error && (
        <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2.5">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Generator Configuration Card */}
      <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-xs space-y-4">
        <div className="flex items-center gap-2 pb-3 border-b border-slate-100">
          <Sparkles className="w-4 h-4 text-purple-600" />
          <h3 className="font-bold text-slate-900 text-sm">Generate Rejection Intelligence</h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          <div className="space-y-1">
            <label className="block text-slate-700 font-semibold">
              Select Tracked Application (e.g. Rejected)
            </label>
            <select
              value={selectedAppId}
              onChange={(e) => setSelectedAppId(e.target.value)}
              className="w-full p-2.5 rounded-xl bg-white border border-slate-300 text-slate-800 focus:outline-none focus:border-indigo-500 shadow-xs"
            >
              <option value="">(None / General Role)</option>
              {applications.map((app) => (
                <option key={app.id} value={app.id}>
                  {app.job_title} @ {app.company_name || 'Company'} [{app.status}]
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-1">
            <label className="block text-slate-700 font-semibold">
              Select Link Match Analysis (Optional)
            </label>
            <select
              value={selectedAnalysisId}
              onChange={(e) => setSelectedAnalysisId(e.target.value)}
              className="w-full p-2.5 rounded-xl bg-white border border-slate-300 text-slate-800 focus:outline-none focus:border-indigo-500 shadow-xs"
            >
              <option value="">(None / Latest Available)</option>
              {analyses.map((a) => (
                <option key={a.id} value={a.id}>
                  Analysis #{a.id.slice(0, 8)} (Match: {a.match?.overall_score || 0}%)
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="space-y-1 text-xs">
          <label className="block text-slate-700 font-semibold">
            Confirmed Employer Feedback (Optional text sent by recruiter/interviewer)
          </label>
          <Textarea
            rows={3}
            value={confirmedText}
            onChange={(e) => setConfirmedText(e.target.value)}
            placeholder="e.g. 'We decided to proceed with a candidate with more senior Kubernetes experience...'"
          />
        </div>

        <div className="flex justify-end pt-2">
          <Button
            onClick={handleGenerateFeedback}
            disabled={generating}
            className="gap-2"
          >
            {generating ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Generating Intelligence & Roadmap...</span>
              </>
            ) : (
              <>
                <Zap className="w-4 h-4" />
                <span>Generate Intelligence & Roadmap</span>
              </>
            )}
          </Button>
        </div>
      </div>

      {/* Intelligence Results Display */}
      {feedback && (
        <div className="space-y-6 animate-fade-in">
          {/* Confirmed vs Inferred Columns */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Confirmed Employer Feedback */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <h4 className="font-bold text-slate-900 text-xs uppercase tracking-wider flex items-center gap-2">
                  <ShieldCheck className="w-4 h-4 text-blue-600" /> Confirmed Employer Feedback
                </h4>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-blue-50 text-blue-700 border border-blue-200">
                  Confirmed Source
                </span>
              </div>

              {feedback.confirmed_feedback ? (
                <div className="p-4 rounded-2xl bg-blue-50/50 border border-blue-200 text-xs text-blue-900 leading-relaxed italic">
                  "{feedback.confirmed_feedback}"
                </div>
              ) : (
                <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-xs text-slate-600 leading-relaxed space-y-1">
                  <p className="font-semibold text-slate-800">No specific employer feedback was provided.</p>
                  <p className="text-[11px] text-slate-500">
                    Potential rejection factors below are AI-inferred from the candidate's resume and the job requirements. They are not confirmed reasons from the employer.
                  </p>
                </div>
              )}
            </div>

            {/* AI Inferred Reasons */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <h4 className="font-bold text-slate-900 text-xs uppercase tracking-wider flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-purple-600" /> AI Inferred Reasons
                </h4>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-purple-50 text-purple-700 border border-purple-200">
                  AI Model Inference
                </span>
              </div>

              <ul className="space-y-2.5 text-xs text-slate-700">
                {feedback.ai_inferred_reasons?.map((reason, idx) => (
                  <li
                    key={idx}
                    className="p-3 rounded-xl bg-slate-50 border border-slate-200 flex items-start gap-2.5"
                  >
                    <span className="text-purple-600 font-bold">&bull;</span>
                    <span>{reason}</span>
                  </li>
                ))}
              </ul>

              <div className="text-[10px] text-slate-400 pt-2 border-t border-slate-100 italic">
                AI inferences are deduced from resume analysis vs target requirements. They are not confirmed employer facts.
              </div>
            </div>
          </div>

          {/* Actionable Improvement Roadmap */}
          {feedback.roadmap && feedback.roadmap.length > 0 && (
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-5">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <ListTodo className="w-4 h-4 text-emerald-600" />
                  <h3 className="font-bold text-slate-900 text-sm">
                    Prioritized Improvement Roadmap ({feedback.roadmap.length} Action Items)
                  </h3>
                </div>
                <span className="text-xs text-emerald-700 font-semibold">
                  {Object.values(completedRoadmap).filter(Boolean).length} / {feedback.roadmap.length} Completed
                </span>
              </div>

              <div className="space-y-3">
                {feedback.roadmap.map((item, idx) => {
                  const isDone = completedRoadmap[idx] || false;
                  return (
                    <div
                      key={idx}
                      onClick={() => toggleRoadmapItem(idx)}
                      className={`p-4 rounded-2xl border transition-all cursor-pointer shadow-xs ${
                        isDone
                          ? 'bg-slate-50 border-slate-200 opacity-60'
                          : 'bg-white border-slate-200 hover:border-slate-300'
                      }`}
                    >
                      <div className="flex items-start gap-3.5">
                        <button className="mt-0.5 text-slate-400 hover:text-emerald-600 cursor-pointer">
                          {isDone ? (
                            <CheckSquare className="w-5 h-5 text-emerald-600" />
                          ) : (
                            <Square className="w-5 h-5 text-slate-400" />
                          )}
                        </button>

                        <div className="flex-1 space-y-1 text-xs">
                          <div className="flex items-center justify-between gap-2">
                            <h5 className={`font-bold text-sm ${isDone ? 'line-through text-slate-400' : 'text-slate-900'}`}>
                              {item.title}
                            </h5>
                            <span
                              className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase ${
                                item.priority === 'high'
                                  ? 'bg-rose-50 text-rose-700 border border-rose-200'
                                  : item.priority === 'medium'
                                  ? 'bg-amber-50 text-amber-800 border border-amber-200'
                                  : 'bg-slate-100 text-slate-700 border border-slate-200'
                              }`}
                            >
                              {item.priority} Priority
                            </span>
                          </div>

                          <p className="text-slate-600 leading-relaxed">{item.description}</p>

                          {item.recommended_action && (
                            <p className="text-emerald-700 text-[11px] pt-1 font-medium">
                              <strong>Next Action:</strong> {item.recommended_action}
                            </p>
                          )}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
