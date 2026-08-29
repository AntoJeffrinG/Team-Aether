import React, { useState, useEffect, useRef } from 'react';
import { Send, Compass, ArrowRight, CheckCircle2, User, Loader2 } from 'lucide-react';
import type { ChatMessage, OnboardingProfile } from '../types/aether';
import { sendOnboardingMessage } from '../services/api';

interface ChatProps {
  sessionId: string;
  onComplete: (profile: OnboardingProfile) => void;
}

export const Chat: React.FC<ChatProps> = ({ sessionId, onComplete }) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(15);
  const [isComplete, setIsComplete] = useState(false);
  const [currentProfile, setCurrentProfile] = useState<OnboardingProfile>({ skills: {} });
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  // Initial greeting from Aether on mount
  useEffect(() => {
    setMessages([
      {
        id: 'init',
        sender: 'aether',
        text: "Hey! I'm Aether, your adaptive learning mentor. What role or career goal are you hoping to achieve?",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      },
    ]);
    setProgress(15);
  }, [sessionId]);

  const handleSend = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!input.trim() || loading) return;

    const userText = input.trim();
    setInput('');
    setErrorMessage(null);

    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      sender: 'user',
      text: userText,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const res = await sendOnboardingMessage(sessionId, userText);
      const aetherMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        sender: 'aether',
        text: res.message,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      setMessages((prev) => [...prev, aetherMsg]);
      setProgress(res.completion_percentage);
      if (res.profile) setCurrentProfile(res.profile);

      if (res.onboarding_complete) {
        setIsComplete(true);
      }
    } catch (err: any) {
      setErrorMessage(err.message || 'Error communicating with Aether.');
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  return (
    <div className="min-h-screen flex flex-col justify-between bg-[#080c14] text-slate-100">
      {/* Top Navigation Bar & Progress Indicator */}
      <header className="sticky top-0 z-20 glass-panel border-b border-slate-800/80 px-6 py-4">
        <div className="max-w-4xl mx-auto flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-cyan-500 to-indigo-600 flex items-center justify-center shadow-md shadow-cyan-500/20">
              <Compass className="w-4 h-4 text-white" />
            </div>
            <div>
              <span className="font-bold text-sm tracking-wider text-white uppercase">AETHER ONBOARDING</span>
              <p className="text-xs text-slate-400">Conversational discovery session</p>
            </div>
          </div>

          {/* Progress Tracker */}
          <div className="flex items-center gap-3 min-w-[220px]">
            <div className="flex-1">
              <div className="flex justify-between text-xs mb-1">
                <span className="text-slate-400">Understanding you...</span>
                <span className="text-cyan-400 font-semibold">{progress}%</span>
              </div>
              <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-cyan-500 to-indigo-500 transition-all duration-500 ease-out rounded-full"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Chat Scroll Container */}
      <main className="flex-1 max-w-3xl w-full mx-auto px-4 py-8 flex flex-col justify-between overflow-y-auto">
        <div className="space-y-6">
          {messages.map((msg) => {
            const isAether = msg.sender === 'aether';
            return (
              <div
                key={msg.id}
                className={`flex gap-3 items-start ${isAether ? 'justify-start' : 'justify-end'}`}
              >
                {isAether && (
                  <div className="w-8 h-8 rounded-full bg-cyan-950 border border-cyan-500/40 flex items-center justify-center shrink-0 mt-0.5 shadow-sm">
                    <Compass className="w-4 h-4 text-cyan-400" />
                  </div>
                )}

                <div
                  className={`max-w-[85%] sm:max-w-[75%] rounded-2xl px-5 py-3.5 text-sm leading-relaxed shadow-sm ${
                    isAether
                      ? 'glass-card border border-slate-800 text-slate-200'
                      : 'bg-gradient-to-r from-indigo-600 to-cyan-600 text-white rounded-br-none shadow-indigo-500/10'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.text}</p>
                  <span className={`block text-[10px] mt-1.5 ${isAether ? 'text-slate-500' : 'text-cyan-100/70'}`}>
                    {msg.timestamp}
                  </span>
                </div>

                {!isAether && (
                  <div className="w-8 h-8 rounded-full bg-indigo-950 border border-indigo-500/40 flex items-center justify-center shrink-0 mt-0.5 shadow-sm">
                    <User className="w-4 h-4 text-indigo-300" />
                  </div>
                )}
              </div>
            );
          })}

          {loading && (
            <div className="flex gap-3 items-start justify-start">
              <div className="w-8 h-8 rounded-full bg-cyan-950 border border-cyan-500/40 flex items-center justify-center shrink-0 mt-0.5">
                <Compass className="w-4 h-4 text-cyan-400 animate-spin" />
              </div>
              <div className="glass-card border border-slate-800 rounded-2xl px-4 py-3 text-sm text-slate-400 flex items-center gap-2">
                <Loader2 className="w-4 h-4 animate-spin text-cyan-400" />
                <span>Aether is thinking...</span>
              </div>
            </div>
          )}

          {/* Completion Card */}
          {isComplete && (
            <div className="p-6 rounded-2xl glass-panel border border-cyan-500/40 bg-gradient-to-b from-cyan-950/30 to-slate-900/60 shadow-xl shadow-cyan-500/5 my-6 text-center animate-fade-in">
              <div className="w-12 h-12 mx-auto rounded-full bg-cyan-500/20 border border-cyan-400/40 flex items-center justify-center text-cyan-400 mb-3">
                <CheckCircle2 className="w-6 h-6" />
              </div>
              <h3 className="text-lg font-bold text-white mb-1">
                Got it. I have a complete picture of where you are and where you want to go.
              </h3>
              <p className="text-slate-400 text-sm mb-6 max-w-md mx-auto">
                Your profile is ready. Aether will now map your skill gaps and sequence your personalized route.
              </p>
              <button
                onClick={() => onComplete(currentProfile)}
                className="group inline-flex items-center gap-2 px-8 py-3.5 bg-gradient-to-r from-cyan-500 to-indigo-600 text-white font-semibold rounded-xl shadow-lg shadow-cyan-500/25 hover:shadow-cyan-500/40 hover:scale-[1.02] transition-all cursor-pointer"
              >
                <span>Build My Path</span>
                <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-1" />
              </button>
            </div>
          )}

          {errorMessage && (
            <div className="p-3 bg-red-950/40 border border-red-800/60 text-red-300 rounded-xl text-xs text-center">
              {errorMessage}
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </main>

      {/* Message Input Bar */}
      <footer className="sticky bottom-0 z-20 glass-panel border-t border-slate-800/80 p-4">
        <form onSubmit={handleSend} className="max-w-3xl mx-auto relative flex items-center gap-2">
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading}
            placeholder="Reply to Aether or ask a question..."
            className="w-full bg-slate-900/90 border border-slate-700/70 rounded-xl px-4 py-3.5 pr-14 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500/80 focus:ring-1 focus:ring-cyan-500/50 transition-all shadow-inner"
          />
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="absolute right-2 top-1/2 -translate-y-1/2 p-2 bg-gradient-to-r from-cyan-500 to-indigo-600 text-white rounded-lg hover:opacity-90 disabled:opacity-30 disabled:cursor-not-allowed transition-all shadow-md cursor-pointer"
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
      </footer>
    </div>
  );
};
