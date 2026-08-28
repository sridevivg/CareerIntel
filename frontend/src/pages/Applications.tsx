import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Plus,
  Trash2,
  AlertCircle,
  CheckCircle2,
  AlertTriangle,
} from 'lucide-react';
import { useData } from '../context/DataContext';
import { api } from '../services/api/client';
import type { Application } from '../types';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea';
import { LoadingState } from '../components/common/LoadingState';

export const Applications: React.FC = () => {
  const navigate = useNavigate();
  const {
    applications,
    jobs,
    fetchApplications,
    fetchJobs,
    setApplications,
  } = useData();

  const [showModal, setShowModal] = useState(false);
  const [editingApp, setEditingApp] = useState<Application | null>(null);
  const [loading, setLoading] = useState(() => applications.length === 0 && jobs.length === 0);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Form State
  const [companyName, setCompanyName] = useState('');
  const [jobTitle, setJobTitle] = useState('');
  const [status, setStatus] = useState<'Applied' | 'Under Review' | 'Interview' | 'Selected' | 'Rejected'>('Applied');
  const [notes, setNotes] = useState('');
  const [source, setSource] = useState('LinkedIn');
  const [selectedJobId, setSelectedJobId] = useState('');

  useEffect(() => {
    const promises: Promise<any>[] = [];
    if (applications.length === 0) promises.push(fetchApplications());
    if (jobs.length === 0) promises.push(fetchJobs());

    if (promises.length > 0) {
      Promise.all(promises).finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, [fetchApplications, fetchJobs, applications.length, jobs.length]);

  const handleOpenModal = (app?: Application) => {
    if (app) {
      setEditingApp(app);
      setCompanyName(app.company_name || '');
      setJobTitle(app.job_title || '');
      setStatus(app.status);
      setNotes(app.notes || '');
      setSource(app.source || 'LinkedIn');
      setSelectedJobId(app.job_id || '');
    } else {
      setEditingApp(null);
      setCompanyName('');
      setJobTitle('');
      setStatus('Applied');
      setNotes('');
      setSource('LinkedIn');
      setSelectedJobId('');
    }
    setShowModal(true);
  };

  const handleSaveApplication = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      if (editingApp) {
        const updated = await api.updateApplication(editingApp.id, {
          status,
          notes,
          source,
        });
        setApplications((prev) => prev.map((a) => (a.id === editingApp.id ? updated : a)));
        setSuccess('Application updated successfully');
      } else {
        const created = await api.createApplication({
          job_id: selectedJobId || undefined,
          company_name: companyName || undefined,
          job_title: jobTitle || undefined,
          status,
          notes: notes || undefined,
          source: source || undefined,
        });
        setApplications((prev) => [created, ...prev]);
        setSuccess('New application tracked successfully');
      }
      setShowModal(false);
    } catch (err: any) {
      setError(err.message || 'Failed to save application');
    } finally {
      setSaving(false);
    }
  };

  const handleStatusChange = async (appId: string, newStatus: any) => {
    try {
      await api.updateApplication(appId, { status: newStatus });
      setApplications((prev) =>
        prev.map((a) => (a.id === appId ? { ...a, status: newStatus } : a))
      );
    } catch (err: any) {
      setError(err.message || 'Failed to update status');
    }
  };

  const handleDelete = async (appId: string) => {
    if (!window.confirm('Delete this application record?')) return;
    try {
      await api.deleteApplication(appId);
      setApplications((prev) => prev.filter((a) => a.id !== appId));
      setSuccess('Application deleted');
    } catch (err: any) {
      setError(err.message || 'Failed to delete application');
    }
  };

  if (loading) {
    return <LoadingState message="Loading your application pipeline..." />;
  }

  const columns = ['Applied', 'Under Review', 'Interview', 'Selected', 'Rejected'] as const;

  return (
    <div className="space-y-8 animate-fade-in select-none">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Job Application Pipeline</h1>
          <p className="text-xs md:text-sm text-slate-500 mt-1">
            Track your candidate application pipeline across all recruitment stages.
          </p>
        </div>

        <Button
          onClick={() => handleOpenModal()}
          className="gap-2"
        >
          <Plus className="w-4 h-4" /> Track New Application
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

      {/* Kanban Board Columns */}
      <div className="grid grid-cols-1 md:grid-cols-5 gap-4 overflow-x-auto pb-4">
        {columns.map((col) => {
          const colApps = applications.filter((a) => a.status === col);
          return (
            <div
              key={col}
              className="bg-slate-50/70 border border-slate-200 rounded-3xl p-4 flex flex-col min-w-[220px]"
            >
              <div className="flex items-center justify-between pb-3 mb-3 border-b border-slate-200">
                <span className="font-bold text-slate-900 text-xs">{col}</span>
                <span className="w-5 h-5 rounded-full bg-white border border-slate-200 text-slate-700 text-[10px] flex items-center justify-center font-bold shadow-2xs">
                  {colApps.length}
                </span>
              </div>

              <div className="space-y-3 flex-1">
                {colApps.map((app) => (
                  <div
                    key={app.id}
                    className="p-3.5 rounded-2xl bg-white border border-slate-200 shadow-2xs space-y-2 text-xs"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <h5 className="font-bold text-slate-900 leading-tight">
                          {app.job_title || 'Position'}
                        </h5>
                        <p className="text-[11px] text-slate-500 mt-0.5 font-medium">
                          {app.company_name || 'Company'}
                        </p>
                      </div>

                      <button
                        onClick={() => handleDelete(app.id)}
                        className="text-slate-400 hover:text-rose-600 p-1 cursor-pointer"
                        title="Delete"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>

                    {app.source && (
                      <span className="inline-block px-2 py-0.5 rounded-md text-[10px] font-semibold bg-slate-100 text-slate-700">
                        {app.source}
                      </span>
                    )}

                    {app.notes && (
                      <p className="text-[11px] text-slate-600 italic line-clamp-2">
                        "{app.notes}"
                      </p>
                    )}

                    {/* Quick Move Status Dropdown */}
                    <div className="pt-2 border-t border-slate-100 flex items-center justify-between gap-2">
                      <select
                        value={app.status}
                        onChange={(e) => handleStatusChange(app.id, e.target.value)}
                        className="bg-slate-50 border border-slate-200 text-[10px] rounded-lg p-1 text-slate-700 focus:outline-none cursor-pointer"
                      >
                        {columns.map((c) => (
                          <option key={c} value={c}>
                            {c}
                          </option>
                        ))}
                      </select>

                      {app.status === 'Rejected' && (
                        <button
                          onClick={() => navigate('/feedback')}
                          className="text-[10px] text-rose-600 hover:underline flex items-center gap-1 font-semibold cursor-pointer"
                          title="Generate Rejection Intelligence"
                        >
                          <AlertTriangle className="w-3 h-3" /> Rejection AI
                        </button>
                      )}
                    </div>
                  </div>
                ))}

                {colApps.length === 0 && (
                  <div className="py-8 text-center text-slate-400 text-xs italic">
                    No applications in {col.toLowerCase()}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Modal for Track / Edit Application */}
      {showModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200 rounded-3xl p-6 w-full max-w-md shadow-xl space-y-4 animate-fade-in">
            <h3 className="text-base font-bold text-slate-900">
              {editingApp ? 'Edit Application' : 'Track Job Application'}
            </h3>

            <form onSubmit={handleSaveApplication} className="space-y-3.5 text-xs">
              {!editingApp && (
                <div className="space-y-1">
                  <label className="block text-slate-700 font-semibold">
                    Link to Saved Target Job (Optional)
                  </label>
                  <select
                    value={selectedJobId}
                    onChange={(e) => {
                      setSelectedJobId(e.target.value);
                      const matched = jobs.find((j) => j.id === e.target.value);
                      if (matched) {
                        setCompanyName(matched.company || '');
                        setJobTitle(matched.job_title);
                      }
                    }}
                    className="w-full p-2.5 rounded-xl bg-white border border-slate-300 text-slate-800 focus:outline-none focus:border-indigo-500 shadow-xs"
                  >
                    <option value="">Custom / External Application</option>
                    {jobs.map((j) => (
                      <option key={j.id} value={j.id}>
                        {j.job_title} ({j.company || 'Company'})
                      </option>
                    ))}
                  </select>
                </div>
              )}

              <div className="space-y-1">
                <label className="block text-slate-700 font-semibold">Company Name</label>
                <Input
                  type="text"
                  required
                  value={companyName}
                  onChange={(e) => setCompanyName(e.target.value)}
                  placeholder="e.g. Google, Microsoft, TechFlow"
                />
              </div>

              <div className="space-y-1">
                <label className="block text-slate-700 font-semibold">Job Title</label>
                <Input
                  type="text"
                  required
                  value={jobTitle}
                  onChange={(e) => setJobTitle(e.target.value)}
                  placeholder="e.g. Senior Software Engineer"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1">
                  <label className="block text-slate-700 font-semibold">Current Status</label>
                  <select
                    value={status}
                    onChange={(e) => setStatus(e.target.value as any)}
                    className="w-full p-2.5 rounded-xl bg-white border border-slate-300 text-slate-800 focus:outline-none focus:border-indigo-500 shadow-xs"
                  >
                    {columns.map((c) => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="space-y-1">
                  <label className="block text-slate-700 font-semibold">Source</label>
                  <Input
                    type="text"
                    value={source}
                    onChange={(e) => setSource(e.target.value)}
                    placeholder="e.g. LinkedIn, Referral"
                  />
                </div>
              </div>

              <div className="space-y-1">
                <label className="block text-slate-700 font-semibold">Notes / Follow-ups</label>
                <Textarea
                  rows={3}
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Interview notes, contact name, recruiter feedback..."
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
                >
                  {saving ? 'Saving...' : editingApp ? 'Update Application' : 'Save Application'}
                </Button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
