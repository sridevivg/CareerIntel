import React, { useEffect, useState, useRef } from 'react';
import {
  Upload,
  FileText,
  Trash2,
  CheckCircle2,
  Sparkles,
  AlertCircle,
  Eye,
  Check,
  X,
  Edit2,
  Star,
  RefreshCw,
  Layers,
  Award,
  BookOpen,
  Download,
} from 'lucide-react';
import { useData } from '../context/DataContext';
import { api } from '../services/api/client';
import type { ResumeImprovement } from '../types';
import { Button } from '../components/ui/button';
import { LoadingState } from '../components/common/LoadingState';

export const Resumes: React.FC = () => {
  const {
    resumes,
    selectedResume,
    setSelectedResume,
    addResume,
    updateResume,
    removeResume,
    fetchResumes,
  } = useData();
  const [improvements, setImprovements] = useState<ResumeImprovement[]>([]);
  const [uploading, setUploading] = useState(false);
  const [generatingImprovements, setGeneratingImprovements] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [loading, setLoading] = useState(() => resumes.length === 0);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editText, setEditText] = useState<string>('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDownloadUpdated = async () => {
    if (!selectedResume) return;
    setDownloading(true);
    setError(null);
    try {
      const blob = await api.downloadUpdatedResume(selectedResume.id);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `Updated_${selectedResume.original_filename}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      setSuccess('Updated resume downloaded successfully!');
    } catch (err: any) {
      setError(err.message || 'Failed to download updated resume');
    } finally {
      setDownloading(false);
    }
  };

  const handleDownloadOriginal = async (resumeId?: string, filename?: string) => {
    const targetId = resumeId || selectedResume?.id;
    const targetName = filename || selectedResume?.original_filename || 'resume.pdf';
    if (!targetId) return;
    setDownloading(true);
    setError(null);
    try {
      const blob = await api.downloadOriginalResume(targetId);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = targetName.startsWith('Original_') ? targetName : `Original_${targetName}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      setSuccess('Original resume downloaded successfully!');
    } catch (err: any) {
      setError(err.message || 'Failed to download original resume');
    } finally {
      setDownloading(false);
    }
  };

  useEffect(() => {
    if (resumes.length === 0) {
      fetchResumes().finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, [fetchResumes, resumes.length]);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (uploading) return;
    const file = e.target.files?.[0];
    if (!file) return;

    if (file.size > 10 * 1024 * 1024) {
      setError('File exceeds maximum size of 10MB');
      return;
    }

    const ext = file.name.split('.').pop()?.toLowerCase();
    if (ext !== 'pdf' && ext !== 'docx') {
      setError('Only PDF (.pdf) and DOCX (.docx) files are supported');
      return;
    }

    const tStart = performance.now();
    console.log('[ResumeUpload] upload_start at', tStart.toFixed(2));
    setUploading(true);
    setError(null);
    setSuccess(null);

    try {
      const tReq = performance.now();
      console.log('[ResumeUpload] request_sent at', tReq.toFixed(2));
      const newResume = await api.uploadResume(file);
      const tRes = performance.now();
      console.log(`[ResumeUpload] response_received in ${(tRes - tReq).toFixed(1)}ms`);

      // Update state directly through DataContext without redundant network round-trips
      addResume(newResume);
      setImprovements([]);
      setSuccess(`Resume "${newResume.original_filename}" uploaded and parsed successfully!`);

      const tEnd = performance.now();
      console.log(`[ResumeUpload] state_updated in ${(tEnd - tRes).toFixed(1)}ms | total_frontend_time=${(tEnd - tStart).toFixed(1)}ms`);
    } catch (err: any) {
      setError(err.message || 'Upload failed');
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleSetDefault = async (resumeId: string) => {
    try {
      const updated = await api.setDefaultResume(resumeId);
      updateResume(updated);
      setSuccess('Primary default resume updated');
    } catch (err: any) {
      setError(err.message || 'Failed to set default resume');
    }
  };

  const handleDelete = async (resumeId: string) => {
    if (!window.confirm('Are you sure you want to delete this resume?')) return;
    try {
      await api.deleteResume(resumeId);
      removeResume(resumeId);
      setSuccess('Resume deleted successfully');
    } catch (err: any) {
      setError(err.message || 'Failed to delete resume');
    }
  };

  const handleGenerateImprovements = async () => {
    if (!selectedResume) return;
    setGeneratingImprovements(true);
    setError(null);
    try {
      const results = await api.generateImprovements(selectedResume.id);
      setImprovements(results);
      setSuccess(`Generated ${results.length} evidence-based improvement suggestions!`);
    } catch (err: any) {
      setError(err.message || 'Failed to generate improvements');
    } finally {
      setGeneratingImprovements(false);
    }
  };

  const handleImprovementStatus = async (
    improvementId: string,
    status: 'accepted' | 'rejected' | 'edited',
    customText?: string
  ) => {
    if (!selectedResume) return;
    try {
      const updated = await api.updateImprovement(
        selectedResume.id,
        improvementId,
        status,
        customText
      );
      setImprovements((prev) =>
        prev.map((i) => (i.id === improvementId ? updated : i))
      );
      setEditingId(null);
    } catch (err: any) {
      setError(err.message || 'Failed to update improvement status');
    }
  };

  if (loading) {
    return <LoadingState message="Loading your resume documents..." />;
  }

  return (
    <div className="space-y-8 animate-fade-in select-none">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Resume Management</h1>
          <p className="text-xs md:text-sm text-slate-500 mt-1">
            Upload PDF/DOCX resumes, inspect structured sections, and optimize with grounded suggestions.
          </p>
        </div>

        {/* Upload Button */}
        <div>
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileUpload}
            accept=".pdf,.docx"
            className="hidden"
          />
          <Button
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="gap-2"
          >
            {uploading ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Parsing Resume...</span>
              </>
            ) : (
              <>
                <Upload className="w-4 h-4" />
                <span>Upload Resume (PDF / DOCX)</span>
              </>
            )}
          </Button>
        </div>
      </div>

      {/* Notifications */}
      {error && (
        <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2.5">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}
      {success && (
        <div className="p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs flex items-center gap-2.5">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>{success}</span>
        </div>
      )}

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Resumes List */}
        <div className="lg:col-span-1 space-y-4">
          <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider flex items-center gap-2">
            <FileText className="w-4 h-4 text-indigo-600" />
            Uploaded Resumes ({resumes.length})
          </h3>

          <div className="space-y-3">
            {resumes.map((resume) => {
              const isSelected = selectedResume?.id === resume.id;
              return (
                <div
                  key={resume.id}
                  onClick={() => setSelectedResume(resume)}
                  className={`p-4 rounded-2xl border transition-all cursor-pointer shadow-xs ${
                    isSelected
                      ? 'bg-indigo-50/50 border-indigo-500 shadow-xs'
                      : 'bg-white border-slate-200 hover:border-slate-300'
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-center gap-3 min-w-0">
                      <div className="w-9 h-9 rounded-xl bg-indigo-50 text-indigo-700 flex items-center justify-center shrink-0">
                        <FileText className="w-4 h-4" />
                      </div>
                      <div className="min-w-0">
                        <h4 className="text-xs font-semibold text-slate-800 truncate">
                          {resume.original_filename}
                        </h4>
                        <p className="text-[11px] text-slate-500 mt-0.5">
                          {(resume.file_size_bytes / 1024).toFixed(1)} KB &bull;{' '}
                          <span className="uppercase text-[10px] text-indigo-700 font-semibold">{resume.file_type}</span>
                        </p>
                      </div>
                    </div>

                    <div className="flex items-center gap-1 shrink-0">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDownloadOriginal(resume.id, resume.original_filename);
                        }}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-indigo-600 hover:bg-indigo-50 transition-colors cursor-pointer"
                        title="Download Original Resume"
                      >
                        <Download className="w-3.5 h-3.5" />
                      </button>

                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleSetDefault(resume.id);
                        }}
                        className={`p-1.5 rounded-lg text-xs transition-colors cursor-pointer ${
                          resume.is_default
                            ? 'text-amber-500 bg-amber-50'
                            : 'text-slate-400 hover:text-amber-500 hover:bg-slate-100'
                        }`}
                        title={resume.is_default ? 'Default Resume' : 'Make Default'}
                      >
                        <Star className="w-3.5 h-3.5 fill-current" />
                      </button>

                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDelete(resume.id);
                        }}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition-colors cursor-pointer"
                        title="Delete Resume"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>

                  {resume.is_default && (
                    <div className="mt-2 inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-indigo-50 text-indigo-700 border border-indigo-200">
                      Primary Default
                    </div>
                  )}
                </div>
              );
            })}

            {resumes.length === 0 && (
              <div className="p-8 rounded-2xl bg-white border border-slate-200 border-dashed text-center">
                <FileText className="w-8 h-8 text-slate-400 mx-auto mb-2" />
                <p className="text-xs text-slate-500">No resumes uploaded yet.</p>
                <button
                  onClick={() => fileInputRef.current?.click()}
                  className="mt-2 text-xs text-indigo-600 font-semibold underline cursor-pointer"
                >
                  Upload your first PDF or DOCX
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Parsed Structure & AI Improvement */}
        <div className="lg:col-span-2 space-y-6">
          {selectedResume ? (
            <>
              {/* Parsed Resume Viewer */}
              <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-6">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-100 gap-4">
                  <div>
                    <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
                      <Eye className="w-4 h-4 text-indigo-600" />
                      {selectedResume.original_filename}
                    </h2>
                    <p className="text-xs text-slate-500 mt-0.5">
                      Structured parsing &bull; Status:{' '}
                      <span className="text-emerald-700 font-bold uppercase text-[10px]">
                        {selectedResume.parse_status}
                      </span>
                    </p>
                  </div>

                  <Button
                    size="sm"
                    onClick={handleGenerateImprovements}
                    disabled={generatingImprovements}
                    className="gap-1.5"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>{generatingImprovements ? 'Improving...' : 'AI Improve'}</span>
                  </Button>
                </div>

                {/* Structured Sections */}
                {selectedResume.parsed_data ? (
                  <div className="space-y-5 text-xs">
                    {/* Contact & Summary */}
                    {selectedResume.parsed_data.summary && (
                      <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200">
                        <h4 className="font-bold text-slate-700 uppercase tracking-wider text-[10px] mb-1.5">
                          Professional Summary
                        </h4>
                        <p className="text-slate-600 leading-relaxed">
                          {selectedResume.parsed_data.summary}
                        </p>
                      </div>
                    )}

                    {/* Skills Badge Matrix */}
                    {selectedResume.parsed_data.skills && (
                      <div>
                        <h4 className="font-bold text-slate-700 uppercase tracking-wider text-[10px] mb-2 flex items-center gap-1.5">
                          <Layers className="w-3.5 h-3.5 text-indigo-600" />
                          Identified Skills ({selectedResume.parsed_data.skills.length})
                        </h4>
                        <div className="flex flex-wrap gap-1.5">
                          {selectedResume.parsed_data.skills.map((skill, idx) => (
                            <span
                              key={idx}
                              className="px-2.5 py-1 rounded-xl text-xs bg-indigo-50 text-indigo-700 border border-indigo-200 font-medium"
                            >
                              {skill}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Work Experience */}
                    {selectedResume.parsed_data.experience && selectedResume.parsed_data.experience.length > 0 && (
                      <div className="space-y-3">
                        <h4 className="font-bold text-slate-700 uppercase tracking-wider text-[10px] flex items-center gap-1.5">
                          <Award className="w-3.5 h-3.5 text-purple-600" />
                          Work Experience
                        </h4>
                        {selectedResume.parsed_data.experience.map((exp, idx) => (
                          <div
                            key={idx}
                            className="p-4 rounded-2xl bg-slate-50 border border-slate-200 space-y-2"
                          >
                            <div className="flex items-center justify-between">
                              <h5 className="font-bold text-slate-900 text-xs">{exp.title}</h5>
                              <span className="text-[11px] text-slate-500">{exp.duration}</span>
                            </div>
                            <p className="text-indigo-700 text-xs font-semibold">{exp.company}</p>
                            {exp.responsibilities && (
                              <ul className="list-disc list-inside space-y-1 text-slate-600 text-[11px]">
                                {exp.responsibilities.map((resp, rIdx) => (
                                  <li key={rIdx} className="leading-relaxed">
                                    {resp}
                                  </li>
                                ))}
                              </ul>
                            )}
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Education */}
                    {selectedResume.parsed_data.education && selectedResume.parsed_data.education.length > 0 && (
                      <div className="space-y-2">
                        <h4 className="font-bold text-slate-700 uppercase tracking-wider text-[10px] flex items-center gap-1.5">
                          <BookOpen className="w-3.5 h-3.5 text-emerald-600" />
                          Education
                        </h4>
                        {selectedResume.parsed_data.education.map((edu, idx) => (
                          <div
                            key={idx}
                            className="p-3 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-between"
                          >
                            <div>
                              <div className="font-semibold text-slate-900">{edu.degree}</div>
                              <div className="text-slate-500 text-[11px]">{edu.institution}</div>
                            </div>
                            {edu.year && <span className="text-slate-500 text-[11px]">{edu.year}</span>}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="text-center py-12 text-slate-400">
                    <RefreshCw className="w-6 h-6 animate-spin mx-auto mb-2 text-indigo-600" />
                    <p className="text-xs">Parsing resume structure...</p>
                  </div>
                )}
              </div>

              {/* AI Improvement Suggestions Drawer */}
              {improvements.length > 0 && (
                <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-4">
                  <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                    <div className="flex items-center gap-2">
                      <Sparkles className="w-4 h-4 text-indigo-600" />
                      <h3 className="font-bold text-slate-900 text-sm">
                        AI Evidence-Grounded Improvements ({improvements.length})
                      </h3>
                    </div>
                    <div className="flex items-center gap-2">
                      {improvements.some((i) => i.status === 'accepted' || i.status === 'edited') && (
                        <button
                          onClick={handleDownloadUpdated}
                          disabled={downloading}
                          className="px-3 py-1 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold flex items-center gap-1.5 shadow-xs cursor-pointer transition-colors"
                          title="Download updated resume with accepted improvements"
                        >
                          <Download className="w-3.5 h-3.5" />
                          <span>Download Updated Resume</span>
                        </button>
                      )}
                      <span className="text-[10px] text-emerald-700 font-semibold px-2.5 py-0.5 rounded-full bg-emerald-50 border border-emerald-200">
                        Grounded in Resume Facts
                      </span>
                    </div>
                  </div>

                  <div className="space-y-4">
                    {improvements.map((item) => (
                      <div
                        key={item.id}
                        className={`p-4 rounded-2xl border transition-all ${
                          item.status === 'accepted'
                            ? 'bg-emerald-50/40 border-emerald-300'
                            : item.status === 'rejected'
                            ? 'bg-slate-50 border-slate-200 opacity-60'
                            : 'bg-white border-slate-200 shadow-xs'
                        }`}
                      >
                        <div className="flex items-center justify-between mb-2">
                          <span className="text-[10px] uppercase font-bold text-indigo-700 px-2 py-0.5 rounded-md bg-indigo-50">
                            Section: {item.section} &bull; {item.improvement_type || 'Enhancement'}
                          </span>
                          <span
                            className={`text-[10px] font-bold uppercase px-2.5 py-0.5 rounded-full ${
                              item.status === 'accepted'
                                ? 'text-emerald-700 bg-emerald-50 border border-emerald-200'
                                : item.status === 'rejected'
                                ? 'text-rose-700 bg-rose-50 border border-rose-200'
                                : item.status === 'edited'
                                ? 'text-purple-700 bg-purple-50 border border-purple-200'
                                : 'text-amber-800 bg-amber-50 border border-amber-200'
                            }`}
                          >
                            {item.status}
                          </span>
                        </div>

                        {item.original_text && (
                          <div className="mb-2 text-xs">
                            <span className="text-slate-400 text-[10px] uppercase font-bold block mb-0.5">
                              Original Bullet:
                            </span>
                            <p className="text-slate-500 line-through bg-slate-50 p-2.5 rounded-xl border border-slate-100">
                              {item.original_text}
                            </p>
                          </div>
                        )}

                        <div className="mb-2 text-xs">
                          <span className="text-emerald-700 text-[10px] uppercase font-bold block mb-0.5">
                            AI Suggested Enhancement:
                          </span>
                          {editingId === item.id ? (
                            <textarea
                              value={editText}
                              onChange={(e) => setEditText(e.target.value)}
                              className="w-full p-2.5 rounded-xl bg-white border border-indigo-500 text-slate-800 text-xs focus:outline-none"
                              rows={3}
                            />
                          ) : (
                            <p className="text-slate-900 font-medium bg-emerald-50/50 border border-emerald-200 p-2.5 rounded-xl">
                              {item.edited_text || item.suggested_text}
                            </p>
                          )}
                        </div>

                        {item.reason && (
                          <p className="text-[11px] text-slate-500 italic mb-3">
                            💡 {item.reason}
                          </p>
                        )}

                        {/* Action Buttons: Accept / Edit / Reject */}
                        <div className="flex items-center gap-2 pt-2 border-t border-slate-100">
                          {editingId === item.id ? (
                            <>
                              <button
                                onClick={() =>
                                  handleImprovementStatus(item.id, 'edited', editText)
                                }
                                className="px-3 py-1 rounded-lg bg-emerald-600 text-white text-xs font-semibold flex items-center gap-1 cursor-pointer"
                              >
                                <Check className="w-3.5 h-3.5" /> Save & Accept
                              </button>
                              <button
                                onClick={() => setEditingId(null)}
                                className="px-3 py-1 rounded-lg bg-slate-100 text-slate-700 text-xs font-semibold cursor-pointer"
                              >
                                Cancel
                              </button>
                            </>
                          ) : (
                            <>
                              <button
                                onClick={() => handleImprovementStatus(item.id, 'accepted')}
                                className="px-3 py-1 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-200 text-xs font-semibold flex items-center gap-1 transition-all cursor-pointer"
                              >
                                <Check className="w-3.5 h-3.5" /> Accept
                              </button>
                              <button
                                onClick={() => {
                                  setEditingId(item.id);
                                  setEditText(item.suggested_text);
                                }}
                                className="px-3 py-1 rounded-lg bg-purple-50 hover:bg-purple-100 text-purple-700 border border-purple-200 text-xs font-semibold flex items-center gap-1 transition-all cursor-pointer"
                              >
                                <Edit2 className="w-3.5 h-3.5" /> Edit
                              </button>
                              <button
                                onClick={() => handleImprovementStatus(item.id, 'rejected')}
                                className="px-3 py-1 rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 text-xs font-semibold flex items-center gap-1 transition-all cursor-pointer"
                              >
                                <X className="w-3.5 h-3.5" /> Reject
                              </button>
                            </>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          ) : (
            <div className="bg-white border border-slate-200 rounded-3xl p-12 text-center text-slate-400 shadow-xs">
              <FileText className="w-10 h-10 mx-auto mb-2 text-indigo-400" />
              <h3 className="text-base font-bold text-slate-800">No Resume Selected</h3>
              <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
                Select an uploaded resume from the left or upload a new PDF/DOCX to view structured details and AI improvements.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

