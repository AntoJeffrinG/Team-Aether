import React from 'react';
import type { SkillGap } from '../types/aether';
import { Zap } from 'lucide-react';

interface SkillGapCardProps {
  gap: SkillGap;
}

export const SkillGapCard: React.FC<SkillGapCardProps> = ({ gap }) => {
  const currentPct = Math.round(gap.current_mastery * 100);
  const targetPct = Math.round(gap.required_mastery * 100);
  const gapPct = Math.round(gap.gap * 100);

  // Priority color tag
  const priorityColor =
    gap.priority >= 0.6
      ? 'bg-rose-500/10 text-rose-400 border-rose-500/20'
      : gap.priority >= 0.4
      ? 'bg-amber-500/10 text-amber-400 border-amber-500/20'
      : 'bg-cyan-500/10 text-cyan-400 border-cyan-500/20';

  return (
    <div className="glass-card p-5 rounded-2xl border border-slate-800/90 hover:border-slate-700 transition-all hover:translate-y-[-2px] flex flex-col justify-between">
      <div>
        <div className="flex items-start justify-between gap-3 mb-3">
          <h4 className="font-semibold text-white text-base tracking-wide">{gap.skill}</h4>
          <span className={`text-[11px] font-medium px-2.5 py-0.5 rounded-full border ${priorityColor} flex items-center gap-1 shrink-0`}>
            <Zap className="w-3 h-3" />
            <span>Priority {gap.priority.toFixed(2)}</span>
          </span>
        </div>

        <div className="grid grid-cols-3 gap-2 text-xs text-slate-400 mb-4 bg-slate-900/50 p-2.5 rounded-xl border border-slate-800/60">
          <div>
            <span className="block text-[10px] text-slate-500 uppercase tracking-wider">Current</span>
            <span className="font-semibold text-slate-200">{currentPct}%</span>
          </div>
          <div>
            <span className="block text-[10px] text-slate-500 uppercase tracking-wider">Target</span>
            <span className="font-semibold text-cyan-300">{targetPct}%</span>
          </div>
          <div>
            <span className="block text-[10px] text-slate-500 uppercase tracking-wider">Gap</span>
            <span className="font-semibold text-rose-400">+{gapPct}%</span>
          </div>
        </div>
      </div>

      {/* Visual Multi-Segment Progress Bar */}
      <div>
        <div className="relative w-full h-2.5 bg-slate-800/90 rounded-full overflow-hidden">
          {/* Target marker background */}
          <div
            className="absolute top-0 bottom-0 bg-cyan-500/20 rounded-full"
            style={{ width: `${targetPct}%` }}
          />
          {/* Current fill */}
          <div
            className="absolute top-0 bottom-0 bg-gradient-to-r from-indigo-500 to-cyan-400 rounded-full transition-all duration-500"
            style={{ width: `${currentPct}%` }}
          />
        </div>
        <div className="flex justify-between items-center mt-1.5 text-[10px] text-slate-500">
          <span>0%</span>
          <span>Target {targetPct}%</span>
        </div>
      </div>
    </div>
  );
};
