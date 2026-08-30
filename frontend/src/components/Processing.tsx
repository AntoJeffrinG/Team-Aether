import { useEffect, useState } from 'react';
import {
  AlertCircle,
  BrainCircuit,
  CheckCircle2,
  Database,
  Layers3,
  Loader2,
  Route,
} from 'lucide-react';
import type { JourneyData, OnboardingProfile } from '../types/aether';
import { generateJourney } from '../services/api';

interface ProcessingProps {
  userId: string;
  onboardingProfile: OnboardingProfile;
  onFinished: (data: JourneyData) => void;
  onError: (msg: string) => void;
}

const pipelineSteps = [
  {
    title: 'Normalize Learner Twin',
    copy: 'Persisting profile, goals, constraints, preferences, and skill confidence.',
    icon: Database,
  },
  {
    title: 'Compute Skill Gaps',
    copy: 'Comparing current mastery against target role requirements.',
    icon: Layers3,
  },
  {
    title: 'Plan Learning Path',
    copy: 'Sequencing milestones with prerequisite-aware routing.',
    icon: Route,
  },
  {
    title: 'Prepare Roadmap',
    copy: 'Packaging resources, estimates, and readiness metrics.',
    icon: BrainCircuit,
  },
];

export function Processing({
  userId,
  onboardingProfile,
  onFinished,
  onError,
}: ProcessingProps) {
  const [step, setStep] = useState<number>(0);
  const [apiError, setApiError] = useState<string | null>(null);

  useEffect(() => {
    let isMounted = true;

    const runPipeline = async () => {
      try {
        setStep(0);
        const dataPromise = generateJourney(userId, onboardingProfile);

        pipelineSteps.forEach((_, index) => {
          window.setTimeout(() => {
            if (isMounted) setStep(index + 1);
          }, 650 * (index + 1));
        });

        const data = await dataPromise;
        if (isMounted) {
          setStep(pipelineSteps.length);
          window.setTimeout(() => {
            if (isMounted) onFinished(data);
          }, 550);
        }
      } catch (err: unknown) {
        if (isMounted) {
          setApiError(err instanceof Error ? err.message : 'Something went wrong while building your path.');
        }
      }
    };

    runPipeline();

    return () => {
      isMounted = false;
    };
  }, [userId, onboardingProfile]);

  return (
    <main className="min-h-[calc(100vh-4rem)] bg-[#f5f7fb] px-4 py-10 sm:px-6 lg:px-8">
      <section className="mx-auto max-w-4xl rounded-lg border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
        <div className="flex flex-col justify-between gap-4 border-b border-slate-200 pb-6 sm:flex-row sm:items-center">
          <div>
            <p className="text-xs font-black uppercase tracking-wide text-cyan-700">Aether Orchestrator</p>
            <h1 className="mt-2 text-3xl font-black tracking-tight text-slate-950">Generating Your Learning Roadmap</h1>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
              The unified backend is running the learner twin, skill gap engine, and path planner in sequence.
            </p>
          </div>
          <span className="inline-flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-slate-950 text-cyan-300">
            <BrainCircuit className="h-6 w-6" />
          </span>
        </div>

        {apiError ? (
          <div className="mt-6 rounded-lg border border-rose-200 bg-rose-50 p-5">
            <div className="flex items-start gap-3">
              <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-rose-700" />
              <div>
                <h2 className="text-base font-black text-rose-900">Pipeline Error</h2>
                <p className="mt-1 text-sm leading-6 text-rose-700">{apiError}</p>
                <button
                  type="button"
                  onClick={() => onError(apiError)}
                  className="mt-4 rounded-md bg-rose-700 px-4 py-2 text-xs font-black text-white transition hover:bg-rose-800"
                >
                  Return to Profile
                </button>
              </div>
            </div>
          </div>
        ) : (
          <div className="mt-6 grid gap-3">
            {pipelineSteps.map((item, index) => {
              const Icon = item.icon;
              const isDone = step > index + 1;
              const isActive = step === index + 1 || (step === 0 && index === 0);

              return (
                <div
                  key={item.title}
                  className={`flex items-start justify-between gap-4 rounded-lg border p-4 transition ${
                    isDone
                      ? 'border-emerald-200 bg-emerald-50'
                      : isActive
                        ? 'border-cyan-200 bg-cyan-50'
                        : 'border-slate-200 bg-slate-50'
                  }`}
                >
                  <div className="flex items-start gap-4">
                    <span
                      className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-md border ${
                        isDone
                          ? 'border-emerald-200 bg-white text-emerald-700'
                          : isActive
                            ? 'border-cyan-200 bg-white text-cyan-700'
                            : 'border-slate-200 bg-white text-slate-400'
                      }`}
                    >
                      {isDone ? <CheckCircle2 className="h-5 w-5" /> : <Icon className="h-5 w-5" />}
                    </span>
                    <div>
                      <h2 className="text-sm font-black text-slate-950">{item.title}</h2>
                      <p className="mt-1 text-sm leading-6 text-slate-600">{item.copy}</p>
                    </div>
                  </div>
                  {isActive && <Loader2 className="mt-2 h-4 w-4 shrink-0 animate-spin text-cyan-700" />}
                </div>
              );
            })}
          </div>
        )}
      </section>
    </main>
  );
}
