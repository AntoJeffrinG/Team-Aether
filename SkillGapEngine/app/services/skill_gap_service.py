from __future__ import annotations

from typing import Dict, List
from SkillGapEngine.app.data.skill_requirements import GOAL_ALIASES, ROLE_SKILL_REQUIREMENTS, SKILL_ALIASES
from SkillGapEngine.app.schemas.skill_gap import (
    GoalInput,
    MasteredSkill,
    SkillGap,
    SkillGapAnalysisRequest,
    SkillGapAnalysisResponse,
)


class SkillGapService:

    @staticmethod
    def normalize_skill_name(raw_name: str) -> str:
        """Normalize skill names: trim, lower, apply aliases."""
        cleaned = raw_name.strip().lower()
        return SKILL_ALIASES.get(cleaned, raw_name.strip())

    @staticmethod
    def normalize_goal_title(goal_input: GoalInput | str) -> str:
        """Extract goal title string and normalize."""
        if isinstance(goal_input, GoalInput):
            title = goal_input.title or goal_input.domain or "AI Engineer"
        else:
            title = str(goal_input)

        cleaned = title.strip().lower()
        normalized_key = GOAL_ALIASES.get(cleaned, cleaned)
        return normalized_key, title.strip()

    @classmethod
    def analyze_skill_gap(cls, request: SkillGapAnalysisRequest) -> SkillGapAnalysisResponse:
        goal_key, display_goal = cls.normalize_goal_title(request.goal)

        # Retrieve requirements for goal, fallback to 'ai engineer' if not directly matched
        required_specs = ROLE_SKILL_REQUIREMENTS.get(goal_key)
        if not required_specs:
            # Fallback search by prefix or default to AI Engineer
            for k, specs in ROLE_SKILL_REQUIREMENTS.items():
                if k in goal_key or goal_key in k:
                    required_specs = specs
                    break
            if not required_specs:
                required_specs = ROLE_SKILL_REQUIREMENTS["ai engineer"]

        # Map learner's skills to normalized skill name -> mastery
        learner_skills_map: Dict[str, float] = {}
        for s in request.skills:
            norm_name = cls.normalize_skill_name(s.name)
            # In case of duplicates in input, keep highest mastery
            current = learner_skills_map.get(norm_name, 0.0)
            learner_skills_map[norm_name] = max(current, s.mastery)

        mastered_skills: List[MasteredSkill] = []
        skill_gaps: List[SkillGap] = []
        all_gaps: List[float] = []

        for spec in required_specs:
            req_name = spec["name"]
            req_norm = cls.normalize_skill_name(req_name)
            required_mastery = spec["required_mastery"]
            importance = spec["importance"]

            current_mastery = learner_skills_map.get(req_norm, 0.0)
            raw_gap = max(0.0, required_mastery - current_mastery)
            all_gaps.append(raw_gap)

            if current_mastery >= required_mastery:
                mastered_skills.append(
                    MasteredSkill(
                        skill=req_name,
                        mastery=round(current_mastery, 2),
                        required=round(required_mastery, 2),
                    )
                )
            else:
                gap = round(raw_gap, 2)
                priority = round(gap * importance, 4)
                skill_gaps.append(
                    SkillGap(
                        skill=req_name,
                        current_mastery=round(current_mastery, 2),
                        required_mastery=round(required_mastery, 2),
                        gap=gap,
                        importance=round(importance, 2),
                        priority=priority,
                    )
                )

        # Sort skill_gaps by priority descending
        skill_gaps.sort(key=lambda item: item.priority, reverse=True)

        # Calculate overall gap score (average across all required skills for the role)
        overall_gap = round(sum(all_gaps) / len(required_specs), 2) if required_specs else 0.0

        return SkillGapAnalysisResponse(
            learner_id=request.learner_id,
            goal=display_goal,
            mastered_skills=mastered_skills,
            skill_gaps=skill_gaps,
            overall_gap=overall_gap,
        )
