import type { ChatApiResponse, JourneyData, OnboardingProfile } from '../types/aether';

const API_BASE_URL = import.meta.env.VITE_API_URL || (import.meta.env.DEV ? 'http://localhost:8000' : '');

export async function getApiHealth(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE_URL}/health`);
    return response.ok;
  } catch {
    return false;
  }
}

export async function sendOnboardingMessage(
  sessionId: string,
  message: string
): Promise<ChatApiResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/onboarding/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      session_id: sessionId,
      message: message.trim(),
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to communicate with Aether.');
  }

  return response.json();
}

export async function generateJourney(
  userId: string,
  onboardingProfile: OnboardingProfile
): Promise<JourneyData> {
  const response = await fetch(`${API_BASE_URL}/api/v1/journey/generate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      user_id: userId,
      onboarding_profile: onboardingProfile,
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to generate learning journey.');
  }

  return response.json();
}
