import { useEffect, useState } from 'react';
import type { Screen, JourneyData, OnboardingProfile } from './types/aether';
import { Navbar } from './components/Navbar';
import { Landing } from './components/Landing';
import { Chat } from './components/Chat';
import { Processing } from './components/Processing';
import { JourneyResult } from './components/JourneyResult';
import { generateJourney, getApiHealth } from './services/api';

export function App() {
  const [screen, setScreen] = useState<Screen>('landing');
  const [userId, setUserId] = useState<string>('AETHER-DEMO');
  const [onboardingProfile, setOnboardingProfile] = useState<OnboardingProfile | null>(null);
  const [journeyData, setJourneyData] = useState<JourneyData | null>(null);
  const [apiOnline, setApiOnline] = useState<boolean>(false);

  useEffect(() => {
    let mounted = true;

    const refreshHealth = async () => {
      const isOnline = await getApiHealth();
      if (mounted) setApiOnline(isOnline);
    };

    refreshHealth();
    const timerId = window.setInterval(refreshHealth, 20000);

    return () => {
      mounted = false;
      window.clearInterval(timerId);
    };
  }, []);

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

  const handleReOrchestrate = async (updatedSkills: Record<string, number>) => {
    if (!onboardingProfile) return;
    
    // Format updated skills into profile
    const skillsPayload: Record<string, { level: number; source: string }> = {};
    Object.entries(updatedSkills).forEach(([sk, lvl]) => {
      skillsPayload[sk] = { level: lvl, source: 'self_reported' };
    });

    const updatedProfile: OnboardingProfile = {
      ...onboardingProfile,
      skills: skillsPayload,
    };

    setOnboardingProfile(updatedProfile);
    setScreen('processing');
    
    try {
      const newJourney = await generateJourney(userId, updatedProfile);
      setJourneyData(newJourney);
      setScreen('result');
    } catch (e) {
      console.error("Re-orchestration failed", e);
      setScreen('result');
    }
  };

  return (
    <div className="min-h-screen bg-[#f5f7fb] text-slate-950">
      <Navbar
        screen={screen}
        onGoHome={() => setScreen('landing')}
        onReset={handleReset}
        targetRole={journeyData?.goal}
        apiOnline={apiOnline}
      />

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
          onReOrchestrate={handleReOrchestrate}
        />
      )}

    </div>
  );
}

export default App;
