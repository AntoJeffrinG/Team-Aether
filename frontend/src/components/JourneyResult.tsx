import { useMemo, useState } from 'react';
import {
  Award,
  BarChart3,
  BookOpen,
  BrainCircuit,
  Calendar,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Download,
  ExternalLink,
  FileText,
  FolderGit2,
  GraduationCap,
  PlayCircle,
  Printer,
  RefreshCw,
  Route,
  Sliders,
  Target,
  Timer,
  X,
} from 'lucide-react';
import type { JourneyData, LearningResource, Milestone, SkillGap } from '../types/aether';

interface JourneyResultProps {
  journey: JourneyData;
  onReset: () => void;
  onReOrchestrate?: (updatedSkills: Record<string, number>) => void;
}

type ResourceFilter = 'all' | 'documentation' | 'project' | 'lab' | 'video';

const resourceFilters: Array<{ id: ResourceFilter; label: string }> = [
  { id: 'all', label: 'All' },
  { id: 'documentation', label: 'Docs' },
  { id: 'project', label: 'Projects' },
  { id: 'lab', label: 'Labs' },
  { id: 'video', label: 'Videos' },
];

function formatPct(value: number) {
  return `${Math.round(value * 100)}%`;
}

function resourceIcon(type: LearningResource['type']) {
  if (type === 'project') return <FolderGit2 className="h-4 w-4" />;
  if (type === 'video') return <PlayCircle className="h-4 w-4" />;
  if (type === 'lab') return <GraduationCap className="h-4 w-4" />;
  return <FileText className="h-4 w-4" />;
}

function priorityTone(priority: number) {
  if (priority >= 0.55) return 'border-rose-200 bg-rose-50 text-rose-700';
  if (priority >= 0.35) return 'border-amber-200 bg-amber-50 text-amber-800';
  return 'border-cyan-200 bg-cyan-50 text-cyan-700';
}

export function JourneyResult({ journey, onReset, onReOrchestrate }: JourneyResultProps) {
  const goal = journey.goal || 'AI Engineer';
  const rawMilestones = journey.path_planner?.path?.milestones || [];
  const skillGaps = journey.skill_gap?.skill_gaps || [];
  const masteredSkills = journey.skill_gap?.mastered_skills || [];
  const initialReadiness = journey.readiness_percentage || 10;
  const initialTotalWeeks = journey.path_planner?.total_estimated_weeks || 12;
  const summary = journey.personalization_summary;

  const [completedSteps, setCompletedSteps] = useState<Record<number, boolean>>({});
  const [expandedMilestones, setExpandedMilestones] = useState<Record<number, boolean>>({ 1: true });
  const [activeFilter, setActiveFilter] = useState<Record<number, ResourceFilter>>({});
  const [isTunerOpen, setIsTunerOpen] = useState(false);
  const [twinSkills, setTwinSkills] = useState<Record<string, number>>(() => {
    const map: Record<string, number> = {};
    journey.learner_twin?.skills?.forEach((skill) => {
      map[skill.name] = skill.mastery;
    });
    return map;
  });

  const completedCount = Object.values(completedSteps).filter(Boolean).length;
  const completionRatio = rawMilestones.length > 0 ? completedCount / rawMilestones.length : 0;
  const dynamicReadiness = Math.min(100, Math.round(initialReadiness + completionRatio * (100 - initialReadiness)));
  const remainingWeeks = Math.max(0, Math.round(initialTotalWeeks * (1 - completionRatio)));

  const strongestSkills = useMemo(
    () =>
      [...(journey.learner_twin?.skills || [])]
        .sort((a, b) => b.mastery - a.mastery)
        .slice(0, 5),
    [journey.learner_twin?.skills],
  );

  const toggleMilestoneComplete = (step: number) => {
    setCompletedSteps((prev) => ({ ...prev, [step]: !prev[step] }));
  };

  const toggleExpand = (step: number) => {
    setExpandedMilestones((prev) => ({ ...prev, [step]: !prev[step] }));
  };

  const handleExportJSON = () => {
    const dataStr = `data:text/json;charset=utf-8,${encodeURIComponent(JSON.stringify(journey, null, 2))}`;
    const downloadAnchor = document.createElement('a');
    downloadAnchor.setAttribute('href', dataStr);
    downloadAnchor.setAttribute('download', `Aether_Learning_Path_${goal.replace(/\s+/g, '_')}.json`);
    document.body.appendChild(downloadAnchor);
    downloadAnchor.click();
    downloadAnchor.remove();
  };

  const metrics = [
    {
      label: 'Role readiness',
      value: `${dynamicReadiness}%`,
      detail: `${masteredSkills.length} mastered skills`,
      icon: Award,
      tone: 'text-cyan-700 bg-cyan-50 border-cyan-200',
    },
    {
      label: 'Timeline',
      value: `~${remainingWeeks} weeks`,
      detail: `${summary?.weekly_hours || 10} hrs/week`,
      icon: Calendar,
      tone: 'text-violet-700 bg-violet-50 border-violet-200',
    },
    {
      label: 'Milestones',
      value: `${rawMilestones.length}`,
      detail: `${completedCount} completed`,
      icon: Route,
      tone: 'text-emerald-700 bg-emerald-50 border-emerald-200',
    },
    {
      label: 'Open gaps',
      value: `${skillGaps.length}`,
      detail: `Overall gap ${formatPct(journey.skill_gap?.overall_gap || 0)}`,
      icon: BarChart3,
      tone: 'text-amber-800 bg-amber-50 border-amber-200',
    },
  ];

  return (
    <main className="min-h-[calc(100vh-4rem)] bg-[#f5f7fb] pb-10">
      <div className="sticky top-16 z-30 border-b border-slate-200 bg-white/95 px-4 py-3 backdrop-blur sm:px-6 lg:px-8">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3">
          <div className="flex min-w-0 items-center gap-3">
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-slate-950 text-cyan-300">
              <Target className="h-4 w-4" />
            </span>
            <div className="min-w-0">
              <p className="truncate text-sm font-black text-slate-950">{goal}</p>
              <p className="text-xs font-medium text-slate-500">Personalized learning roadmap</p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => setIsTunerOpen(true)}
              className="inline-flex items-center gap-2 rounded-md border border-cyan-200 bg-cyan-50 px-3 py-2 text-xs font-black text-cyan-800 transition hover:bg-cyan-100"
            >
              <Sliders className="h-3.5 w-3.5" />
              Tune Twin
            </button>
            <button
              type="button"
              onClick={handleExportJSON}
              className="inline-flex items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-2 text-xs font-black text-slate-700 shadow-sm transition hover:bg-slate-50"
            >
              <Download className="h-3.5 w-3.5" />
              Export
            </button>
            <button
              type="button"
              onClick={() => window.print()}
              className="inline-flex items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-2 text-xs font-black text-slate-700 shadow-sm transition hover:bg-slate-50"
            >
              <Printer className="h-3.5 w-3.5" />
              Print
            </button>
            <button
              type="button"
              onClick={onReset}
              className="inline-flex items-center gap-2 rounded-md bg-slate-950 px-3 py-2 text-xs font-black text-white shadow-sm transition hover:bg-slate-800"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              New Journey
            </button>
          </div>
        </div>
      </div>

      <div className="mx-auto max-w-7xl space-y-6 px-4 pt-6 sm:px-6 lg:px-8">
        <section className="grid gap-4 md:grid-cols-4">
          {metrics.map((metric) => {
            const Icon = metric.icon;

            return (
              <div key={metric.label} className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
                <div className="flex items-center justify-between gap-4">
                  <span className="text-xs font-black uppercase tracking-wide text-slate-500">{metric.label}</span>
                  <span className={`flex h-9 w-9 items-center justify-center rounded-lg border ${metric.tone}`}>
                    <Icon className="h-4 w-4" />
                  </span>
                </div>
                <p className="mt-4 text-3xl font-black tracking-tight text-slate-950">{metric.value}</p>
                <p className="mt-1 text-sm font-medium text-slate-500">{metric.detail}</p>
              </div>
            );
          })}
        </section>

        <section className="grid gap-6 lg:grid-cols-[0.95fr_1.05fr]">
          <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
            <div className="flex items-start gap-4">
              <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg bg-slate-950 text-cyan-300">
                <BrainCircuit className="h-5 w-5" />
              </span>
              <div>
                <p className="text-xs font-black uppercase tracking-wide text-cyan-700">Aether Rationale</p>
                <h2 className="mt-1 text-xl font-black tracking-tight text-slate-950">Why this route</h2>
                <p className="mt-3 text-sm leading-7 text-slate-600">
                  {journey.explanation ||
                    'Aether sequenced the plan by prerequisite order, role importance, and your current mastery levels.'}
                </p>
              </div>
            </div>
          </div>

          <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
            <div className="mb-4 flex items-center justify-between gap-4">
              <div>
                <p className="text-xs font-black uppercase tracking-wide text-cyan-700">Learner Twin</p>
                <h2 className="mt-1 text-xl font-black tracking-tight text-slate-950">Baseline Profile</h2>
              </div>
              <BookOpen className="h-5 w-5 text-cyan-700" />
            </div>
            <div className="grid gap-3 sm:grid-cols-3">
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                <p className="text-xs font-black uppercase tracking-wide text-slate-500">Experience</p>
                <p className="mt-1 text-sm font-bold text-slate-900">{summary?.experience || 'Developer'}</p>
              </div>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                <p className="text-xs font-black uppercase tracking-wide text-slate-500">Style</p>
                <p className="mt-1 text-sm font-bold text-slate-900">{summary?.learning_style || 'Project-based'}</p>
              </div>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                <p className="text-xs font-black uppercase tracking-wide text-slate-500">Target</p>
                <p className="mt-1 truncate text-sm font-bold text-slate-900">{summary?.target_role || goal}</p>
              </div>
            </div>
            {strongestSkills.length > 0 && (
              <div className="mt-4 flex flex-wrap gap-2">
                {strongestSkills.map((skill) => (
                  <span key={skill.name} className="rounded-md border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-xs font-bold text-emerald-700">
                    {skill.name} {formatPct(skill.mastery)}
                  </span>
                ))}
              </div>
            )}
          </div>
        </section>

        <section className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-5 flex flex-col justify-between gap-2 sm:flex-row sm:items-end">
            <div>
              <p className="text-xs font-black uppercase tracking-wide text-cyan-700">Gap Analysis</p>
              <h2 className="mt-1 text-xl font-black tracking-tight text-slate-950">Skill Gap Matrix</h2>
            </div>
            <p className="text-sm font-medium text-slate-500">Higher priority gaps should be addressed earlier when prerequisites allow.</p>
          </div>

          {skillGaps.length > 0 ? (
            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {skillGaps.map((gap: SkillGap) => (
                <div key={gap.skill} className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <div className="flex items-start justify-between gap-3">
                    <h3 className="text-sm font-black text-slate-950">{gap.skill}</h3>
                    <span className={`rounded-md border px-2 py-1 text-[11px] font-black ${priorityTone(gap.priority)}`}>
                      P {gap.priority.toFixed(2)}
                    </span>
                  </div>
                  <div className="mt-4 space-y-2">
                    <div className="flex justify-between text-xs font-bold text-slate-500">
                      <span>Current {formatPct(gap.current_mastery)}</span>
                      <span>Target {formatPct(gap.required_mastery)}</span>
                    </div>
                    <div className="relative h-2 rounded-full bg-slate-200">
                      <div
                        className="absolute inset-y-0 left-0 rounded-full bg-cyan-500"
                        style={{ width: `${Math.round(gap.current_mastery * 100)}%` }}
                      />
                      <div
                        className="absolute inset-y-0 left-0 rounded-full bg-cyan-500/20"
                        style={{ width: `${Math.round(gap.required_mastery * 100)}%` }}
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-sm font-bold text-emerald-800">
              Your profile already satisfies the tracked requirements for this role.
            </div>
          )}
        </section>

        <section className="space-y-4">
          <div className="flex flex-col justify-between gap-2 sm:flex-row sm:items-end">
            <div>
              <p className="text-xs font-black uppercase tracking-wide text-cyan-700">Roadmap</p>
              <h2 className="mt-1 text-2xl font-black tracking-tight text-slate-950">Sequenced Learning Milestones</h2>
            </div>
            <span className="inline-flex w-fit items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-2 text-xs font-black text-slate-600 shadow-sm">
              <CheckCircle2 className="h-3.5 w-3.5 text-emerald-700" />
              {completedCount} of {rawMilestones.length} complete
            </span>
          </div>

          <div className="space-y-3">
            {rawMilestones.map((milestone: Milestone) => {
              const isCompleted = Boolean(completedSteps[milestone.step]);
              const isExpanded = Boolean(expandedMilestones[milestone.step]);
              const currentFilter = activeFilter[milestone.step] || 'all';
              const resources = milestone.resources || [];
              const filteredResources = currentFilter === 'all'
                ? resources
                : resources.filter((resource) => resource.type === currentFilter);

              return (
                <article
                  key={milestone.step}
                  className={`rounded-lg border bg-white shadow-sm transition ${
                    isCompleted ? 'border-emerald-200' : 'border-slate-200 hover:border-cyan-300'
                  }`}
                >
                  <div className="flex flex-col gap-4 p-5 lg:flex-row lg:items-start lg:justify-between">
                    <div className="flex min-w-0 gap-4">
                      <button
                        type="button"
                        onClick={() => toggleMilestoneComplete(milestone.step)}
                        className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-lg border text-sm font-black transition ${
                          isCompleted
                            ? 'border-emerald-600 bg-emerald-600 text-white'
                            : 'border-cyan-200 bg-cyan-50 text-cyan-800 hover:bg-cyan-100'
                        }`}
                        title={isCompleted ? 'Mark incomplete' : 'Mark complete'}
                      >
                        {isCompleted ? <CheckCircle2 className="h-5 w-5" /> : milestone.step}
                      </button>

                      <div className="min-w-0">
                        <div className="flex flex-wrap items-center gap-2">
                          <h3 className={`text-lg font-black text-slate-950 ${isCompleted ? 'line-through decoration-slate-400' : ''}`}>
                            {milestone.skill}
                          </h3>
                          {milestone.estimated_weeks && (
                            <span className="inline-flex items-center gap-1 rounded-md border border-slate-200 bg-slate-50 px-2 py-1 text-[11px] font-black text-slate-600">
                              <Timer className="h-3 w-3" />
                              {milestone.estimated_weeks} week{milestone.estimated_weeks > 1 ? 's' : ''}
                            </span>
                          )}
                        </div>
                        <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-600">{milestone.reason}</p>
                        {(milestone.prerequisites || []).length > 0 && (
                          <div className="mt-3 flex flex-wrap items-center gap-2">
                            <span className="text-xs font-black uppercase tracking-wide text-slate-400">Requires</span>
                            {milestone.prerequisites.map((prerequisite) => (
                              <span key={prerequisite} className="rounded-md border border-slate-200 bg-slate-50 px-2 py-1 text-xs font-bold text-slate-600">
                                {prerequisite}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="flex shrink-0 items-center gap-2 self-end lg:self-start">
                      <button
                        type="button"
                        onClick={() => toggleMilestoneComplete(milestone.step)}
                        className={`rounded-md px-3 py-2 text-xs font-black transition ${
                          isCompleted
                            ? 'border border-slate-200 bg-white text-slate-700 hover:bg-slate-50'
                            : 'bg-emerald-600 text-white hover:bg-emerald-700'
                        }`}
                      >
                        {isCompleted ? 'Undo' : 'Complete'}
                      </button>
                      <button
                        type="button"
                        onClick={() => toggleExpand(milestone.step)}
                        className="inline-flex h-9 w-9 items-center justify-center rounded-md border border-slate-200 bg-white text-slate-600 transition hover:bg-slate-50"
                        title={isExpanded ? 'Collapse resources' : 'Expand resources'}
                      >
                        {isExpanded ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
                      </button>
                    </div>
                  </div>

                  {isExpanded && (
                    <div className="border-t border-slate-200 bg-slate-50 p-5">
                      <div className="mb-4 flex flex-wrap items-center gap-2">
                        {resourceFilters.map((filter) => {
                          const count = filter.id === 'all'
                            ? resources.length
                            : resources.filter((resource) => resource.type === filter.id).length;

                          return (
                            <button
                              type="button"
                              key={filter.id}
                              onClick={() => setActiveFilter((prev) => ({ ...prev, [milestone.step]: filter.id }))}
                              className={`rounded-md border px-3 py-1.5 text-xs font-black transition ${
                                currentFilter === filter.id
                                  ? 'border-slate-950 bg-slate-950 text-white'
                                  : 'border-slate-200 bg-white text-slate-600 hover:border-cyan-300'
                              }`}
                            >
                              {filter.label} {count}
                            </button>
                          );
                        })}
                      </div>

                      <div className="grid gap-3 md:grid-cols-2">
                        {filteredResources.length > 0 ? (
                          filteredResources.map((resource) => (
                            <a
                              key={`${milestone.step}-${resource.title}`}
                              href={resource.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="group flex items-center justify-between gap-4 rounded-lg border border-slate-200 bg-white p-4 shadow-sm transition hover:border-cyan-300"
                            >
                              <span className="flex min-w-0 items-center gap-3">
                                <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md border border-cyan-200 bg-cyan-50 text-cyan-700">
                                  {resourceIcon(resource.type)}
                                </span>
                                <span className="min-w-0">
                                  <span className="block truncate text-sm font-black text-slate-950 group-hover:text-cyan-800">{resource.title}</span>
                                  <span className="mt-1 block text-xs font-bold capitalize text-slate-500">
                                    {resource.type} {resource.duration ? `- ${resource.duration}` : ''}
                                  </span>
                                </span>
                              </span>
                              <ExternalLink className="h-4 w-4 shrink-0 text-slate-400 group-hover:text-cyan-700" />
                            </a>
                          ))
                        ) : (
                          <div className="rounded-lg border border-slate-200 bg-white p-4 text-sm font-bold text-slate-500">
                            No resources found for this filter.
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </article>
              );
            })}
          </div>
        </section>
      </div>

      {isTunerOpen && (
        <div className="fixed inset-0 z-50 flex justify-end bg-slate-950/40 backdrop-blur-sm">
          <aside className="flex h-full w-full max-w-md flex-col overflow-y-auto border-l border-slate-200 bg-white p-6 shadow-2xl">
            <div className="flex items-start justify-between gap-4 border-b border-slate-200 pb-4">
              <div>
                <p className="text-xs font-black uppercase tracking-wide text-cyan-700">Learner Twin</p>
                <h2 className="mt-1 text-xl font-black tracking-tight text-slate-950">Adjust Skill Mastery</h2>
              </div>
              <button
                type="button"
                onClick={() => setIsTunerOpen(false)}
                className="inline-flex h-9 w-9 items-center justify-center rounded-md border border-slate-200 text-slate-500 transition hover:bg-slate-50"
                title="Close tuner"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="flex-1 space-y-5 py-5">
              {Object.entries(twinSkills).length > 0 ? (
                Object.entries(twinSkills).map(([skillName, level]) => (
                  <div key={skillName}>
                    <div className="mb-2 flex justify-between gap-3 text-sm font-black">
                      <span className="truncate text-slate-800">{skillName}</span>
                      <span className="text-cyan-700">{formatPct(level)}</span>
                    </div>
                    <input
                      type="range"
                      min="0"
                      max="1"
                      step="0.05"
                      value={level}
                      onChange={(event) => {
                        const val = Number.parseFloat(event.target.value);
                        setTwinSkills((prev) => ({ ...prev, [skillName]: val }));
                      }}
                      className="h-2 w-full cursor-pointer appearance-none rounded-full bg-slate-200 accent-cyan-600"
                    />
                  </div>
                ))
              ) : (
                <p className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm leading-6 text-slate-600">
                  No editable skills were captured for this learner profile.
                </p>
              )}
            </div>

            <div className="border-t border-slate-200 pt-4">
              <button
                type="button"
                onClick={() => {
                  setIsTunerOpen(false);
                  onReOrchestrate?.(twinSkills);
                }}
                disabled={!onReOrchestrate || Object.entries(twinSkills).length === 0}
                className="inline-flex w-full items-center justify-center gap-2 rounded-md bg-slate-950 px-4 py-3 text-sm font-black text-white shadow-sm transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-300"
              >
                <RefreshCw className="h-4 w-4" />
                Recalculate Roadmap
              </button>
            </div>
          </aside>
        </div>
      )}
    </main>
  );
}
