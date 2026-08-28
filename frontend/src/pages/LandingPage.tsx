import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles,
  ArrowRight,
  ShieldCheck,
  FileText,
  BarChart3,
  Target,
  MessageSquareCode,
  ListTodo,
  Cpu,
  CheckCircle2,
  Check,
  Clock,
  Zap,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { Button } from '../components/ui/button';
import { ScoreGauge } from '../components/ScoreGauge';

export const LandingPage: React.FC = () => {
  const { token, openAuthModal } = useAuth();
  const navigate = useNavigate();

  const handlePrimaryCTA = () => {
    if (token) {
      navigate('/dashboard');
    } else {
      openAuthModal('register');
    }
  };

  const handleSecondaryCTA = () => {
    const el = document.getElementById('features');
    if (el) {
      el.scrollIntoView({ behavior: 'smooth' });
    }
  };

  const features = [
    {
      icon: FileText,
      badge: 'Parsing & Extraction',
      badgeBg: 'bg-indigo-50 text-indigo-700 border-indigo-200',
      iconBg: 'bg-indigo-50 text-indigo-600',
      title: 'Evidence-Grounded Resume Analysis',
      description:
        'Upload PDF or DOCX documents to extract structured profiles. The AI strictly analyzes your real background—ensuring all suggestions are rooted in existing facts without fabricating unverified metrics.',
    },
    {
      icon: BarChart3,
      badge: 'Role Alignment',
      badgeBg: 'bg-purple-50 text-purple-700 border-purple-200',
      iconBg: 'bg-purple-50 text-purple-600',
      title: 'Multi-Dimensional Match Matrix',
      description:
        'Deeply compares candidate resumes against target job descriptions using normalized scoring dimensions across skills, experience, project relevance, and semantic similarity.',
    },
    {
      icon: Target,
      badge: 'Competency Matrix',
      badgeBg: 'bg-emerald-50 text-emerald-700 border-emerald-200',
      iconBg: 'bg-emerald-50 text-emerald-600',
      title: '4-Tier Skill Gap Classification',
      description:
        'Identifies exact competency gaps between your resume and market expectations, categorizing every skill into Strong, Partial, Missing, and Critical tiers with targeted advice.',
    },
    {
      icon: MessageSquareCode,
      badge: 'Simulation & Coaching',
      badgeBg: 'bg-pink-50 text-pink-700 border-pink-200',
      iconBg: 'bg-pink-50 text-pink-600',
      title: 'Adaptive AI Mock Interviewer',
      description:
        'Engage in interactive technical, behavioral, or mixed mock interviews where question sequencing and complexity dynamically adapt based on your live responses.',
    },
    {
      icon: ListTodo,
      badge: 'Lifecycle Tracking',
      badgeBg: 'bg-amber-50 text-amber-800 border-amber-200',
      iconBg: 'bg-amber-50 text-amber-800',
      title: 'Kanban Application Pipeline',
      description:
        'Track all your active job applications across clear recruitment stages with quick shortcuts directly into targeted interview prep and rejection intelligence.',
    },
    {
      icon: Cpu,
      badge: 'Career Diagnostics',
      badgeBg: 'bg-blue-50 text-blue-700 border-blue-200',
      iconBg: 'bg-blue-50 text-blue-600',
      title: 'Rejection Intelligence & Roadmap',
      description:
        'Transform job rejections into actionable growth. The system strictly separates confirmed employer feedback from AI inferences and builds a personalized priority roadmap.',
    },
  ];

  const atsDimensions = [
    { name: 'Keyword Optimization', score: '94%', desc: 'Exact & semantic match against target skills' },
    { name: 'Section Completeness', score: '96%', desc: 'Verified standard headers and contact fields' },
    { name: 'Structure & Hierarchy', score: '90%', desc: 'Clean top-to-bottom layout for parser clarity' },
    { name: 'Formatting & Readability', score: '92%', desc: 'Table-free, single-column parsing compliance' },
  ];

  return (
    <div className="space-y-24 md:space-y-32 pb-24 select-none">
      {/* 1. HERO SECTION */}
      <section className="relative overflow-hidden pt-16 md:pt-24 px-6 text-center max-w-[1200px] mx-auto">
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[300px] bg-indigo-50/70 rounded-full blur-3xl pointer-events-none -z-10" />

        <div className="max-w-3xl mx-auto space-y-6">
          {/* Eyebrow badge */}
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-[#EDE9FE] border border-[#DDD6FE] text-[#5B21B6] text-xs font-semibold shadow-2xs">
            <Sparkles className="w-3.5 h-3.5" />
            <span>AI CAREER INTELLIGENCE</span>
          </div>

          {/* Headline */}
          <h1 className="text-4xl sm:text-5xl md:text-6xl font-extrabold text-slate-900 tracking-tight leading-[1.12]">
            Turn Your Resume Into Your <span className="text-indigo-600">Competitive Advantage</span>
          </h1>

          {/* Description */}
          <p className="text-slate-600 text-sm md:text-base leading-relaxed max-w-2xl mx-auto">
            Analyze your resume, understand ATS compatibility, identify skill gaps, and prepare for interviews with evidence-backed AI career tools.
          </p>

          {/* CTA Buttons */}
          <div className="flex flex-col sm:flex-row items-center justify-center gap-3 pt-2">
            <Button
              size="lg"
              onClick={handlePrimaryCTA}
              className="w-full sm:w-auto px-7 shadow-xs gap-2"
            >
              <span>{token ? 'Go to Dashboard' : 'Analyze My Resume'}</span>
              <ArrowRight className="w-4 h-4" />
            </Button>
            <Button
              variant="secondary"
              size="lg"
              onClick={handleSecondaryCTA}
              className="w-full sm:w-auto px-7"
            >
              Explore Features
            </Button>
          </div>

          {/* Trust badges */}
          <div className="pt-8 flex flex-wrap items-center justify-center gap-6 text-xs text-slate-500 font-medium">
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-600" /> Grounded in Resume Facts
            </span>
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-indigo-600" /> ATS Compatibility Audit
            </span>
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-purple-600" /> Adaptive Mock Interviews
            </span>
          </div>
        </div>
      </section>

      {/* 2. FEATURES SECTION */}
      <section id="features" className="max-w-[1200px] mx-auto px-6 space-y-12 scroll-mt-24">
        <div className="text-center space-y-3 max-w-2xl mx-auto">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-indigo-50 border border-indigo-200 text-indigo-700 text-xs font-semibold">
            <Zap className="w-3.5 h-3.5" /> Full Feature Suite
          </div>
          <h2 className="text-2xl md:text-4xl font-extrabold text-slate-900 tracking-tight">
            Engineered for Candidate Preparedness
          </h2>
          <p className="text-xs md:text-sm text-slate-500 leading-relaxed">
            Everything you need to optimize your application materials and practice rigorous technical interviews.
          </p>
        </div>

        {/* 3-Column Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feat, idx) => {
            const Icon = feat.icon;
            return (
              <div
                key={idx}
                className="p-6 rounded-2xl bg-white border border-slate-200 flex flex-col justify-between space-y-4 hover:border-slate-300 hover:shadow-xs transition-all"
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <div className={`w-10 h-10 rounded-xl ${feat.iconBg} flex items-center justify-center`}>
                      <Icon className="w-5 h-5" />
                    </div>
                    <span className={`text-[10px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full border ${feat.badgeBg}`}>
                      {feat.badge}
                    </span>
                  </div>

                  <h3 className="text-base font-bold text-slate-900 tracking-tight">{feat.title}</h3>
                  <p className="text-xs text-slate-600 leading-relaxed">{feat.description}</p>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* 3. ATS ENGINE SECTION */}
      <section id="ats" className="max-w-[1200px] mx-auto px-6 scroll-mt-24">
        <div className="p-8 md:p-12 rounded-3xl bg-white border border-slate-200 shadow-xs grid grid-cols-1 lg:grid-cols-2 gap-10 items-center">
          {/* Left: ATS Explanation */}
          <div className="space-y-6">
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs font-semibold">
              <ShieldCheck className="w-3.5 h-3.5" /> ATS Compatibility Engine
            </div>

            <h2 className="text-2xl md:text-3xl font-extrabold text-slate-900 tracking-tight leading-tight">
              Beat Automated Screening Filters with High Precision
            </h2>

            <p className="text-xs md:text-sm text-slate-600 leading-relaxed">
              Applicant Tracking Systems screen out candidate resumes before a recruiter ever reads them. Our multi-layer ATS engine diagnostics evaluate keyword density, layout compliance, and formatting structure.
            </p>

            {/* 4 Dimension sub-items */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 pt-2">
              {atsDimensions.map((dim, idx) => (
                <div key={idx} className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
                  <div className="flex justify-between items-center">
                    <span className="text-xs font-bold text-slate-800">{dim.name}</span>
                    <span className="text-xs font-extrabold text-emerald-700">{dim.score}</span>
                  </div>
                  <p className="text-[11px] text-slate-500 leading-snug">{dim.desc}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Right: ATS Score Gauge Card */}
          <div className="bg-slate-50/70 border border-slate-200 rounded-2xl p-8 flex flex-col items-center justify-center space-y-4 shadow-2xs">
            <span className="text-xs font-bold text-slate-700 uppercase tracking-wider">
              ATS Compatibility Audit
            </span>
            <ScoreGauge
              score={82}
              label="Strong Match"
              sublabel="High compatibility across major parsers"
              size="lg"
            />
            <div className="flex items-center gap-2 pt-3 border-t border-slate-200 text-xs text-slate-600">
              <Check className="w-4 h-4 text-emerald-600" />
              <span>Standard section headers verified</span>
            </div>
          </div>
        </div>
      </section>

      {/* 4. MOCK INTERVIEW SECTION */}
      <section id="mock-interview" className="max-w-[1200px] mx-auto px-6 space-y-12 scroll-mt-24">
        <div className="text-center space-y-3 max-w-2xl mx-auto">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-pink-50 border border-pink-200 text-pink-700 text-xs font-semibold">
            <MessageSquareCode className="w-3.5 h-3.5" /> Adaptive Interview Simulator
          </div>
          <h2 className="text-2xl md:text-4xl font-extrabold text-slate-900 tracking-tight">
            Dynamic AI Mock Interview Practice
          </h2>
          <p className="text-xs md:text-sm text-slate-500 leading-relaxed">
            Practice real technical and behavioral interview scenarios where question difficulty and sequencing adapt dynamically to your answers.
          </p>
        </div>

        {/* Mock Interview Interactive Preview Card */}
        <div className="p-8 md:p-10 rounded-3xl bg-white border border-slate-200 shadow-xs space-y-6">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-5 border-b border-slate-100">
            <div>
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-pink-50 text-pink-700 border border-pink-200 uppercase tracking-wider">
                Live Simulation Preview &bull; Question 2 of 5
              </span>
              <h3 className="text-base md:text-lg font-bold text-slate-900 mt-2">
                "How would you optimize database read latency for a high-traffic microservice handling millions of concurrent requests?"
              </h3>
            </div>
            <div className="flex items-center gap-3 shrink-0">
              <span className="px-3 py-1 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 flex items-center gap-1.5 font-semibold">
                <Clock className="w-3.5 h-3.5 text-pink-600" /> 02:45
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
              <span className="font-bold text-slate-800">Adaptive Questioning</span>
              <p className="text-[11px] text-slate-500">Sequences follow-ups based on the depth of your answers.</p>
            </div>
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
              <span className="font-bold text-slate-800">Multi-Metric Scoring</span>
              <p className="text-[11px] text-slate-500">Evaluates Technical Depth, Communication, and Relevance.</p>
            </div>
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
              <span className="font-bold text-slate-800">Actionable Coaching</span>
              <p className="text-[11px] text-slate-500">Highlights concrete strengths and improvement tips.</p>
            </div>
          </div>
        </div>
      </section>

      {/* 5. FINAL CTA */}
      <section className="max-w-[1200px] mx-auto px-6">
        <div className="rounded-3xl bg-[#EDE9FE]/70 border border-[#DDD6FE] p-10 md:p-14 text-center space-y-5 shadow-xs">
          <h2 className="text-2xl md:text-4xl font-extrabold text-slate-900 tracking-tight">
            Ready to Elevate Your Career?
          </h2>
          <p className="text-slate-600 text-xs md:text-sm max-w-xl mx-auto leading-relaxed">
            Analyze your resume, identify skill gaps, and improve your candidate readiness today.
          </p>
          <div className="flex justify-center pt-2">
            <Button
              size="lg"
              onClick={handlePrimaryCTA}
              className="px-8 shadow-xs gap-2"
            >
              <span>{token ? 'Open Dashboard' : 'Get Started'}</span>
              <ArrowRight className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </section>
    </div>
  );
};
