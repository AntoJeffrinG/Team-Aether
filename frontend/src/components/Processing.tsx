import React, { useEffect, useState } from 'react';
import { Compass, CheckCircle2, Loader2, Sparkles, AlertCircle } from 'lucide-react';
import type { JourneyData, OnboardingProfile } from '../types/aether';
import { generateJourney } from '../services/api';

interface ProcessingProps {
  userId: string;
  onboardingProfile: OnboardingProfile;
  onFinished: (data: JourneyData) => void;
  onError: (msg: string) => void;
}

export const Processing: React.FC<ProcessingProps> = ({
  userId,
  onboardingProfile,
  onFinished,
  onError,
}) => {
  const [step, setStep] = useState<number>(1);
  const [apiError, setApiError] = useState<string | null>(null);

  useEffect(() => {
    let isMounted = true;

    const runPipeline = async () => {
      try {
        // Step 1: Starting point
        setStep(1);
        const dataPromise = generateJourney(userId, onboardingProfile);

        // Advance visual progression smoothly alongside API
        setTimeout(() => {
          if (isMounted) setStep(2);
        }, 800);

        setTimeout(() => {
          if (isMounted) setStep(3);
        }, 1600);

        const data = await dataPromise;
        if (isMounted) {
          setStep(4);
          setTimeout(() => {
            if (isMounted) onFinished(data);
          }, 800);
        }
      } catch (err: any) {
        if (isMounted) {
          setApiError(err.message || 'Something went wrong while building your path.');
        }
      }
    };

    runPipeline();

    return () => {
      isMounted = false;
    };
  }, [userId, onboardingProfile]);

  return (
    <div className="min-h-screen flex flex-col items-center justify-center px-6 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-slate-900 via-[#080c14] to-[#030508] text-slate-100">
      <div className="max-w-md w-full glass-panel p-8 sm:p-10 rounded-3xl border border-slate-800 shadow-2xl text-center relative overflow-hidden">
        {/* Ambient Top Glow */}
        <div className="absolute -top-24 left-1/2 -translate-x-1/2 w-48 h-48 bg-cyan-500/20 rounded-full blur-3xl pointer-events-none" />

        <div className="w-16 h-16 mx-auto rounded-2xl bg-gradient-to-tr from-cyan-500 to-indigo-600 flex items-center justify-center text-white shadow-xl shadow-cyan-500/30 mb-6 animate-pulse">
          <Compass className="w-8 h-8" />
        </div>

        <h2 className="text-2xl font-bold text-white mb-2">Aether is synthesizing...</h2>
        <p className="text-sm text-slate-400 mb-8">
          Analyzing your starting point and structuring your personalized learning route.
        </p>

        {apiError ? (
          <div className="p-4 rounded-xl bg-red-950/40 border border-red-800/80 text-red-300 text-sm mb-4">
            <div className="flex items-center justify-center gap-2 mb-2">
              <AlertCircle className="w-5 h-5 text-red-400" />
              <span className="font-semibold">Generation Failed</span>
            </div>
            <p className="text-xs mb-4">{apiError}</p>
            <button
              onClick={() => onError(apiError)}
              className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-white text-xs rounded-lg transition-colors cursor-pointer"
            >
              Try Again
            </button>
          </div>
        ) : (
          <div className="space-y-4 text-left">
            {/* Step 1 */}
            <div
              className={`p-3.5 rounded-xl border transition-all duration-300 flex items-center justify-between ${
                step >= 2
                  ? 'bg-emerald-950/20 border-emerald-500/30 text-emerald-300'
                  : step === 1
                  ? 'glass-card border-cyan-500/40 text-cyan-300'
                  : 'opacity-40 border-slate-800 text-slate-500'
              }`}
            >
              <div className="flex items-center gap-3">
                {step >= 2 ? (
                  <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                ) : step === 1 ? (
                  <Loader2 className="w-5 h-5 animate-spin text-cyan-400" />
                ) : (
                  <div className="w-5 h-5 rounded-full border border-slate-700" />
                )}
                <div>
                  <p className="text-sm font-medium">Understanding your starting point...</p>
                  {step >= 2 && <p className="text-[11px] text-emerald-400/80">Learner state normalized</p>}
                </div>
              </div>
            </div>

            {/* Step 2 */}
            <div
              className={`p-3.5 rounded-xl border transition-all duration-300 flex items-center justify-between ${
                step >= 3
                  ? 'bg-emerald-950/20 border-emerald-500/30 text-emerald-300'
                  : step === 2
                  ? 'glass-card border-cyan-500/40 text-cyan-300'
                  : 'opacity-40 border-slate-800 text-slate-500'
              }`}
            >
              <div className="flex items-center gap-3">
                {step >= 3 ? (
                  <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                ) : step === 2 ? (
                  <Loader2 className="w-5 h-5 animate-spin text-cyan-400" />
                ) : (
                  <div className="w-5 h-5 rounded-full border border-slate-700" />
                )}
                <div>
                  <p className="text-sm font-medium">Finding your skill gaps...</p>
                  {step >= 3 && <p className="text-[11px] text-emerald-400/80">Skill gaps & priorities identified</p>}
                </div>
              </div>
            </div>

            {/* Step 3 */}
            <div
              className={`p-3.5 rounded-xl border transition-all duration-300 flex items-center justify-between ${
                step >= 4
                  ? 'bg-emerald-950/20 border-emerald-500/30 text-emerald-300'
                  : step === 3
                  ? 'glass-card border-cyan-500/40 text-cyan-300'
                  : 'opacity-40 border-slate-800 text-slate-500'
              }`}
            >
              <div className="flex items-center gap-3">
                {step >= 4 ? (
                  <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                ) : step === 3 ? (
                  <Loader2 className="w-5 h-5 animate-spin text-cyan-400" />
                ) : (
                  <div className="w-5 h-5 rounded-full border border-slate-700" />
                )}
                <div>
                  <p className="text-sm font-medium">Designing your route...</p>
                  {step >= 4 && <p className="text-[11px] text-emerald-400/80">Learning path generated</p>}
                </div>
              </div>
            </div>
          </div>
        )}

        <div className="mt-8 flex items-center justify-center gap-2 text-xs text-slate-500">
          <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
          <span>Synchronizing with Aether Neural Knowledge Graph</span>
        </div>
      </div>
    </div>
  );
};
