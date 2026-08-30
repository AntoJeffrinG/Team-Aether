export type Screen = 'landing' | 'chat' | 'processing' | 'result';

export interface ChatMessage {
  id: string;
  sender: 'aether' | 'user';
  text: string;
  timestamp: string;
}

export interface Goal {
  title?: string | null;
  domain?: string | null;
  target_level?: string | null;
}

export interface Experience {
  current_role?: string | null;
  years?: number | null;
  level?: string | null;
}

export interface SkillEntry {
  level: number;
  source: string;
}

export interface Preferences {
  learning_style?: string | null;
  preferred_content?: string[];
}

export interface Constraints {
  weekly_hours?: number | null;
  deadline?: string | null;
}

export interface OnboardingProfile {
  goal?: Goal | null;
  experience?: Experience | null;
  skills: Record<string, SkillEntry> | Array<{ name: string; level: number; source: string }>;
  preferences?: Preferences | null;
  constraints?: Constraints | null;
}

export interface ChatApiResponse {
  session_id: string;
  message: string;
  profile: OnboardingProfile;
  completion_percentage: number;
  onboarding_complete: boolean;
}

export interface NormalizedSkill {
  name: string;
  mastery: number;
  confidence: number;
  source: string;
}

export interface MasteredSkill {
  skill: string;
  mastery: number;
  required: number;
}

export interface SkillGap {
  skill: string;
  current_mastery: number;
  required_mastery: number;
  gap: number;
  importance: number;
  priority: number;
}

export type ThemeMode = 'light' | 'dark';

export interface LearningResource {
  title: string;
  type: 'documentation' | 'project' | 'video' | 'lab';
  url: string;
  duration?: string | null;
}

export interface Milestone {
  step: number;
  skill: string;
  reason: string;
  current_mastery: number;
  target_mastery: number;
  gap: number;
  priority: number;
  prerequisites: string[];
  estimated_weeks?: number | null;
  resources?: LearningResource[];
}

export interface LearningPath {
  path_id: string;
  milestones: Milestone[];
}

export interface PersonalizationSummary {
  experience: string;
  target_role: string;
  learning_style: string;
  weekly_hours: number;
}

export interface JourneyData {
  learner_id: string;
  goal: string;
  readiness_percentage: number;
  explanation: string;
  personalization_summary: PersonalizationSummary;
  skill_gap: {
    learner_id: string;
    goal: string;
    mastered_skills: MasteredSkill[];
    skill_gaps: SkillGap[];
    overall_gap: number;
  };
  path_planner: {
    learner_id: string;
    goal: string;
    path: LearningPath;
    total_estimated_weeks?: number | null;
  };
  learner_twin: {
    learner_id: string;
    goal?: Goal | null;
    experience?: Experience | null;
    skills: NormalizedSkill[];
    preferences?: Preferences | null;
    constraints?: Constraints | null;
    state: {
      profile_completeness: number;
    };
  };
}
