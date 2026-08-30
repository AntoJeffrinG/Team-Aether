import { useEffect, useMemo, useRef, useState } from 'react';
import {
  ArrowRight,
  Bot,
  CheckCircle2,
  Clock,
  Goal,
  GraduationCap,
  Layers3,
  Loader2,
  MessageSquareText,
  Send,
  Sparkles,
  User,
} from 'lucide-react';
import type { ChatMessage, OnboardingProfile } from '../types/aether';
import { sendOnboardingMessage } from '../services/api';

interface ChatProps {
  sessionId: string;
  onComplete: (profile: OnboardingProfile) => void;
}

const quickPrompts = [
  'I want to become a Full Stack Developer',
  'I have 2 years of Python, SQL, and React experience',
  'I am a beginner but can study 8 hours per week',
  'I prefer hands-on projects and labs',
];

function getProfileSkills(profile: OnboardingProfile) {
  if (Array.isArray(profile.skills)) {
    return profile.skills.map((skill) => ({
      name: skill.name,
      level: skill.level,
    }));
  }

  return Object.entries(profile.skills || {}).map(([name, skill]) => ({
    name,
    level: skill.level,
  }));
}

function formatLearningStyle(style?: string | null) {
  if (!style) return 'Pending';
  return style.replace(/_/g, ' ').replace(/\b\w/g, (char) => char.toUpperCase());
}

export function Chat({ sessionId, onComplete }: ChatProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(20);
  const [isComplete, setIsComplete] = useState(false);
  const [currentProfile, setCurrentProfile] = useState<OnboardingProfile>({ skills: {} });
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const capturedSkills = useMemo(() => getProfileSkills(currentProfile), [currentProfile]);
  const goalTitle = currentProfile.goal?.title || 'Pending';
  const experience = currentProfile.experience?.level || currentProfile.experience?.current_role || 'Pending';
  const weeklyHours = currentProfile.constraints?.weekly_hours;
  const learningStyle = formatLearningStyle(currentProfile.preferences?.learning_style);

  const profileChecks = [
    { label: 'Goal', done: Boolean(currentProfile.goal?.title), value: goalTitle, icon: Goal },
    { label: 'Experience', done: Boolean(currentProfile.experience), value: experience, icon: GraduationCap },
    { label: 'Skills', done: capturedSkills.length > 0, value: `${capturedSkills.length} captured`, icon: Layers3 },
    { label: 'Weekly time', done: weeklyHours !== undefined && weeklyHours !== null, value: weeklyHours ? `${weeklyHours} hrs/week` : 'Pending', icon: Clock },
  ];

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  useEffect(() => {
    setMessages([
      {
        id: 'init',
        sender: 'aether',
        text: "Welcome to Aether. Tell me the role you want to grow into, and I'll map the shortest useful path from your current skills to that outcome.",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      },
    ]);
    setProgress(20);
    setIsComplete(false);
    setCurrentProfile({ skills: {} });
    setErrorMessage(null);
  }, [sessionId]);

  const handleSend = async (textToSend?: string) => {
    const userText = textToSend || input.trim();
    if (!userText || loading) return;

    setInput('');
    setErrorMessage(null);

    const userMsg: ChatMessage = {
      id: crypto.randomUUID(),
      sender: 'user',
      text: userText,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const res = await sendOnboardingMessage(sessionId, userText);
      const aetherMsg: ChatMessage = {
        id: crypto.randomUUID(),
        sender: 'aether',
        text: res.message,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      setMessages((prev) => [...prev, aetherMsg]);
      setProgress(res.completion_percentage);
      setCurrentProfile(res.profile || { skills: {} });

      if (res.onboarding_complete) {
        setIsComplete(true);
      }
    } catch (err: unknown) {
      setErrorMessage(err instanceof Error ? err.message : 'Error communicating with Aether.');
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  return (
    <main className="min-h-[calc(100vh-4rem)] bg-[#f5f7fb] px-4 py-6 sm:px-6 lg:px-8">
      <div className="mx-auto grid max-w-7xl gap-6 lg:grid-cols-[360px_1fr]">
        <aside className="space-y-4">
          <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <div className="flex items-center justify-between gap-4">
              <div>
                <p className="text-xs font-black uppercase tracking-wide text-cyan-700">Discovery Session</p>
                <h1 className="mt-1 text-xl font-black tracking-tight text-slate-950">Learner Profile</h1>
              </div>
              <span className="rounded-md bg-slate-950 px-2.5 py-1 text-xs font-black text-white">{progress}%</span>
            </div>

            <div className="mt-5 h-2 rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-cyan-500 transition-all duration-500"
                style={{ width: `${progress}%` }}
              />
            </div>

            <div className="mt-5 space-y-3">
              {profileChecks.map((item) => {
                const Icon = item.icon;

                return (
                  <div key={item.label} className="flex items-start gap-3 rounded-lg border border-slate-200 bg-slate-50 p-3">
                    <span
                      className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-md border ${
                        item.done
                          ? 'border-emerald-200 bg-emerald-50 text-emerald-700'
                          : 'border-slate-200 bg-white text-slate-400'
                      }`}
                    >
                      {item.done ? <CheckCircle2 className="h-4 w-4" /> : <Icon className="h-4 w-4" />}
                    </span>
                    <span className="min-w-0">
                      <span className="block text-xs font-black uppercase tracking-wide text-slate-500">{item.label}</span>
                      <span className="block truncate text-sm font-bold text-slate-900">{item.value}</span>
                    </span>
                  </div>
                );
              })}
            </div>
          </section>

          <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="text-sm font-black text-slate-950">Captured Skills</h2>
            <div className="mt-4 space-y-3">
              {capturedSkills.length > 0 ? (
                capturedSkills.slice(0, 8).map((skill) => (
                  <div key={skill.name}>
                    <div className="mb-1 flex items-center justify-between gap-3 text-xs font-bold">
                      <span className="truncate text-slate-700">{skill.name}</span>
                      <span className="text-cyan-700">{Math.round(skill.level * 100)}%</span>
                    </div>
                    <div className="h-1.5 rounded-full bg-slate-100">
                      <div className="h-full rounded-full bg-cyan-500" style={{ width: `${Math.round(skill.level * 100)}%` }} />
                    </div>
                  </div>
                ))
              ) : (
                <p className="text-sm leading-6 text-slate-500">Skill evidence will appear as you answer Aether's questions.</p>
              )}
            </div>
          </section>

          <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="text-sm font-black text-slate-950">Learning Preference</h2>
            <p className="mt-2 text-sm font-bold text-slate-700">{learningStyle}</p>
          </section>
        </aside>

        <section className="flex min-h-[calc(100vh-8rem)] flex-col rounded-lg border border-slate-200 bg-white shadow-sm">
          <div className="border-b border-slate-200 p-5">
            <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
              <div className="flex items-center gap-3">
                <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-slate-950 text-cyan-300">
                  <Bot className="h-5 w-5" />
                </span>
                <div>
                  <h2 className="text-lg font-black text-slate-950">Aether Mentor</h2>
                  <p className="text-sm text-slate-500">Conversational intake for the full-stack recommendation pipeline</p>
                </div>
              </div>
              <span className="inline-flex w-fit items-center gap-2 rounded-md border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-black text-slate-600">
                <MessageSquareText className="h-3.5 w-3.5 text-cyan-700" />
                Session {sessionId}
              </span>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-5">
            <div className="space-y-5">
              {messages.map((msg) => {
                const isAether = msg.sender === 'aether';

                return (
                  <div key={msg.id} className={`flex gap-3 ${isAether ? 'justify-start' : 'justify-end'}`}>
                    {isAether && (
                      <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-cyan-50 text-cyan-700">
                        <Sparkles className="h-4 w-4" />
                      </span>
                    )}

                    <div
                      className={`max-w-[85%] rounded-lg px-4 py-3 text-sm leading-6 shadow-sm sm:max-w-[72%] ${
                        isAether
                          ? 'border border-slate-200 bg-slate-50 text-slate-800'
                          : 'bg-slate-950 text-white'
                      }`}
                    >
                      <p className="whitespace-pre-wrap">{msg.text}</p>
                      <span className={`mt-2 block text-[11px] font-bold ${isAether ? 'text-slate-400' : 'text-slate-300'}`}>
                        {msg.timestamp}
                      </span>
                    </div>

                    {!isAether && (
                      <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md border border-slate-200 bg-white text-slate-600">
                        <User className="h-4 w-4" />
                      </span>
                    )}
                  </div>
                );
              })}

              {loading && (
                <div className="flex items-center gap-3">
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-cyan-50 text-cyan-700">
                    <Sparkles className="h-4 w-4" />
                  </span>
                  <div className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-4 py-3 text-sm font-bold text-slate-600">
                    <Loader2 className="h-4 w-4 animate-spin text-cyan-700" />
                    Updating learner profile
                  </div>
                </div>
              )}

              {!isComplete && messages.length <= 3 && (
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <p className="text-xs font-black uppercase tracking-wide text-slate-500">Quick starts</p>
                  <div className="mt-3 flex flex-wrap gap-2">
                    {quickPrompts.map((prompt) => (
                      <button
                        type="button"
                        key={prompt}
                        onClick={() => handleSend(prompt)}
                        className="rounded-md border border-slate-200 bg-white px-3 py-2 text-xs font-bold text-slate-700 shadow-sm transition hover:border-cyan-300 hover:text-cyan-800"
                      >
                        {prompt}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {isComplete && (
                <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-5 text-center">
                  <CheckCircle2 className="mx-auto h-9 w-9 text-emerald-700" />
                  <h3 className="mt-3 text-lg font-black text-slate-950">Profile Ready</h3>
                  <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-slate-600">
                    Aether has enough context to generate your personalized roadmap.
                  </p>
                  <button
                    type="button"
                    onClick={() => onComplete(currentProfile)}
                    className="mt-5 inline-flex items-center justify-center gap-2 rounded-md bg-slate-950 px-5 py-3 text-sm font-black text-white shadow-sm transition hover:bg-slate-800"
                  >
                    Generate Learning Path
                    <ArrowRight className="h-4 w-4" />
                  </button>
                </div>
              )}

              {errorMessage && (
                <div className="rounded-lg border border-rose-200 bg-rose-50 p-3 text-center text-sm font-bold text-rose-700">
                  {errorMessage}
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>
          </div>

          <form
            onSubmit={(event) => {
              event.preventDefault();
              handleSend();
            }}
            className="border-t border-slate-200 p-4"
          >
            <div className="flex items-center gap-2">
              <input
                ref={inputRef}
                type="text"
                value={input}
                onChange={(event) => setInput(event.target.value)}
                disabled={loading}
                placeholder="Describe your target role, skills, weekly time, or learning style"
                className="min-w-0 flex-1 rounded-md border border-slate-300 bg-white px-4 py-3 text-sm font-medium text-slate-900 shadow-inner outline-none transition placeholder:text-slate-400 focus:border-cyan-500 focus:ring-2 focus:ring-cyan-100"
              />
              <button
                type="submit"
                disabled={!input.trim() || loading}
                className="inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-md bg-cyan-600 text-white shadow-sm transition hover:bg-cyan-700 disabled:cursor-not-allowed disabled:bg-slate-300"
                title="Send message"
              >
                <Send className="h-4 w-4" />
              </button>
            </div>
          </form>
        </section>
      </div>
    </main>
  );
}
