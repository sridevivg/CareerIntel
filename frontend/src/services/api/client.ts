import type {
  AuthResponse,
  Application,
  FeedbackResponse,
  InterviewResults,
  Job,
  ReadinessScore,
  Resume,
  ResumeAnalysis,
  ResumeImprovement,
  User,
} from '../../types';

const API_BASE = import.meta.env.VITE_API_URL
  ? `${import.meta.env.VITE_API_URL.replace(/\/$/, '')}/api`
  : '/api';

class ApiClient {
  private getToken(): string | null {
    return localStorage.getItem('career_token');
  }

  private getHeaders(isFormData = false): HeadersInit {
    const headers: Record<string, string> = {};
    if (!isFormData) {
      headers['Content-Type'] = 'application/json';
    }
    const token = this.getToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
    return headers;
  }

  private async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const isFormData = options.body instanceof FormData;
    const res = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers: {
        ...this.getHeaders(isFormData),
        ...options.headers,
      },
    });

    if (res.status === 401) {
      localStorage.removeItem('career_token');
      localStorage.removeItem('career_user');
      window.dispatchEvent(new Event('auth:unauthorized'));
    }

    if (!res.ok) {
      let errorMsg = `Request failed (${res.status})`;
      try {
        const errorData = await res.json();
        if (errorData.message) {
          errorMsg = errorData.message;
        } else if (errorData.detail) {
          errorMsg = typeof errorData.detail === 'string' 
            ? errorData.detail 
            : JSON.stringify(errorData.detail);
        }
      } catch {
        // Fallback to status text
      }
      throw new Error(errorMsg);
    }

    if (res.status === 204) {
      return {} as T;
    }

    return res.json();
  }

  // --- Auth APIs ---
  async register(data: { full_name: string; email: string; password: string }): Promise<AuthResponse> {
    return this.request<AuthResponse>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async login(data: { email: string; password: string }): Promise<AuthResponse> {
    return this.request<AuthResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getMe(): Promise<User> {
    return this.request<User>('/auth/me');
  }

  async updateProfile(data: Partial<User>): Promise<User> {
    return this.request<User>('/profile', {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  // --- Resume APIs ---
  async uploadResume(file: File): Promise<Resume> {
    const formData = new FormData();
    formData.append('file', file);
    return this.request<Resume>('/resumes/upload', {
      method: 'POST',
      body: formData,
    });
  }

  async getResumes(): Promise<Resume[]> {
    return this.request<Resume[]>('/resumes');
  }

  async getResume(id: string): Promise<Resume> {
    return this.request<Resume>(`/resumes/${id}`);
  }

  async deleteResume(id: string): Promise<{ success: boolean }> {
    return this.request<{ success: boolean }>(`/resumes/${id}`, {
      method: 'DELETE',
    });
  }

  async setDefaultResume(id: string): Promise<Resume> {
    return this.request<Resume>(`/resumes/${id}/default`, {
      method: 'PUT',
    });
  }

  async generateImprovements(resumeId: string, jobId?: string): Promise<ResumeImprovement[]> {
    const query = jobId ? `?job_id=${encodeURIComponent(jobId)}` : '';
    return this.request<ResumeImprovement[]>(`/resumes/${resumeId}/improvements${query}`, {
      method: 'POST',
    });
  }

  async updateImprovement(
    resumeId: string,
    improvementId: string,
    status: 'accepted' | 'rejected' | 'edited',
    editedText?: string
  ): Promise<ResumeImprovement> {
    return this.request<ResumeImprovement>(`/resumes/${resumeId}/improvements/${improvementId}`, {
      method: 'PATCH',
      body: JSON.stringify({ status, edited_text: editedText }),
    });
  }

  async downloadResume(id: string, version: 'updated' | 'original' = 'updated'): Promise<Blob> {
    const res = await fetch(`${API_BASE}/resumes/${id}/download?version=${version}`, {
      headers: {
        ...this.getHeaders(),
      },
    });
    if (!res.ok) throw new Error('Download failed');
    return res.blob();
  }

  async downloadUpdatedResume(id: string): Promise<Blob> {
    const res = await fetch(`${API_BASE}/resumes/${id}/download-updated`, {
      headers: {
        ...this.getHeaders(),
      },
    });
    if (!res.ok) throw new Error('Download updated resume failed');
    return res.blob();
  }

  async downloadOriginalResume(id: string): Promise<Blob> {
    const res = await fetch(`${API_BASE}/resumes/${id}/download-original`, {
      headers: {
        ...this.getHeaders(),
      },
    });
    if (!res.ok) throw new Error('Download original resume failed');
    return res.blob();
  }

  // --- Jobs APIs ---
  async createJob(data: {
    job_title: string;
    company?: string;
    description: string;
    location?: string;
    employment_type?: string;
  }): Promise<Job> {
    return this.request<Job>('/jobs', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getJobs(): Promise<Job[]> {
    return this.request<Job[]>('/jobs');
  }

  async getJob(id: string): Promise<Job> {
    return this.request<Job>(`/jobs/${id}`);
  }

  async updateJob(id: string, data: Partial<Job>): Promise<Job> {
    return this.request<Job>(`/jobs/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async deleteJob(id: string): Promise<{ success: boolean }> {
    return this.request<{ success: boolean }>(`/jobs/${id}`, {
      method: 'DELETE',
    });
  }

  // --- Analysis & ATS APIs ---
  async createAnalysis(resumeId: string, jobId: string): Promise<ResumeAnalysis> {
    return this.request<ResumeAnalysis>('/analysis', {
      method: 'POST',
      body: JSON.stringify({ resume_id: resumeId, job_id: jobId }),
    });
  }

  async getAnalyses(): Promise<ResumeAnalysis[]> {
    return this.request<ResumeAnalysis[]>('/analysis');
  }

  async getAnalysis(id: string): Promise<ResumeAnalysis> {
    return this.request<ResumeAnalysis>(`/analysis/${id}`);
  }

  async getReadiness(analysisId: string): Promise<ReadinessScore> {
    return this.request<ReadinessScore>(`/analysis/${analysisId}/readiness`);
  }

  // --- Mock Interview APIs ---
  async createInterview(data: {
    resume_id?: string;
    job_id?: string;
    interview_type?: 'technical' | 'behavioral' | 'mixed';
    total_questions?: number;
  }): Promise<{ interview_id: string; first_question: any }> {
    return this.request<{ interview_id: string; first_question: any }>('/interviews', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getInterviews(): Promise<any[]> {
    return this.request<any[]>('/interviews');
  }

  async getInterview(id: string): Promise<any> {
    return this.request<any>(`/interviews/${id}`);
  }

  async submitAnswer(interviewId: string, questionId: string, answer: string): Promise<any> {
    return this.request<any>(`/interviews/${interviewId}/answer`, {
      method: 'POST',
      body: JSON.stringify({ question_id: questionId, answer }),
    });
  }

  async getInterviewResults(interviewId: string): Promise<InterviewResults> {
    return this.request<InterviewResults>(`/interviews/${interviewId}/results`);
  }

  // --- Application Tracker APIs ---
  async createApplication(data: {
    job_id?: string;
    company_name?: string;
    job_title?: string;
    status?: 'Applied' | 'Under Review' | 'Interview' | 'Selected' | 'Rejected';
    notes?: string;
    source?: string;
    applied_date?: string;
  }): Promise<Application> {
    return this.request<Application>('/applications', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getApplications(): Promise<Application[]> {
    return this.request<Application[]>('/applications');
  }

  async getApplication(id: string): Promise<Application> {
    return this.request<Application>(`/applications/${id}`);
  }

  async updateApplication(id: string, data: Partial<Application>): Promise<Application> {
    return this.request<Application>(`/applications/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async deleteApplication(id: string): Promise<{ success: boolean }> {
    return this.request<{ success: boolean }>(`/applications/${id}`, {
      method: 'DELETE',
    });
  }

  // --- Feedback & Rejection Intelligence APIs ---
  async createFeedback(data: {
    application_id?: string;
    analysis_id?: string;
    confirmed_feedback_text?: string;
  }): Promise<FeedbackResponse> {
    return this.request<FeedbackResponse>('/feedback', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getFeedback(id: string): Promise<FeedbackResponse> {
    return this.request<FeedbackResponse>(`/feedback/${id}`);
  }
}

export const api = new ApiClient();

