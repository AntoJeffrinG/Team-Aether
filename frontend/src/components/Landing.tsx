import React from 'react';
import { ArrowRight, Compass, Sparkles, Layers, ShieldCheck } from 'lucide-react';

interface LandingProps {
  onStart: () => void;
}

export const Landing: React.FC<LandingProps> = ({ onStart }) => {
  return (
    <div className="min-h-screen flex flex-col justify-between px-6 py-8 md:px-12 lg:px-24 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-slate-900 via-[#090d16] to-[#04060a]">
      {/* Header */}
      <header className="flex items-center justify-between max-w-6xl w-full mx-auto">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 to-indigo-600 flex items-center justify-center shadow-lg shadow-cyan-500/20">
            <Compass className="w-5 h-5 text-white animate-pulse" />
          </div>
          <span className="text-xl font-bold tracking-widest text-white uppercase">AETHER</span>
        </div>
        <div className="text-xs tracking-wider uppercase px-3 py-1.5 rounded-full bg-slate-800/80 border border-slate-700/60 text-slate-300">
          Adaptive Learning Route
        </div>
      </header>

      {/* Hero Section */}
      <main className="max-w-4xl w-full mx-auto my-auto py-16 text-center flex flex-col items-center">
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full glass-card border border-cyan-500/30 text-cyan-300 text-sm mb-8 animate-fade-in shadow-inner shadow-cyan-500/10">
          <Sparkles className="w-4 h-4 text-cyan-400" />
          <span>The Next Generation Autonomous Path Planner</span>
        </div>

        <h1 className="text-4xl sm:text-6xl md:text-7xl font-extrabold tracking-tight text-white leading-[1.1] mb-6">
          Your path to <br />
          <span className="text-gradient-cyan">what comes next.</span>
        </h1>

        <p className="text-lg sm:text-xl text-slate-400 max-w-2xl mx-auto leading-relaxed mb-10">
          Tell Aether where you want to go. Aether understands where you are, finds the gaps, and builds your personalized learning route.
        </p>

        {/* Primary CTA Button */}
        <button
          onClick={onStart}
          className="group relative inline-flex items-center justify-center gap-3 px-8 py-4 text-base font-semibold text-white transition-all duration-300 bg-gradient-to-r from-cyan-500 via-indigo-600 to-cyan-500 bg-[length:200%_auto] hover:bg-right rounded-2xl shadow-xl shadow-cyan-500/25 hover:shadow-cyan-500/40 hover:-translate-y-0.5 active:translate-y-0 cursor-pointer"
        >
          <span>Build My Path</span>
          <ArrowRight className="w-5 h-5 transition-transform duration-300 group-hover:translate-x-1" />
        </button>

        {/* Feature Cards Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-5 mt-20 w-full text-left">
          <div className="glass-card p-6 rounded-2xl border border-slate-800/80 hover:border-slate-700 transition-colors">
            <div className="w-10 h-10 rounded-lg bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center text-cyan-400 mb-4">
              <Sparkles className="w-5 h-5" />
            </div>
            <h3 className="text-white font-semibold text-base mb-1">Conversational Discovery</h3>
            <p className="text-slate-400 text-sm leading-relaxed">
              No forms or surveys. Just a natural chat to identify your current experience and ambitions.
            </p>
          </div>

          <div className="glass-card p-6 rounded-2xl border border-slate-800/80 hover:border-slate-700 transition-colors">
            <div className="w-10 h-10 rounded-lg bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400 mb-4">
              <Layers className="w-5 h-5" />
            </div>
            <h3 className="text-white font-semibold text-base mb-1">Precise Skill Gap Engine</h3>
            <p className="text-slate-400 text-sm leading-relaxed">
              Deterministic gap and priority scoring mapped specifically to your target domain.
            </p>
          </div>

          <div className="glass-card p-6 rounded-2xl border border-slate-800/80 hover:border-slate-700 transition-colors">
            <div className="w-10 h-10 rounded-lg bg-teal-500/10 border border-teal-500/20 flex items-center justify-center text-teal-400 mb-4">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <h3 className="text-white font-semibold text-base mb-1">Prerequisite-First Routing</h3>
            <p className="text-slate-400 text-sm leading-relaxed">
              Every milestone is placed logically. Never hit a dead end because of a missing dependency.
            </p>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="text-center text-xs text-slate-600 max-w-6xl w-full mx-auto pt-6 border-t border-slate-900">
        Aether Autonomous Learning Platform · Hackathon MVP
      </footer>
    </div>
  );
};
