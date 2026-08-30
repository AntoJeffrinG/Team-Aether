import {
  Activity,
  BookOpenCheck,
  Compass,
  GraduationCap,
  RefreshCw,
  Route,
  Sparkles,
} from 'lucide-react';
import type { Screen } from '../types/aether';

interface NavbarProps {
  screen: Screen;
  onGoHome: () => void;
  onReset?: () => void;
  targetRole?: string;
  apiOnline: boolean;
}

const navSteps: Array<{ id: Screen; label: string; icon: typeof Compass }> = [
  { id: 'landing', label: 'Explore', icon: Compass },
  { id: 'chat', label: 'Profile', icon: GraduationCap },
  { id: 'processing', label: 'Analyze', icon: Activity },
  { id: 'result', label: 'Roadmap', icon: Route },
];

export function Navbar({ screen, onGoHome, onReset, targetRole, apiOnline }: NavbarProps) {
  return (
    <header className="sticky top-0 z-50 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        <button
          type="button"
          onClick={onGoHome}
          className="flex min-w-0 items-center gap-3 text-left"
        >
          <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-slate-950 text-white shadow-sm">
            <Sparkles className="h-5 w-5 text-cyan-300" />
          </span>
          <span className="min-w-0">
            <span className="block text-base font-black tracking-tight text-slate-950">Aether</span>
            <span className="hidden text-xs font-medium text-slate-500 sm:block">
              Adaptive learning operations platform
            </span>
          </span>
        </button>

        <nav className="hidden items-center gap-1 rounded-lg border border-slate-200 bg-slate-50 p-1 lg:flex">
          {navSteps.map((step) => {
            const Icon = step.icon;
            const active = step.id === screen;

            return (
              <span
                key={step.id}
                className={`flex items-center gap-2 rounded-md px-3 py-1.5 text-xs font-bold transition ${
                  active ? 'bg-white text-slate-950 shadow-sm' : 'text-slate-500'
                }`}
              >
                <Icon className={`h-3.5 w-3.5 ${active ? 'text-cyan-600' : 'text-slate-400'}`} />
                {step.label}
              </span>
            );
          })}
        </nav>

        <div className="flex items-center gap-2">
          {targetRole && screen === 'result' && (
            <span className="hidden max-w-[220px] truncate rounded-md border border-cyan-200 bg-cyan-50 px-3 py-1.5 text-xs font-bold text-cyan-800 md:inline">
              {targetRole}
            </span>
          )}

          <span
            className={`hidden items-center gap-2 rounded-md border px-3 py-1.5 text-xs font-bold sm:flex ${
              apiOnline
                ? 'border-emerald-200 bg-emerald-50 text-emerald-700'
                : 'border-amber-200 bg-amber-50 text-amber-800'
            }`}
            title={apiOnline ? 'Backend health check passed' : 'Backend health check failed'}
          >
            <BookOpenCheck className="h-3.5 w-3.5" />
            {apiOnline ? 'API Live' : 'API Offline'}
          </span>

          {screen !== 'landing' && (
            <button
              type="button"
              onClick={onReset || onGoHome}
              className="inline-flex items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-2 text-xs font-bold text-slate-700 shadow-sm transition hover:bg-slate-50"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">New Journey</span>
            </button>
          )}
        </div>
      </div>
    </header>
  );
}
