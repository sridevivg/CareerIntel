import React, { createContext, useContext, useState, useCallback, useRef } from 'react';
import { api } from '../services/api/client';
import type { Application, Job, Resume, ResumeAnalysis } from '../types';

interface DataContextType {
  // Resumes
  resumes: Resume[];
  selectedResume: Resume | null;
  loadingResumes: boolean;
  fetchResumes: (force?: boolean) => Promise<Resume[]>;
  setSelectedResume: (resume: Resume | null) => void;
  addResume: (resume: Resume) => void;
  updateResume: (resume: Resume) => void;
  removeResume: (id: string) => void;

  // Jobs
  jobs: Job[];
  selectedJob: Job | null;
  loadingJobs: boolean;
  fetchJobs: (force?: boolean) => Promise<Job[]>;
  setSelectedJob: (job: Job | null) => void;
  addJob: (job: Job) => void;
  updateJob: (job: Job) => void;
  removeJob: (id: string) => void;

  // Analyses
  analyses: ResumeAnalysis[];
  selectedAnalysis: ResumeAnalysis | null;
  loadingAnalyses: boolean;
  fetchAnalyses: (force?: boolean) => Promise<ResumeAnalysis[]>;
  setSelectedAnalysis: (analysis: ResumeAnalysis | null) => void;
  addAnalysis: (analysis: ResumeAnalysis) => void;

  // Applications
  applications: Application[];
  loadingApplications: boolean;
  fetchApplications: (force?: boolean) => Promise<Application[]>;
  setApplications: React.Dispatch<React.SetStateAction<Application[]>>;

  // Clear cache (e.g. on logout)
  clearData: () => void;
}

const DataContext = createContext<DataContextType | undefined>(undefined);

export const DataProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  // Resumes state
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [selectedResume, setSelectedResumeState] = useState<Resume | null>(null);
  const [loadingResumes, setLoadingResumes] = useState(false);
  const resumesFetchedRef = useRef(false);

  // Jobs state
  const [jobs, setJobs] = useState<Job[]>([]);
  const [selectedJob, setSelectedJobState] = useState<Job | null>(null);
  const [loadingJobs, setLoadingJobs] = useState(false);
  const jobsFetchedRef = useRef(false);

  // Analyses state
  const [analyses, setAnalyses] = useState<ResumeAnalysis[]>([]);
  const [selectedAnalysis, setSelectedAnalysisState] = useState<ResumeAnalysis | null>(null);
  const [loadingAnalyses, setLoadingAnalyses] = useState(false);
  const analysesFetchedRef = useRef(false);

  // Applications state
  const [applications, setApplications] = useState<Application[]>([]);
  const [loadingApplications, setLoadingApplications] = useState(false);
  const applicationsFetchedRef = useRef(false);

  // Fetch Resumes (cached unless force=true)
  const fetchResumes = useCallback(async (force = false): Promise<Resume[]> => {
    if (resumesFetchedRef.current && !force) {
      return resumes;
    }
    setLoadingResumes(true);
    try {
      const data = await api.getResumes();
      setResumes(data);
      resumesFetchedRef.current = true;
      setSelectedResumeState((prev) => {
        if (prev) {
          const matched = data.find((r) => r.id === prev.id);
          return matched || (data.length > 0 ? data[0] : null);
        }
        return data.length > 0 ? (data.find((r) => r.is_default) || data[0]) : null;
      });
      return data;
    } catch {
      return [];
    } finally {
      setLoadingResumes(false);
    }
  }, [resumes]);

  // Fetch Jobs (cached unless force=true)
  const fetchJobs = useCallback(async (force = false): Promise<Job[]> => {
    if (jobsFetchedRef.current && !force) {
      return jobs;
    }
    setLoadingJobs(true);
    try {
      const data = await api.getJobs();
      setJobs(data);
      jobsFetchedRef.current = true;
      setSelectedJobState((prev) => {
        if (prev) {
          const matched = data.find((j) => j.id === prev.id);
          return matched || (data.length > 0 ? data[0] : null);
        }
        return data.length > 0 ? data[0] : null;
      });
      return data;
    } catch {
      return [];
    } finally {
      setLoadingJobs(false);
    }
  }, [jobs]);

  // Fetch Analyses (cached unless force=true)
  const fetchAnalyses = useCallback(async (force = false): Promise<ResumeAnalysis[]> => {
    if (analysesFetchedRef.current && !force) {
      return analyses;
    }
    setLoadingAnalyses(true);
    try {
      const data = await api.getAnalyses();
      setAnalyses(data);
      analysesFetchedRef.current = true;
      setSelectedAnalysisState((prev) => {
        if (prev) {
          const matched = data.find((a) => a.id === prev.id);
          return matched || (data.length > 0 ? data[0] : null);
        }
        return data.length > 0 ? data[0] : null;
      });
      return data;
    } catch {
      return [];
    } finally {
      setLoadingAnalyses(false);
    }
  }, [analyses]);

  // Fetch Applications (cached unless force=true)
  const fetchApplications = useCallback(async (force = false): Promise<Application[]> => {
    if (applicationsFetchedRef.current && !force) {
      return applications;
    }
    setLoadingApplications(true);
    try {
      const data = await api.getApplications();
      setApplications(data);
      applicationsFetchedRef.current = true;
      return data;
    } catch {
      return [];
    } finally {
      setLoadingApplications(false);
    }
  }, [applications]);

  const setSelectedResume = useCallback((r: Resume | null) => {
    setSelectedResumeState(r);
  }, []);

  const setSelectedJob = useCallback((j: Job | null) => {
    setSelectedJobState(j);
  }, []);

  const setSelectedAnalysis = useCallback((a: ResumeAnalysis | null) => {
    setSelectedAnalysisState(a);
  }, []);

  const addResume = useCallback((newResume: Resume) => {
    setResumes((prev) => [newResume, ...prev.filter((r) => r.id !== newResume.id)]);
    setSelectedResumeState(newResume);
    resumesFetchedRef.current = true;
  }, []);

  const updateResume = useCallback((updated: Resume) => {
    setResumes((prev) => prev.map((r) => (r.id === updated.id ? updated : r)));
    setSelectedResumeState((prev) => (prev?.id === updated.id ? updated : prev));
  }, []);

  const removeResume = useCallback((id: string) => {
    setResumes((prev) => {
      const remaining = prev.filter((r) => r.id !== id);
      setSelectedResumeState((curr) => (curr?.id === id ? remaining[0] || null : curr));
      return remaining;
    });
  }, []);

  const addJob = useCallback((newJob: Job) => {
    setJobs((prev) => [newJob, ...prev.filter((j) => j.id !== newJob.id)]);
    setSelectedJobState(newJob);
    jobsFetchedRef.current = true;
  }, []);

  const updateJob = useCallback((updated: Job) => {
    setJobs((prev) => prev.map((j) => (j.id === updated.id ? updated : j)));
    setSelectedJobState((prev) => (prev?.id === updated.id ? updated : prev));
  }, []);

  const removeJob = useCallback((id: string) => {
    setJobs((prev) => {
      const remaining = prev.filter((j) => j.id !== id);
      setSelectedJobState((curr) => (curr?.id === id ? remaining[0] || null : curr));
      return remaining;
    });
  }, []);

  const addAnalysis = useCallback((newAnalysis: ResumeAnalysis) => {
    setAnalyses((prev) => [newAnalysis, ...prev.filter((a) => a.id !== newAnalysis.id)]);
    setSelectedAnalysisState(newAnalysis);
    analysesFetchedRef.current = true;
  }, []);

  const clearData = useCallback(() => {
    setResumes([]);
    setSelectedResumeState(null);
    resumesFetchedRef.current = false;

    setJobs([]);
    setSelectedJobState(null);
    jobsFetchedRef.current = false;

    setAnalyses([]);
    setSelectedAnalysisState(null);
    analysesFetchedRef.current = false;

    setApplications([]);
    applicationsFetchedRef.current = false;
  }, []);

  return (
    <DataContext.Provider
      value={{
        resumes,
        selectedResume,
        loadingResumes,
        fetchResumes,
        setSelectedResume,
        addResume,
        updateResume,
        removeResume,

        jobs,
        selectedJob,
        loadingJobs,
        fetchJobs,
        setSelectedJob,
        addJob,
        updateJob,
        removeJob,

        analyses,
        selectedAnalysis,
        loadingAnalyses,
        fetchAnalyses,
        setSelectedAnalysis,
        addAnalysis,

        applications,
        loadingApplications,
        fetchApplications,
        setApplications,

        clearData,
      }}
    >
      {children}
    </DataContext.Provider>
  );
};

export const useData = (): DataContextType => {
  const context = useContext(DataContext);
  if (!context) {
    throw new Error('useData must be used within a DataProvider');
  }
  return context;
};
