import React, { useEffect, useState } from 'react';
import {
  User as UserIcon,
  Globe,
  Save,
  CheckCircle2,
  AlertCircle,
  Shield,
} from 'lucide-react';
import { api } from '../services/api/client';
import { useAuth } from '../context/AuthContext';
import type { User } from '../types';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea';

export const Profile: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const [profile, setProfile] = useState<Partial<User>>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  useEffect(() => {
    if (user) {
      setProfile({
        full_name: user.full_name || '',
        headline: user.headline || '',
        bio: user.bio || '',
        location: user.location || '',
        phone: user.phone || '',
        linkedin_url: user.linkedin_url || '',
        github_url: user.github_url || '',
        portfolio_url: user.portfolio_url || '',
        target_role: user.target_role || '',
        experience_years: user.experience_years || '',
      });
    }
  }, [user]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      await api.updateProfile({
        full_name: profile.full_name || undefined,
        headline: profile.headline || undefined,
        bio: profile.bio || undefined,
        location: profile.location || undefined,
        phone: profile.phone || undefined,
        linkedin_url: profile.linkedin_url || undefined,
        github_url: profile.github_url || undefined,
        portfolio_url: profile.portfolio_url || undefined,
        target_role: profile.target_role || undefined,
        experience_years: profile.experience_years || undefined,
      });
      await refreshUser();
      setSuccess('Candidate profile updated successfully!');
    } catch (err: any) {
      setError(err.message || 'Failed to update profile');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8 animate-fade-in select-none">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Candidate Profile & Settings</h1>
        <p className="text-xs md:text-sm text-slate-500 mt-1">
          Manage your personal information, career target role, experience level, and portfolio links.
        </p>
      </div>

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

      <form onSubmit={handleSave} className="space-y-6 text-xs">
        {/* User Card Header */}
        <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-xs flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl bg-indigo-600 text-white font-extrabold text-xl flex items-center justify-center shadow-xs">
            {user?.full_name?.charAt(0) || 'C'}
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-900">{user?.full_name}</h2>
            <p className="text-slate-500 text-xs">{user?.email}</p>
            <div className="flex items-center gap-2 mt-1.5">
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
                <Shield className="w-3 h-3" /> Verified Candidate
              </span>
            </div>
          </div>
        </div>

        {/* General Details */}
        <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-xs space-y-4">
          <h3 className="font-bold text-slate-900 text-sm pb-3 border-b border-slate-100 flex items-center gap-2">
            <UserIcon className="w-4 h-4 text-indigo-600" />
            General Information
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-1">
              <label className="block text-slate-700 font-semibold">Full Name</label>
              <Input
                type="text"
                required
                value={profile.full_name || ''}
                onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
              />
            </div>

            <div className="space-y-1">
              <label className="block text-slate-700 font-semibold">Professional Headline</label>
              <Input
                type="text"
                value={profile.headline || ''}
                onChange={(e) => setProfile({ ...profile, headline: e.target.value })}
                placeholder="e.g. Senior Backend Engineer"
              />
            </div>

            <div className="space-y-1">
              <label className="block text-slate-700 font-semibold">Target Role</label>
              <Input
                type="text"
                value={profile.target_role || ''}
                onChange={(e) => setProfile({ ...profile, target_role: e.target.value })}
                placeholder="e.g. Staff Platform Engineer"
              />
            </div>

            <div className="space-y-1">
              <label className="block text-slate-700 font-semibold">Experience Level</label>
              <Input
                type="text"
                value={profile.experience_years || ''}
                onChange={(e) => setProfile({ ...profile, experience_years: e.target.value })}
                placeholder="e.g. 5+ years"
              />
            </div>

            <div className="space-y-1">
              <label className="block text-slate-700 font-semibold">Location</label>
              <Input
                type="text"
                value={profile.location || ''}
                onChange={(e) => setProfile({ ...profile, location: e.target.value })}
                placeholder="e.g. San Francisco, CA / Remote"
              />
            </div>

            <div className="space-y-1">
              <label className="block text-slate-700 font-semibold">Phone Number</label>
              <Input
                type="text"
                value={profile.phone || ''}
                onChange={(e) => setProfile({ ...profile, phone: e.target.value })}
                placeholder="e.g. +1 (555) 019-2834"
              />
            </div>
          </div>

          <div className="space-y-1">
            <label className="block text-slate-700 font-semibold">Professional Bio / Summary</label>
            <Textarea
              rows={4}
              value={profile.bio || ''}
              onChange={(e) => setProfile({ ...profile, bio: e.target.value })}
              placeholder="Brief candidate biography..."
            />
          </div>
        </div>

        {/* Links & Socials */}
        <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-xs space-y-4">
          <h3 className="font-bold text-slate-900 text-sm pb-3 border-b border-slate-100 flex items-center gap-2">
            <Globe className="w-4 h-4 text-purple-600" />
            Portfolio & Links
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="space-y-1">
              <label className="block text-slate-700 font-semibold">LinkedIn URL</label>
              <Input
                type="url"
                value={profile.linkedin_url || ''}
                onChange={(e) => setProfile({ ...profile, linkedin_url: e.target.value })}
                placeholder="https://linkedin.com/in/..."
              />
            </div>

            <div className="space-y-1">
              <label className="block text-slate-700 font-semibold">GitHub URL</label>
              <Input
                type="url"
                value={profile.github_url || ''}
                onChange={(e) => setProfile({ ...profile, github_url: e.target.value })}
                placeholder="https://github.com/..."
              />
            </div>

            <div className="space-y-1">
              <label className="block text-slate-700 font-semibold">Portfolio Website</label>
              <Input
                type="url"
                value={profile.portfolio_url || ''}
                onChange={(e) => setProfile({ ...profile, portfolio_url: e.target.value })}
                placeholder="https://janedoe.dev"
              />
            </div>
          </div>
        </div>

        <div className="flex justify-end pt-2">
          <Button
            type="submit"
            disabled={loading}
            className="gap-2"
          >
            <Save className="w-4 h-4" />
            <span>{loading ? 'Saving Changes...' : 'Save Profile Changes'}</span>
          </Button>
        </div>
      </form>
    </div>
  );
};
