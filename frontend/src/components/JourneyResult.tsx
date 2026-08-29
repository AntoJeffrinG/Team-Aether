import React, { useState } from 'react';
import {
  Compass,
  CheckCircle2,
  Sparkles,
  ArrowRight,
  RotateCcw,
  BrainCircuit,
  Calendar,
} from 'lucide-react';
import type { JourneyData } from '../types/aether';
import { SkillGapCard } from './SkillGapCard';
import { LearningPath } from './LearningPath';

interface JourneyResultProps {
  journey: JourneyData;
  onReset: () => void;
}

export const JourneyResult: React.FC<JourneyResultProps> = ({ journey, onReset }) => {
  const [showModal, setShowModal] = useState(false);

  const goal = journey.goal || 'AI Engineer';
  const readiness = journey.readiness_percentage;
  const milestones = journey.path_planner?.path?.milestones || [];
  const skillGaps = journey.skill_gap?.skill_gaps || [];
  const masteredSkills = journey.skill_gap?.mastered_skills || [];
  const totalWeeks = journey.path_planner?.total_estimated_weeks;
  const summary = journey.personalization_summary;

  return (
    <div className="min-h-screen bg-[#070b12] text-slate-100 pb-20">
      {/* Top Navbar */}
      <header className="sticky top-0 z-20 glass-panel border-b border-slate-800/80 px-6 py-4">
        <div className="max-w-5xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-cyan-500 to-indigo-600 flex items-center justify-center shadow-md shadow-cyan-500/20">
              <Compass className="w-4 h-4 text-white" />
            </div>
            <span className="font-bold text-sm tracking-widest text-white uppercase">AETHER PATHWAYS</span>
          </div>

          <button
            onClick={onReset}
            className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 px-3 py-1.5 rounded-lg border border-slate-800 hover:border-slate-700 transition-colors cursor-pointer"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>New Journey</span>
          </button>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-6 py-10 space-y-12">
        {/* Section 1: Hero Header */}
        <section className="text-center pt-4">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-cyan-950/60 border border-cyan-500/30 text-cyan-400 text-xs font-semibold uppercase tracking-wider mb-4">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Your Aether Path</span>
          </div>
          <h1 className="text-4xl sm:text-5xl font-extrabold text-white tracking-tight mb-3">
            {goal}
          </h1>
          <p className="text-lg text-cyan-300/90 font-medium">
            "You're closer than you think."
          </p>
        </section>

        {/* Section 2: Current Position Card */}
        <section className="glass-panel p-6 sm:p-8 rounded-3xl border border-slate-800 shadow-xl relative overflow-hidden">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-6">
            <div>
              <span className="text-xs uppercase tracking-wider text-slate-400 font-semibold block mb-1">
                CURRENT POSITION
              </span>
              <h3 className="text-xl font-bold text-white mb-1">
                {summary?.experience || 'Software Developer · 2 years'}
              </h3>
              <p className="text-xs text-slate-400">
                Paced for {summary?.weekly_hours || 6} hours/week · {summary?.learning_style || 'Project-based'} focus
              </p>
            </div>

            {/* Readiness Gauge */}
            <div className="sm:w-64 bg-slate-900/80 p-4 rounded-2xl border border-slate-800/80">
              <div className="flex justify-between items-baseline mb-2">
                <span className="text-xs text-slate-400 font-medium">Role Readiness</span>
                <span className="text-lg font-bold text-cyan-400">{readiness}%</span>
              </div>
              <div className="w-full h-3 bg-slate-800 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-indigo-500 via-cyan-400 to-emerald-400 rounded-full transition-all duration-700"
                  style={{ width: `${readiness}%` }}
                />
              </div>
              <span className="block text-[10px] text-slate-500 mt-1.5 text-right">
                Synthesized from foundational competencies
              </span>
            </div>
          </div>

          {/* Mastered Skills Chip Row */}
          {masteredSkills.length > 0 && (
            <div className="mt-6 pt-5 border-t border-slate-800/80 flex items-center gap-2 flex-wrap">
              <span className="text-xs text-slate-400 font-medium flex items-center gap-1 mr-2">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                <span>Mastered skills recognized:</span>
              </span>
              {masteredSkills.map((m) => (
                <span
                  key={m.skill}
                  className="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-950/40 text-emerald-300 border border-emerald-500/30 flex items-center gap-1.5"
                >
                  <span>{m.skill}</span>
                  <span className="text-[10px] opacity-75">({Math.round(m.mastery * 100)}%)</span>
                </span>
              ))}
            </div>
          )}
        </section>

        {/* Section 3: Skill Gaps Grid */}
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-bold text-white tracking-wide">Your Target Skill Gaps</h2>
              <p className="text-xs text-slate-400">
                Skills identified and prioritized to achieve complete {goal} proficiency.
              </p>
            </div>
            <span className="text-xs text-slate-500 font-mono">
              {skillGaps.length} areas to develop
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {skillGaps.map((gap) => (
              <SkillGapCard key={gap.skill} gap={gap} />
            ))}
          </div>
        </section>

        {/* Section 4: Sequenced Learning Route */}
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-bold text-white tracking-wide">Your Learning Route</h2>
              <p className="text-xs text-slate-400">
                Sequenced by strict prerequisites and highest-leverage priority.
              </p>
            </div>
            {totalWeeks && (
              <div className="flex items-center gap-1.5 text-xs text-cyan-300 bg-cyan-950/50 border border-cyan-500/30 px-3 py-1.5 rounded-xl font-medium">
                <Calendar className="w-4 h-4" />
                <span>Total: ~{totalWeeks} weeks</span>
              </div>
            )}
          </div>

          <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-slate-800 shadow-xl">
            <LearningPath milestones={milestones} goalTitle={goal} />
          </div>
        </section>

        {/* Section 5: Why This Path Explanation */}
        <section className="glass-card p-6 rounded-2xl border border-cyan-500/30 bg-gradient-to-r from-cyan-950/20 via-slate-900 to-indigo-950/20">
          <div className="flex items-start gap-3.5">
            <div className="p-2 rounded-xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 shrink-0 mt-0.5">
              <BrainCircuit className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white mb-1.5 flex items-center gap-2">
                <span>Why this path?</span>
              </h3>
              <p className="text-sm text-slate-300 leading-relaxed">
                {journey.explanation ||
                  'Aether sequenced this route so all foundation prerequisites are locked in before advanced specialized topics.'}
              </p>
            </div>
          </div>
        </section>

        {/* Section 6: Personalization Summary */}
        <section className="glass-panel p-6 rounded-2xl border border-slate-800">
          <h3 className="text-xs uppercase tracking-wider text-slate-400 font-semibold mb-4">
            AETHER DESIGNED THIS PATH AROUND:
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3.5 text-xs text-slate-300">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-cyan-400 shrink-0" />
              <span>Your current experience ({summary?.experience || 'Developer'})</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-cyan-400 shrink-0" />
              <span>Your validated existing skills</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-cyan-400 shrink-0" />
              <span>Target role ({goal})</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-cyan-400 shrink-0" />
              <span>Learning style ({summary?.learning_style || 'Project-based'})</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-cyan-400 shrink-0" />
              <span>Available time ({summary?.weekly_hours || 6} hours/week)</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-cyan-400 shrink-0" />
              <span>Zero prerequisite dead-ends</span>
            </div>
          </div>
        </section>

        {/* Section 7: Final CTA */}
        <section className="text-center py-6">
          <p className="text-sm text-slate-400 mb-4 font-medium">Your route is ready.</p>
          <button
            onClick={() => setShowModal(true)}
            className="group inline-flex items-center gap-3 px-10 py-4 text-base font-bold text-white transition-all duration-300 bg-gradient-to-r from-cyan-500 via-indigo-600 to-cyan-500 bg-[length:200%_auto] hover:bg-right rounded-2xl shadow-2xl shadow-cyan-500/30 hover:shadow-cyan-500/50 hover:scale-[1.02] cursor-pointer"
          >
            <span>Start Learning</span>
            <ArrowRight className="w-5 h-5 transition-transform group-hover:translate-x-1" />
          </button>
        </section>
      </main>

      {/* Lightweight Next-Phase Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm animate-fade-in">
          <div className="glass-panel p-8 rounded-3xl border border-slate-700 max-w-sm w-full text-center shadow-2xl">
            <div className="w-12 h-12 mx-auto rounded-2xl bg-gradient-to-tr from-cyan-500 to-indigo-600 flex items-center justify-center text-white mb-4 shadow-lg shadow-cyan-500/30">
              <Sparkles className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-white mb-2">Learning Experience Coming Next</h3>
            <p className="text-sm text-slate-400 mb-6 leading-relaxed">
              In the next component, Aether will dynamically recommend tailored projects, interactive labs, and resources matching milestone 01!
            </p>
            <button
              onClick={() => setShowModal(false)}
              className="w-full py-3 bg-slate-800 hover:bg-slate-700 text-white text-sm font-semibold rounded-xl transition-colors cursor-pointer"
            >
              Got it
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
