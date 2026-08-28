import React, { useEffect, useState } from 'react';
import {
  Sparkles,
  Play,
  CheckCircle2,
  AlertCircle,
  Clock,
  Send,
  BookOpen,
  RefreshCw,
  ChevronRight,
} from 'lucide-react';
import confetti from 'canvas-confetti';
import { useData } from '../context/DataContext';
import { api } from '../services/api/client';
import { ScoreGauge } from '../components/ScoreGauge';
import type { InterviewQuestion, InterviewResults } from '../types';
import { Button } from '../components/ui/button';
import { Textarea } from '../components/ui/textarea';
import { LoadingState } from '../components/common/LoadingState';

export const Interviews: React.FC = () => {
  const {
    resumes,
    selectedResume,
    jobs,
    selectedJob,
    fetchResumes,
    fetchJobs,
  } = useData();

  const [interviewList, setInterviewList] = useState<any[]>([]);

  // Setup state
  const [selectedResumeId, setSelectedResumeId] = useState<string>(() => {
    return selectedResume?.id || (resumes.length > 0 ? resumes[0].id : '');
  });
  const [selectedJobId, setSelectedJobId] = useState<string>(() => {
    return selectedJob?.id || (jobs.length > 0 ? jobs[0].id : '');
  });
  const [interviewType, setInterviewType] = useState<'technical' | 'behavioral' | 'mixed'>('mixed');
  const [totalQuestions, setTotalQuestions] = useState<number>(5);
  const [creating, setCreating] = useState(false);
  const [loading, setLoading] = useState(() => resumes.length === 0 && jobs.length === 0);

  // Active Session state
  const [activeInterviewId, setActiveInterviewId] = useState<string | null>(null);
  const [currentQuestion, setCurrentQuestion] = useState<InterviewQuestion | null>(null);
  const [candidateAnswer, setCandidateAnswer] = useState<string>('');
  const [submittingAnswer, setSubmittingAnswer] = useState(false);
  const [sessionTimer, setSessionTimer] = useState<number>(0);

  // Results state
  const [results, setResults] = useState<InterviewResults | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const promises: Promise<any>[] = [];
    if (resumes.length === 0) promises.push(fetchResumes());
    if (jobs.length === 0) promises.push(fetchJobs());
    promises.push(api.getInterviews().then((data) => setInterviewList(data)).catch(() => []));

    Promise.all(promises).finally(() => setLoading(false));
  }, [fetchResumes, fetchJobs, resumes.length, jobs.length]);

  useEffect(() => {
    if (!selectedResumeId && resumes.length > 0) {
      setSelectedResumeId(selectedResume?.id || resumes[0].id);
    }
  }, [resumes, selectedResume, selectedResumeId]);

  useEffect(() => {
    if (!selectedJobId && jobs.length > 0) {
      setSelectedJobId(selectedJob?.id || jobs[0].id);
    }
  }, [jobs, selectedJob, selectedJobId]);

  // Timer interval while interview is in progress
  useEffect(() => {
    let interval: any = null;
    if (activeInterviewId && !results) {
      interval = setInterval(() => {
        setSessionTimer((prev) => prev + 1);
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [activeInterviewId, results]);

  const handleStartInterview = async () => {
    setCreating(true);
    setError(null);
    setResults(null);
    setSessionTimer(0);

    try {
      const res = await api.createInterview({
        resume_id: selectedResumeId || undefined,
        job_id: selectedJobId || undefined,
        interview_type: interviewType,
        total_questions: totalQuestions,
      });

      setActiveInterviewId(res.interview_id);
      if (res.first_question) {
        setCurrentQuestion({
          question_id: res.first_question.question_id,
          question: res.first_question.question,
          question_number: 1,
          category: res.first_question.category,
          difficulty: res.first_question.difficulty,
        });
      }
    } catch (err: any) {
      setError(err.message || 'Failed to start interview session');
    } finally {
      setCreating(false);
    }
  };

  const handleSubmitAnswer = async () => {
    if (!activeInterviewId || !currentQuestion || !candidateAnswer.trim()) {
      setError('Please provide an answer before submitting.');
      return;
    }

    setSubmittingAnswer(true);
    setError(null);

    try {
      const response = await api.submitAnswer(
        activeInterviewId,
        currentQuestion.question_id,
        candidateAnswer
      );

      setCandidateAnswer('');

      if (response.status === 'completed') {
        const evalResults = await api.getInterviewResults(activeInterviewId);
        setResults(evalResults);
        setActiveInterviewId(null);
        setCurrentQuestion(null);

        confetti({
          particleCount: 100,
          spread: 80,
          origin: { y: 0.6 },
        });
      } else if (response.question_id && response.question) {
        setCurrentQuestion({
          question_id: response.question_id,
          question: response.question,
          question_number: response.question_number || (currentQuestion.question_number + 1),
          category: response.category,
          difficulty: response.difficulty,
        });
      }
    } catch (err: any) {
      setError(err.message || 'Failed to submit answer');
    } finally {
      setSubmittingAnswer(false);
    }
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const handleViewPastResults = async (interviewId: string) => {
    setError(null);
    try {
      const data = await api.getInterviewResults(interviewId);
      setResults(data);
      setActiveInterviewId(null);
      setCurrentQuestion(null);
    } catch (err: any) {
      setError(err.message || 'Failed to load past interview results');
    }
  };

  if (loading) {
    return <LoadingState message="Loading mock interview simulator..." />;
  }

  return (
    <div className="space-y-8 animate-fade-in select-none">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Adaptive AI Mock Interview</h1>
        <p className="text-xs md:text-sm text-slate-500 mt-1">
          Practice dynamic, role-specific questions. The backend adapts questions in real-time based on your responses.
        </p>
      </div>

      {error && (
        <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2.5">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* STATE 1: Interview Setup */}
      {!activeInterviewId && !results && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-white border border-slate-200 rounded-3xl p-8 shadow-xs space-y-6">
            <div className="flex items-center gap-3 pb-4 border-b border-slate-100">
              <div className="w-9 h-9 rounded-xl bg-pink-50 text-pink-600 flex items-center justify-center">
                <Sparkles className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900">Configure Mock Interview Session</h3>
                <p className="text-xs text-slate-500">Questions are generated dynamically by AI</p>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div className="space-y-1">
                <label className="block font-semibold uppercase tracking-wider text-slate-500">
                  Target Job Description
                </label>
                <select
                  value={selectedJobId}
                  onChange={(e) => setSelectedJobId(e.target.value)}
                  className="w-full p-2.5 rounded-xl bg-white border border-slate-300 text-slate-800 focus:outline-none focus:border-indigo-500 shadow-xs"
                >
                  <option value="">General Software Role</option>
                  {jobs.map((j) => (
                    <option key={j.id} value={j.id}>
                      {j.job_title} ({j.company || 'Company'})
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-1">
                <label className="block font-semibold uppercase tracking-wider text-slate-500">
                  Candidate Resume Profile
                </label>
                <select
                  value={selectedResumeId}
                  onChange={(e) => setSelectedResumeId(e.target.value)}
                  className="w-full p-2.5 rounded-xl bg-white border border-slate-300 text-slate-800 focus:outline-none focus:border-indigo-500 shadow-xs"
                >
                  <option value="">No Resume Profile (General)</option>
                  {resumes.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.original_filename}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-1">
                <label className="block font-semibold uppercase tracking-wider text-slate-500">
                  Interview Category
                </label>
                <select
                  value={interviewType}
                  onChange={(e) => setInterviewType(e.target.value as any)}
                  className="w-full p-2.5 rounded-xl bg-white border border-slate-300 text-slate-800 focus:outline-none focus:border-indigo-500 shadow-xs"
                >
                  <option value="mixed">Mixed (Technical + Behavioral)</option>
                  <option value="technical">Technical & System Design</option>
                  <option value="behavioral">Behavioral & Leadership</option>
                </select>
              </div>

              <div className="space-y-1">
                <label className="block font-semibold uppercase tracking-wider text-slate-500">
                  Number of Questions: {totalQuestions}
                </label>
                <input
                  type="range"
                  min={3}
                  max={10}
                  step={1}
                  value={totalQuestions}
                  onChange={(e) => setTotalQuestions(Number(e.target.value))}
                  className="w-full mt-2 accent-indigo-600"
                />
              </div>
            </div>

            <div className="pt-4 border-t border-slate-100 flex justify-end">
              <Button
                onClick={handleStartInterview}
                disabled={creating}
                className="gap-2 px-6"
              >
                {creating ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin" />
                    <span>Generating Interview Room...</span>
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4 fill-current" />
                    <span>Begin Mock Interview</span>
                  </>
                )}
              </Button>
            </div>
          </div>

          {/* Past Sessions List */}
          <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-4">
            <h3 className="font-bold text-slate-900 text-sm flex items-center gap-2">
              <Clock className="w-4 h-4 text-purple-600" />
              Past Completed Sessions ({interviewList.length})
            </h3>

            <div className="space-y-2 max-h-80 overflow-y-auto">
              {interviewList.map((item) => (
                <div
                  key={item.id}
                  onClick={() => handleViewPastResults(item.id)}
                  className="p-3 rounded-2xl bg-slate-50 border border-slate-200 hover:border-purple-300 transition-all cursor-pointer flex items-center justify-between text-xs"
                >
                  <div>
                    <h5 className="font-semibold text-slate-800 capitalize">{item.interview_type} Session</h5>
                    <p className="text-[11px] text-slate-500">
                      Score: <span className="font-bold text-emerald-700">{item.overall_score ? `${item.overall_score}%` : 'In Progress'}</span>
                    </p>
                  </div>
                  <ChevronRight className="w-4 h-4 text-slate-400" />
                </div>
              ))}

              {interviewList.length === 0 && (
                <p className="text-slate-400 text-xs text-center py-6">No past sessions yet.</p>
              )}
            </div>
          </div>
        </div>
      )}

      {/* STATE 2: Live Interview Room */}
      {activeInterviewId && currentQuestion && (
        <div className="max-w-3xl mx-auto space-y-6">
          {/* Status Bar */}
          <div className="flex items-center justify-between p-4 rounded-2xl bg-white border border-slate-200 text-xs shadow-xs">
            <div className="flex items-center gap-2 font-semibold text-slate-800">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
              Live Interview Session
            </div>
            <div className="flex items-center gap-4">
              <span className="text-slate-500">
                Question <strong className="text-slate-900">{currentQuestion.question_number}</strong> of{' '}
                <strong className="text-slate-900">{totalQuestions}</strong>
              </span>
              <span className="px-2.5 py-1 rounded-lg bg-slate-100 text-indigo-700 font-mono font-bold">
                {formatTime(sessionTimer)}
              </span>
            </div>
          </div>

          {/* Question Card */}
          <div className="p-8 rounded-3xl bg-white border border-slate-200 shadow-xs space-y-4">
            <div className="flex items-center justify-between">
              <span className="px-3 py-0.5 rounded-full text-[10px] font-bold uppercase bg-pink-50 text-pink-700 border border-pink-200">
                Category: {currentQuestion.category || 'General'}
              </span>
              {currentQuestion.difficulty && (
                <span className="text-[10px] font-semibold text-slate-500 uppercase">
                  Difficulty: {currentQuestion.difficulty}
                </span>
              )}
            </div>

            <h3 className="text-lg font-bold text-slate-900 leading-relaxed">
              {currentQuestion.question}
            </h3>
          </div>

          {/* Candidate Answer Box */}
          <div className="space-y-3">
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Your Answer
            </label>
            <Textarea
              rows={6}
              value={candidateAnswer}
              onChange={(e) => setCandidateAnswer(e.target.value)}
              placeholder="Type your response clearly with technical context and evidence from your experience..."
            />

            <div className="flex items-center justify-between text-xs text-slate-500 pt-1">
              <span>Word count: {candidateAnswer.trim() ? candidateAnswer.trim().split(/\s+/).length : 0} words</span>
              <Button
                onClick={handleSubmitAnswer}
                disabled={submittingAnswer || !candidateAnswer.trim()}
                className="gap-2"
              >
                {submittingAnswer ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin" />
                    <span>Evaluating Response...</span>
                  </>
                ) : (
                  <>
                    <span>Submit & Next Question</span>
                    <Send className="w-3.5 h-3.5" />
                  </>
                )}
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* STATE 3: Post-Interview Evaluation Report */}
      {results && (
        <div className="space-y-8 animate-fade-in">
          <div className="flex items-center justify-between pb-4 border-b border-slate-100">
            <div>
              <span className="text-[10px] uppercase font-bold text-emerald-700 px-2.5 py-0.5 rounded-full bg-emerald-50 border border-emerald-200">
                Evaluation Report
              </span>
              <h2 className="text-xl font-bold text-slate-900 mt-2">Mock Interview Performance Results</h2>
            </div>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => {
                setResults(null);
                setActiveInterviewId(null);
              }}
            >
              Start Another Session
            </Button>
          </div>

          {/* Scores Overview Grid */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div className="bg-white border border-slate-200 rounded-3xl p-6 flex flex-col items-center justify-center shadow-xs">
              <ScoreGauge
                score={results.overall_score || 0}
                label="Interview Grade"
                size="lg"
              />
            </div>

            <div className="md:col-span-3 grid grid-cols-2 sm:grid-cols-3 gap-4">
              <div className="p-4 rounded-2xl bg-white border border-slate-200 flex flex-col justify-between shadow-xs">
                <span className="text-[11px] text-slate-500 font-medium">Technical Depth</span>
                <div className="text-2xl font-extrabold text-indigo-700">{results.technical_score || 0}%</div>
              </div>
              <div className="p-4 rounded-2xl bg-white border border-slate-200 flex flex-col justify-between shadow-xs">
                <span className="text-[11px] text-slate-500 font-medium">Problem Solving</span>
                <div className="text-2xl font-extrabold text-purple-700">{results.problem_solving_score || 0}%</div>
              </div>
              <div className="p-4 rounded-2xl bg-white border border-slate-200 flex flex-col justify-between shadow-xs">
                <span className="text-[11px] text-slate-500 font-medium">Communication</span>
                <div className="text-2xl font-extrabold text-emerald-700">{results.communication_score || 0}%</div>
              </div>
              <div className="p-4 rounded-2xl bg-white border border-slate-200 flex flex-col justify-between shadow-xs">
                <span className="text-[11px] text-slate-500 font-medium">Completeness</span>
                <div className="text-2xl font-extrabold text-blue-700">{results.completeness_score || 0}%</div>
              </div>
              <div className="p-4 rounded-2xl bg-white border border-slate-200 flex flex-col justify-between shadow-xs">
                <span className="text-[11px] text-slate-500 font-medium">JD Relevance</span>
                <div className="text-2xl font-extrabold text-pink-700">{results.jd_relevance_score || 0}%</div>
              </div>
            </div>
          </div>

          {/* Strengths & Weaknesses */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-white border border-slate-200 rounded-3xl p-6 space-y-3 shadow-xs">
              <h4 className="font-bold text-emerald-700 text-xs uppercase tracking-wider flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-600" /> Demonstrated Strengths
              </h4>
              <ul className="space-y-2 text-xs text-slate-600">
                {results.strengths?.map((s, idx) => (
                  <li key={idx} className="flex items-start gap-2">
                    <span className="text-emerald-600 font-bold">&bull;</span>
                    <span>{s}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="bg-white border border-slate-200 rounded-3xl p-6 space-y-3 shadow-xs">
              <h4 className="font-bold text-amber-800 text-xs uppercase tracking-wider flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-amber-600" /> Areas for Improvement
              </h4>
              <ul className="space-y-2 text-xs text-slate-600">
                {results.weaknesses?.map((w, idx) => (
                  <li key={idx} className="flex items-start gap-2">
                    <span className="text-amber-600 font-bold">&bull;</span>
                    <span>{w}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* Question Breakdown List */}
          <div className="bg-white border border-slate-200 rounded-3xl p-6 space-y-4 shadow-xs">
            <h3 className="font-bold text-slate-900 text-sm flex items-center gap-2 pb-3 border-b border-slate-100">
              <BookOpen className="w-4 h-4 text-indigo-600" /> Question-by-Question Evaluation
            </h3>

            <div className="space-y-4">
              {results.question_evaluations?.map((q, idx) => (
                <div
                  key={idx}
                  className="p-4 rounded-2xl bg-slate-50 border border-slate-200 space-y-2 text-xs"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900 text-xs">
                      Q{idx + 1}: {q.question}
                    </span>
                    {q.score && (
                      <span className="font-bold text-emerald-700 px-2 py-0.5 rounded-md bg-emerald-50 border border-emerald-200">
                        Score: {q.score}%
                      </span>
                    )}
                  </div>

                  <div className="p-2.5 rounded-xl bg-white border border-slate-200 text-slate-600 text-[11px] italic">
                    "{q.candidate_answer || 'No answer provided'}"
                  </div>

                  {q.strength && (
                    <p className="text-emerald-700 text-[11px]">
                      <strong>Strength:</strong> {q.strength}
                    </p>
                  )}
                  {q.recommendation && (
                    <p className="text-indigo-700 text-[11px]">
                      💡 <strong>Tip:</strong> {q.recommendation}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
