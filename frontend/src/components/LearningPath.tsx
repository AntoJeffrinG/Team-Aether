import React from 'react';
import type { Milestone } from '../types/aether';
import { Clock, ArrowDown, Check, Flag, Sparkles } from 'lucide-react';

interface LearningPathProps {
  milestones: Milestone[];
  goalTitle: string;
  onSkillClick: (skillName: string, skillRank: string) => void;
}

export const LearningPath: React.FC<LearningPathProps> = ({ milestones, goalTitle, onSkillClick }) => {
  return (
    <div className="relative py-4">
      {/* Start Node */}
      <div className="flex items-center gap-4 mb-8">
        <div className="w-10 h-10 rounded-full bg-cyan-950 border-2 border-cyan-400 flex items-center justify-center text-cyan-300 font-bold text-xs shadow-lg shadow-cyan-500/20 shrink-0 z-10">
          START
        </div>
        <div>
          <span className="text-xs uppercase tracking-widest text-cyan-400 font-bold">Current Starting Position</span>
          <p className="text-sm text-slate-400">Foundation established. Beginning accelerated route.</p>
        </div>
      </div>

      {/* Vertical Connecting Line */}
      <div className="relative border-l-2 border-slate-800 ml-5 space-y-8 pl-8 pb-4">
        {milestones.map((m) => {
          const currentPct = Math.round(m.current_mastery * 100);
          const targetPct = Math.round(m.target_mastery * 100);

          return (
            <div key={m.step} className="relative group">
              {/* Timeline Node Icon */}
              <div className="absolute -left-[45px] top-1.5 w-8 h-8 rounded-full bg-slate-900 border-2 border-indigo-500/70 group-hover:border-cyan-400 group-hover:scale-110 transition-all flex items-center justify-center text-white font-mono text-xs font-bold shadow-md shadow-indigo-500/20">
                {String(m.step).padStart(2, '0')}
              </div>

              {/* Milestone Card */}
              <div className="glass-card p-6 rounded-2xl border border-slate-800/90 hover:border-slate-700/80 transition-all hover:translate-x-1 shadow-lg">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2">
                  <div className="flex items-center gap-3">
                    <h4 className="text-lg font-bold text-white tracking-wide group-hover:text-cyan-300 transition-colors" style={{ cursor: 'pointer' }} onClick={() => onSkillClick(m.skill, `${Math.round(m.target_mastery * 100)}%`)}>
                      {m.skill}
                    </h4>
                  </div>
                  {m.estimated_weeks && (
                    <span className="inline-flex items-center gap-1 text-xs text-indigo-300 bg-indigo-950/60 px-3 py-1 rounded-full border border-indigo-500/30 shrink-0 w-fit">
                      <Clock className="w-3.5 h-3.5" />
                      <span>~{m.estimated_weeks} {m.estimated_weeks === 1 ? 'week' : 'weeks'}</span>
                    </span>
                  )}
                </div>

                <p className="text-sm text-slate-300 leading-relaxed mb-4">
                  {m.reason}
                </p>

                <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t border-slate-800/70 text-xs">
                  {/* Current & Target Mastery Badges */}
                  <div className="flex items-center gap-2">
                    <span className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-slate-400">
                      Current: <strong className="text-slate-200">{currentPct}%</strong>
                    </span>
                    <ArrowDown className="w-3.5 h-3.5 text-cyan-400 rotate-[-90deg]" />
                    <span className="px-2.5 py-1 rounded-lg bg-cyan-950/40 border border-cyan-500/30 text-cyan-300 font-medium">
                      Target: <strong>{targetPct}%</strong>
                    </span>
                  </div>

                  {/* Prerequisites */}
                  {m.prerequisites && m.prerequisites.length > 0 ? (
                    <div className="flex items-center gap-1.5 flex-wrap">
                      <span className="text-[11px] text-slate-500">Requires:</span>
                      {m.prerequisites.map((prereq) => (
                        <span
                          key={prereq}
                          className="px-2 py-0.5 rounded-md bg-slate-800/80 text-[11px] text-slate-300 border border-slate-700/50"
                        >
                          {prereq}
                        </span>
                      ))}
                    </div>
                  ) : (
                    <span className="text-[11px] text-emerald-400/80 flex items-center gap-1">
                      <Check className="w-3 h-3" /> No pending prerequisites
                    </span>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Goal Node */}
      <div className="flex items-center gap-4 mt-2">
        <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-cyan-500 to-indigo-600 border-2 border-white flex items-center justify-center text-white font-bold text-xs shadow-xl shadow-cyan-500/40 shrink-0 z-10 animate-bounce">
          <Flag className="w-5 h-5" />
        </div>
        <div>
          <span className="text-xs uppercase tracking-widest text-cyan-400 font-bold">TARGET DESTINATION</span>
          <h4 className="text-lg font-bold text-white flex items-center gap-2">
            <span>{goalTitle} Mastery</span>
            <Sparkles className="w-4 h-4 text-cyan-400" />
          </h4>
        </div>
      </div>
    </div>
  );
};
