import { useState } from 'react';
import type { Screen, JourneyData, OnboardingProfile } from './types/aether';
import { Landing } from './components/Landing';
import { Chat } from './components/Chat';
import { Processing } from './components/Processing';
import { JourneyResult } from './components/JourneyResult';

export function App() {
  const [screen, setScreen] = useState<Screen>('landing');
  const [userId, setUserId] = useState<string>('AETHER-DEMO');
  const [onboardingProfile, setOnboardingProfile] = useState<OnboardingProfile | null>(null);
  const [journeyData, setJourneyData] = useState<JourneyData | null>(null);

  // Generate a random temporary ID for this session flow
  const generateTempId = () => {
    const randomHex = Math.random().toString(16).substring(2, 6).toUpperCase();
    return `AETHER-${randomHex}`;
  };

  const handleStart = () => {
    const newId = generateTempId();
    setUserId(newId);
    setScreen('chat');
  };

  const handleOnboardingComplete = (profile: OnboardingProfile) => {
    setOnboardingProfile(profile);
    setScreen('processing');
  };

  const handleProcessingFinished = (data: JourneyData) => {
    setJourneyData(data);
    setScreen('result');
  };

  const handleProcessingError = (_errMsg: string) => {
    setScreen('chat');
  };

  const handleReset = () => {
    setOnboardingProfile(null);
    setJourneyData(null);
    setScreen('landing');
  };

  return (
    <div className="min-h-screen bg-[#070b12] text-slate-100 selection:bg-cyan-500/30 selection:text-cyan-200">
      {screen === 'landing' && <Landing onStart={handleStart} />}

      {screen === 'chat' && (
        <Chat
          sessionId={userId}
          onComplete={handleOnboardingComplete}
        />
      )}

      {screen === 'processing' && onboardingProfile && (
        <Processing
          userId={userId}
          onboardingProfile={onboardingProfile}
          onFinished={handleProcessingFinished}
          onError={handleProcessingError}
        />
      )}

      {screen === 'result' && journeyData && (
        <JourneyResult
          journey={journeyData}
          onReset={handleReset}
        />
      )}
    </div>
  );
}

export default App;
