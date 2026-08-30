import {
  ArrowRight,
  BarChart3,
  BookOpen,
  BrainCircuit,
  BriefcaseBusiness,
  CheckCircle2,
  Cloud,
  Code2,
  Database,
  GraduationCap,
  Layers3,
  Route,
  Server,
  Sparkles,
  Timer,
} from 'lucide-react';
import heroAsset from '../assets/hero.png';

interface LandingProps {
  onStart: () => void;
}

const targetRoles = [
  {
    title: 'Full Stack Developer',
    icon: Server,
    skills: 'React, TypeScript, APIs, SQL',
    duration: '10-14 weeks',
    accent: 'text-cyan-700 bg-cyan-50 border-cyan-200',
  },
  {
    title: 'AI Engineer',
    icon: BrainCircuit,
    skills: 'Python, RAG, LLMs, MLOps',
    duration: '12-16 weeks',
    accent: 'text-indigo-700 bg-indigo-50 border-indigo-200',
  },
  {
    title: 'Data Scientist',
    icon: BarChart3,
    skills: 'Python, SQL, ML, Statistics',
    duration: '8-12 weeks',
    accent: 'text-emerald-700 bg-emerald-50 border-emerald-200',
  },
  {
    title: 'Backend Engineer',
    icon: Code2,
    skills: 'REST APIs, Docker, Databases',
    duration: '8-12 weeks',
    accent: 'text-sky-700 bg-sky-50 border-sky-200',
  },
  {
    title: 'Cloud Architect',
    icon: Cloud,
    skills: 'Kubernetes, Cloud, Security',
    duration: '10-15 weeks',
    accent: 'text-violet-700 bg-violet-50 border-violet-200',
  },
  {
    title: 'Data Engineer',
    icon: Database,
    skills: 'Pipelines, SQL, Distributed Systems',
    duration: '9-13 weeks',
    accent: 'text-amber-800 bg-amber-50 border-amber-200',
  },
];

const platformModules = [
  {
    title: 'Learner Twin',
    copy: 'Normalizes goals, baseline skills, learning preferences, and weekly availability into one profile.',
    icon: GraduationCap,
  },
  {
    title: 'Skill Gap Engine',
    copy: 'Scores current mastery against role requirements and ranks the highest-leverage gaps first.',
    icon: Layers3,
  },
  {
    title: 'Path Planner',
    copy: 'Orders milestones by prerequisite graph, estimated effort, and curated resource fit.',
    icon: Route,
  },
];

export function Landing({ onStart }: LandingProps) {
  return (
    <main className="min-h-[calc(100vh-4rem)] bg-[#f5f7fb]">
      <section className="mx-auto grid max-w-7xl gap-6 px-4 py-6 sm:px-6 lg:grid-cols-[1.08fr_0.92fr] lg:px-8 lg:py-8">
        <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
          <div className="mb-8 flex flex-wrap items-center gap-3">
            <span className="inline-flex items-center gap-2 rounded-md border border-cyan-200 bg-cyan-50 px-3 py-1.5 text-xs font-black uppercase tracking-wide text-cyan-800">
              <Sparkles className="h-3.5 w-3.5" />
              LearnOps Studio
            </span>
            <span className="rounded-md border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-bold text-slate-600">
              Full-stack ready MVP
            </span>
          </div>

          <div className="max-w-3xl">
            <h1 className="text-4xl font-black tracking-tight text-slate-950 sm:text-5xl lg:text-6xl">
              Aether
            </h1>
            <p className="mt-4 max-w-2xl text-base leading-7 text-slate-600 sm:text-lg">
              A professional learning platform that turns a short discovery chat into a role-ready curriculum with skill gaps, milestone sequencing, and curated resources.
            </p>
          </div>

          <div className="mt-8 grid gap-3 sm:grid-cols-3">
            <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
              <div className="text-2xl font-black text-slate-950">4</div>
              <div className="mt-1 text-xs font-bold uppercase tracking-wide text-slate-500">Core services</div>
            </div>
            <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
              <div className="text-2xl font-black text-slate-950">6+</div>
              <div className="mt-1 text-xs font-bold uppercase tracking-wide text-slate-500">Career tracks</div>
            </div>
            <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
              <div className="text-2xl font-black text-slate-950">Live</div>
              <div className="mt-1 text-xs font-bold uppercase tracking-wide text-slate-500">API pipeline</div>
            </div>
          </div>

          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <button
              type="button"
              onClick={onStart}
              className="inline-flex items-center justify-center gap-2 rounded-md bg-slate-950 px-5 py-3 text-sm font-black text-white shadow-sm transition hover:bg-slate-800"
            >
              Start Assessment
              <ArrowRight className="h-4 w-4" />
            </button>
            <a
              href="#tracks"
              className="inline-flex items-center justify-center gap-2 rounded-md border border-slate-200 bg-white px-5 py-3 text-sm font-black text-slate-700 shadow-sm transition hover:bg-slate-50"
            >
              Browse Tracks
              <BookOpen className="h-4 w-4 text-cyan-700" />
            </a>
          </div>
        </div>

        <aside className="rounded-lg border border-slate-200 bg-slate-950 p-6 text-white shadow-sm sm:p-8">
          <div className="flex items-start justify-between gap-5">
            <div>
              <p className="text-xs font-black uppercase tracking-[0.18em] text-cyan-300">Learning intelligence</p>
              <h2 className="mt-3 text-2xl font-black tracking-tight">Adaptive pipeline preview</h2>
              <p className="mt-2 text-sm leading-6 text-slate-300">
                The same orchestration used in the final roadmap runs behind this interface.
              </p>
            </div>
            <img
              src={heroAsset}
              alt="Aether layered intelligence visual"
              className="h-24 w-24 shrink-0 object-contain sm:h-32 sm:w-32"
            />
          </div>

          <div className="mt-8 space-y-3">
            {[
              ['Discover', 'Conversation captures target role and context.'],
              ['Analyze', 'Skill gaps are weighted by role importance.'],
              ['Sequence', 'Prerequisites define the milestone order.'],
              ['Deliver', 'Resources and timelines are returned to the learner.'],
            ].map(([title, copy], index) => (
              <div key={title} className="flex gap-3 rounded-lg border border-white/10 bg-white/[0.04] p-4">
                <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-cyan-400 text-sm font-black text-slate-950">
                  {index + 1}
                </span>
                <div>
                  <h3 className="text-sm font-black text-white">{title}</h3>
                  <p className="mt-1 text-xs leading-5 text-slate-300">{copy}</p>
                </div>
              </div>
            ))}
          </div>
        </aside>
      </section>

      <section id="tracks" className="mx-auto max-w-7xl px-4 pb-8 sm:px-6 lg:px-8">
        <div className="mb-4 flex flex-col justify-between gap-2 sm:flex-row sm:items-end">
          <div>
            <h2 className="text-2xl font-black tracking-tight text-slate-950">Career Track Catalog</h2>
            <p className="mt-1 text-sm text-slate-600">Each track is backed by role-specific skills and prerequisite-aware sequencing.</p>
          </div>
          <span className="inline-flex w-fit items-center gap-2 rounded-md border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-xs font-black text-emerald-700">
            <CheckCircle2 className="h-3.5 w-3.5" />
            SQLite demo mode supported
          </span>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {targetRoles.map((role) => {
            const Icon = role.icon;

            return (
              <button
                type="button"
                key={role.title}
                onClick={onStart}
                className="group rounded-lg border border-slate-200 bg-white p-5 text-left shadow-sm transition hover:-translate-y-0.5 hover:border-cyan-300 hover:shadow-md"
              >
                <div className="flex items-start justify-between gap-4">
                  <span className={`flex h-11 w-11 items-center justify-center rounded-lg border ${role.accent}`}>
                    <Icon className="h-5 w-5" />
                  </span>
                  <span className="inline-flex items-center gap-1 rounded-md bg-slate-100 px-2 py-1 text-[11px] font-black text-slate-600">
                    <Timer className="h-3 w-3" />
                    {role.duration}
                  </span>
                </div>
                <h3 className="mt-5 text-lg font-black text-slate-950">{role.title}</h3>
                <p className="mt-2 text-sm leading-6 text-slate-600">{role.skills}</p>
                <span className="mt-5 inline-flex items-center gap-2 text-xs font-black uppercase tracking-wide text-cyan-700">
                  Build route
                  <ArrowRight className="h-3.5 w-3.5 transition group-hover:translate-x-1" />
                </span>
              </button>
            );
          })}
        </div>
      </section>

      <section className="mx-auto grid max-w-7xl gap-4 px-4 pb-10 sm:px-6 lg:grid-cols-3 lg:px-8">
        {platformModules.map((module) => {
          const Icon = module.icon;

          return (
            <div key={module.title} className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <Icon className="h-5 w-5 text-cyan-700" />
              <h3 className="mt-4 text-base font-black text-slate-950">{module.title}</h3>
              <p className="mt-2 text-sm leading-6 text-slate-600">{module.copy}</p>
            </div>
          );
        })}
      </section>
    </main>
  );
}
