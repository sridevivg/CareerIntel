import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Briefcase,
  Plus,
  Trash2,
  Edit2,
  Layers,
  Award,
  Zap,
  CheckCircle2,
  AlertCircle,
  Building,
  RefreshCw,
} from 'lucide-react';
import { useData } from '../context/DataContext';
import { api } from '../services/api/client';
import type { Job } from '../types';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea';
import { LoadingState } from '../components/common/LoadingState';

export const Jobs: React.FC = () => {
  const navigate = useNavigate();
  const {
    jobs,
    selectedJob,
    setSelectedJob,
    addJob,
    updateJob,
    removeJob,
    fetchJobs,
  } = useData();

  const [showModal, setShowModal] = useState(false);
  const [editingJob, setEditingJob] = useState<Job | null>(null);
  const [loading, setLoading] = useState(() => jobs.length === 0);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Form State
  const [jobTitle, setJobTitle] = useState('');
  const [company, setCompany] = useState('');
  const [description, setDescription] = useState('');
  const [location, setLocation] = useState('');
  const [employmentType, setEmploymentType] = useState('Full-time');

  useEffect(() => {
    if (jobs.length === 0) {
      fetchJobs().finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, [fetchJobs, jobs.length]);

  const handleOpenModal = (jobToEdit?: Job) => {
    if (jobToEdit) {
      setEditingJob(jobToEdit);
      setJobTitle(jobToEdit.job_title);
      setCompany(jobToEdit.company || '');
      setDescription(jobToEdit.description || '');
      setLocation(jobToEdit.location || '');
      setEmploymentType(jobToEdit.employment_type || 'Full-time');
    } else {
      setEditingJob(null);
      setJobTitle('');
      setCompany('');
      setDescription('');
      setLocation('');
      setEmploymentType('Full-time');
    }
    setShowModal(true);
  };

  const handleSaveJob = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!jobTitle.trim() || !description.trim()) {
      setError('Job title and description are required.');
      return;
    }

    setSaving(true);
    setError(null);
    setSuccess(null);

    try {
      if (editingJob) {
        const updated = await api.updateJob(editingJob.id, {
          job_title: jobTitle,
          company: company || undefined,
          description: description,
          location: location || undefined,
          employment_type: employmentType || undefined,
        });
        setSuccess('Job description updated and re-analyzed by AI!');
        updateJob(updated);
      } else {
        const created = await api.createJob({
          job_title: jobTitle,
          company: company || undefined,
          description: description,
          location: location || undefined,
          employment_type: employmentType || undefined,
        });
        setSuccess('Job description saved and parsed by AI!');
        addJob(created);
      }
      setShowModal(false);
    } catch (err: any) {
      setError(err.message || 'Failed to save job description');
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteJob = async (jobId: string) => {
    if (!window.confirm('Are you sure you want to delete this job description?')) return;
    try {
      await api.deleteJob(jobId);
      removeJob(jobId);
      setSuccess('Job deleted successfully');
    } catch (err: any) {
      setError(err.message || 'Failed to delete job');
    }
  };

  if (loading) {
    return <LoadingState message="Loading target job postings..." />;
  }

  return (
    <div className="space-y-8 animate-fade-in select-none">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Job Descriptions</h1>
          <p className="text-xs md:text-sm text-slate-500 mt-1">
            Save and manage target job postings. AI automatically extracts core requirements, skills, and ATS keywords.
          </p>
        </div>

        <Button
          onClick={() => handleOpenModal()}
          className="gap-2"
        >
          <Plus className="w-4 h-4" /> Add Job Description
        </Button>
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
        {/* Left Column: Jobs List */}
        <div className="lg:col-span-1 space-y-4">
          <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider flex items-center gap-2">
            <Briefcase className="w-4 h-4 text-purple-600" />
            Target Job Postings ({jobs.length})
          </h3>

          <div className="space-y-3">
            {jobs.map((job) => {
              const isSelected = selectedJob?.id === job.id;
              return (
                <div
                  key={job.id}
                  onClick={() => setSelectedJob(job)}
                  className={`p-4 rounded-2xl border transition-all cursor-pointer shadow-xs ${
                    isSelected
                      ? 'bg-purple-50/50 border-purple-500 shadow-xs'
                      : 'bg-white border-slate-200 hover:border-slate-300'
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-center gap-3 min-w-0">
                      <div className="w-9 h-9 rounded-xl bg-purple-50 text-purple-700 flex items-center justify-center shrink-0">
                        <Building className="w-4 h-4" />
                      </div>
                      <div className="min-w-0">
                        <h4 className="text-xs font-semibold text-slate-800 truncate">{job.job_title}</h4>
                        <p className="text-[11px] text-slate-500 mt-0.5 truncate">
                          {job.company || 'Unknown Company'} &bull;{' '}
                          <span className="text-purple-700 font-semibold">{job.location || 'Remote'}</span>
                        </p>
                      </div>
                    </div>

                    <div className="flex items-center gap-1 shrink-0">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleOpenModal(job);
                        }}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-indigo-600 hover:bg-slate-100 transition-colors cursor-pointer"
                        title="Edit Job"
                      >
                        <Edit2 className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDeleteJob(job.id);
                        }}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition-colors cursor-pointer"
                        title="Delete Job"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>

                  <div className="mt-2.5 flex items-center justify-between text-[10px]">
                    <span className="capitalize px-2 py-0.5 rounded-md bg-slate-100 text-slate-600 border border-slate-200">
                      {job.employment_type || 'Full-time'}
                    </span>
                    <span className="text-emerald-700 font-bold uppercase">
                      Status: {job.parse_status}
                    </span>
                  </div>
                </div>
              );
            })}

            {jobs.length === 0 && (
              <div className="p-8 rounded-2xl bg-white border border-slate-200 border-dashed text-center">
                <Briefcase className="w-8 h-8 text-slate-400 mx-auto mb-2" />
                <p className="text-xs text-slate-500">No target jobs saved yet.</p>
                <button
                  onClick={() => handleOpenModal()}
                  className="mt-2 text-xs text-purple-600 font-semibold underline cursor-pointer"
                >
                  Add your first job description
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Structured AI Requirements */}
        <div className="lg:col-span-2 space-y-6">
          {selectedJob ? (
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-xs space-y-6">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-100 gap-4">
                <div>
                  <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
                    <Briefcase className="w-4 h-4 text-purple-600" />
                    {selectedJob.job_title}
                  </h2>
                  <p className="text-xs text-slate-500 mt-0.5">
                    {selectedJob.company && <span className="font-semibold text-slate-800">{selectedJob.company} &bull; </span>}
                    {selectedJob.location || 'Remote'} &bull; {selectedJob.employment_type || 'Full-time'}
                  </p>
                </div>

                <Button
                  size="sm"
                  onClick={() => navigate('/analysis')}
                  className="gap-1.5"
                >
                  <Zap className="w-3.5 h-3.5" />
                  <span>Match with Resume</span>
                </Button>
              </div>

              {/* Extracted Requirements View */}
              {selectedJob.parsed_requirements ? (
                <div className="space-y-5 text-xs">
                  {/* Required Skills */}
                  {selectedJob.parsed_requirements.required_skills && (
                    <div>
                      <h4 className="font-bold text-slate-700 uppercase tracking-wider text-[10px] mb-2 flex items-center gap-1.5">
                        <Layers className="w-3.5 h-3.5 text-purple-600" />
                        Must-Have Required Skills ({selectedJob.parsed_requirements.required_skills.length})
                      </h4>
                      <div className="flex flex-wrap gap-1.5">
                        {selectedJob.parsed_requirements.required_skills.map((skill, idx) => (
                          <span
                            key={idx}
                            className="px-2.5 py-1 rounded-xl text-xs bg-purple-50 text-purple-700 border border-purple-200 font-medium"
                          >
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Preferred Skills */}
                  {selectedJob.parsed_requirements.preferred_skills && selectedJob.parsed_requirements.preferred_skills.length > 0 && (
                    <div>
                      <h4 className="font-bold text-slate-700 uppercase tracking-wider text-[10px] mb-2">
                        Preferred / Nice-to-Have Skills
                      </h4>
                      <div className="flex flex-wrap gap-1.5">
                        {selectedJob.parsed_requirements.preferred_skills.map((skill, idx) => (
                          <span
                            key={idx}
                            className="px-2.5 py-1 rounded-xl text-xs bg-slate-100 text-slate-700 border border-slate-200 font-medium"
                          >
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Experience & Seniority */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    {selectedJob.parsed_requirements.seniority_level && (
                      <div className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200">
                        <span className="text-[10px] text-slate-400 uppercase font-bold block mb-1">
                          Seniority Level
                        </span>
                        <p className="text-slate-900 font-semibold capitalize text-xs">
                          {selectedJob.parsed_requirements.seniority_level}
                        </p>
                      </div>
                    )}

                    {selectedJob.parsed_requirements.experience_requirements && selectedJob.parsed_requirements.experience_requirements.length > 0 && (
                      <div className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200">
                        <span className="text-[10px] text-slate-400 uppercase font-bold block mb-1">
                          Experience Requirements
                        </span>
                        <p className="text-slate-700 text-xs">
                          {selectedJob.parsed_requirements.experience_requirements.join(', ')}
                        </p>
                      </div>
                    )}
                  </div>

                  {/* Responsibilities */}
                  {selectedJob.parsed_requirements.responsibilities && selectedJob.parsed_requirements.responsibilities.length > 0 && (
                    <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 space-y-2">
                      <h4 className="font-bold text-slate-700 uppercase tracking-wider text-[10px] flex items-center gap-1.5">
                        <Award className="w-3.5 h-3.5 text-indigo-600" />
                        Key Responsibilities
                      </h4>
                      <ul className="list-disc list-inside space-y-1 text-slate-600 text-[11px]">
                        {selectedJob.parsed_requirements.responsibilities.map((resp, rIdx) => (
                          <li key={rIdx} className="leading-relaxed">
                            {resp}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Raw Description Text */}
                  <div className="pt-3 border-t border-slate-100">
                    <h4 className="font-bold text-slate-500 uppercase tracking-wider text-[10px] mb-2">
                      Original Job Description Text
                    </h4>
                    <p className="text-slate-600 text-xs whitespace-pre-line leading-relaxed max-h-48 overflow-y-auto p-3 rounded-xl bg-slate-50 border border-slate-200">
                      {selectedJob.description}
                    </p>
                  </div>
                </div>
              ) : (
                <div className="text-center py-12 text-slate-400">
                  <RefreshCw className="w-6 h-6 animate-spin mx-auto mb-2 text-purple-600" />
                  <p className="text-xs">Extracting structured job requirements...</p>
                </div>
              )}
            </div>
          ) : (
            <div className="bg-white border border-slate-200 rounded-3xl p-12 text-center text-slate-400 shadow-xs">
              <Briefcase className="w-10 h-10 mx-auto mb-2 text-purple-400" />
              <h3 className="text-base font-bold text-slate-800">No Target Job Selected</h3>
              <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
                Select a job from the left or paste a new target job description to extract core competencies.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Create / Edit Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200 rounded-3xl p-6 w-full max-w-xl shadow-xl space-y-4 animate-fade-in">
            <h3 className="text-base font-bold text-slate-900">
              {editingJob ? 'Edit Job Description' : 'Add Target Job Description'}
            </h3>

            <form onSubmit={handleSaveJob} className="space-y-3.5 text-xs">
              <div className="space-y-1">
                <label className="block text-slate-700 font-semibold">Job Title *</label>
                <Input
                  type="text"
                  required
                  value={jobTitle}
                  onChange={(e) => setJobTitle(e.target.value)}
                  placeholder="e.g. Senior Backend Engineer"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1">
                  <label className="block text-slate-700 font-semibold">Company Name</label>
                  <Input
                    type="text"
                    value={company}
                    onChange={(e) => setCompany(e.target.value)}
                    placeholder="e.g. Acme Corp"
                  />
                </div>
                <div className="space-y-1">
                  <label className="block text-slate-700 font-semibold">Location / Remote</label>
                  <Input
                    type="text"
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                    placeholder="e.g. Remote / San Francisco"
                  />
                </div>
              </div>

              <div className="space-y-1">
                <label className="block text-slate-700 font-semibold">Job Description *</label>
                <Textarea
                  required
                  rows={7}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Paste the full job description text here..."
                />
              </div>

              <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => setShowModal(false)}
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  disabled={saving}
                  className="gap-1.5"
                >
                  {saving ? (
                    <>
                      <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                      <span>Analyzing with AI...</span>
                    </>
                  ) : (
                    <span>{editingJob ? 'Update & Re-Analyze' : 'Save & Extract Skills'}</span>
                  )}
                </Button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
