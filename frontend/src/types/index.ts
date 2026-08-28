// TypeScript interfaces matching API_CONTRACT.md

export interface User {
  id: string;
  email: string;
  full_name: string;
  headline?: string;
  bio?: string;
  location?: string;
  phone?: string;
  linkedin_url?: string;
  github_url?: string;
  portfolio_url?: string;
  target_role?: string;
  experience_years?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface ParsedResumeData {
  contact_info?: {
    name?: string;
    email?: string;
    phone?: string;
    location?: string;
    linkedin?: string;
    github?: string;
  };
  summary?: string;
  skills?: string[];
  experience?: Array<{
    title: string;
    company: string;
    duration?: string;
    responsibilities?: string[];
  }>;
  education?: Array<{
    degree: string;
    institution: string;
    year?: string;
  }>;
  projects?: Array<{
    name: string;
    description: string;
    technologies?: string[];
  }>;
  certifications?: string[];
}

export interface Resume {
  id: string;
  user_id: string;
  original_filename: string;
  file_type: string;
  file_size_bytes: number;
  is_default: boolean;
  parse_status: 'pending' | 'processing' | 'completed' | 'failed';
  parsed_data?: ParsedResumeData;
  created_at: string;
  updated_at: string;
}

export interface ResumeImprovement {
  id: string;
  resume_id: string;
  section: string;
  improvement_type: string;
  original_text?: string;
  suggested_text: string;
  edited_text?: string;
  reason?: string;
  status: 'pending' | 'accepted' | 'rejected' | 'edited';
  created_at: string;
}

export interface JobParsedRequirements {
  required_skills?: string[];
  preferred_skills?: string[];
  experience_requirements?: string[];
  seniority_level?: string;
  responsibilities?: string[];
}

export interface Job {
  id: string;
  user_id: string;
  job_title: string;
  company?: string;
  description: string;
  location?: string;
  employment_type?: string;
  parse_status: 'pending' | 'processing' | 'completed' | 'failed';
  parsed_requirements?: JobParsedRequirements;
  created_at: string;
  updated_at: string;
}

export interface SkillGapItem {
  skill: string;
  status: 'strong' | 'partial' | 'missing' | 'critical';
  importance: 'high' | 'medium' | 'low';
  reason?: string;
  recommendation?: string;
}

export interface MatchScore {
  overall_score: number;
  skill_match: number;
  experience_match: number;
  project_relevance: number;
  keyword_coverage: number;
  semantic_similarity: number;
}

export interface ATSScore {
  overall_score: number;
  keyword_optimization: number;
  structure: number;
  formatting: number;
  section_completeness: number;
  job_relevance: number;
  achievement_quality: number;
  working_well?: string[];
  issues?: string[];
  recommendations?: string[];
}

export interface ResumeHealthScore {
  overall_score: number;
  section_scores?: Record<string, number>;
  good_sections?: string[];
  weak_sections?: string[];
  missing_sections?: string[];
  recommendations?: string[];
}

export interface ResumeAnalysis {
  id: string;
  resume_id: string;
  job_id: string;
  user_id: string;
  status: string;
  match?: MatchScore;
  ats?: ATSScore;
  resume_health?: ResumeHealthScore;
  skill_gaps?: SkillGapItem[];
  created_at: string;
  updated_at?: string;
}

export interface ReadinessScore {
  overall_score?: number;
  resume_score?: number;
  match_score?: number;
  skill_score?: number;
  interview_score?: number;
  label?: string;
}

export interface InterviewQuestion {
  question_id: string;
  question: string;
  question_number: number;
  category?: string;
  difficulty?: string;
}

export interface QuestionEvaluation {
  question_id: string;
  question: string;
  candidate_answer?: string;
  score?: number;
  strength?: string;
  weakness?: string;
  recommendation?: string;
}

export interface InterviewResults {
  id?: string;
  status?: string;
  overall_score?: number;
  technical_score?: number;
  problem_solving_score?: number;
  communication_score?: number;
  completeness_score?: number;
  jd_relevance_score?: number;
  strengths?: string[];
  weaknesses?: string[];
  recommendations?: string[];
  evaluation_summary?: string;
  question_evaluations?: QuestionEvaluation[];
  completed_at?: string;
}

export interface Application {
  id: string;
  user_id: string;
  job_id?: string;
  company_name?: string;
  job_title?: string;
  status: 'Applied' | 'Under Review' | 'Interview' | 'Selected' | 'Rejected';
  notes?: string;
  source?: string;
  applied_date?: string;
  created_at: string;
  updated_at: string;
}

export interface RoadmapItem {
  title: string;
  description: string;
  priority: 'high' | 'medium' | 'low' | string;
  reason?: string;
  recommended_action?: string;
  is_completed?: boolean;
}

export interface FeedbackResponse {
  id: string;
  user_id?: string;
  application_id?: string;
  analysis_id?: string;
  confirmed_feedback?: string;
  ai_inferred_reasons?: string[];
  skill_gap_issues?: string[];
  resume_issues?: string[];
  interview_issues?: string[];
  roadmap?: RoadmapItem[];
  created_at: string;
  updated_at?: string;
}

