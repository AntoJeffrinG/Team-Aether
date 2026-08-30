from __future__ import annotations

import math
from typing import Dict, List, Optional, Set

from PathPlanner.app.data.skill_dependencies import GOAL_SKILL_CATALOG, SKILL_PREREQUISITES, SKILL_REASONS, SKILL_RESOURCES
from PathPlanner.app.schemas.path_planner import (
    GoalInputObject,
    GoalSkillsResponse,
    LearningPath,
    LearningResource,
    Milestone,
    PathPlannerRequest,
    PathPlannerResponse,
    SkillGapInput,
    SkillPrerequisiteInfo,
)


class PathPlannerService:

    @staticmethod
    def extract_goal_title(goal_input: GoalInputObject | str) -> str:
        if isinstance(goal_input, GoalInputObject):
            return goal_input.title or goal_input.domain or "AI Engineer"
        return str(goal_input).strip()

    @staticmethod
    def estimate_duration(gap: float, weekly_hours: Optional[float]) -> Optional[int]:
        """
        Estimate duration in weeks based on skill gap size and weekly availability.
        - small gap (<0.3): ~1-2 weeks
        - medium gap (0.3 - 0.7): ~2-3 weeks
        - large gap (>0.7): ~3-5 weeks
        Scaled proportionally with weekly_hours (baseline ~6 hrs/week).
        """
        if weekly_hours is None or weekly_hours <= 0:
            return None

        # Baseline study hours required for gap
        # 1.0 gap ~ 24 study hours
        baseline_study_hours = max(6.0, gap * 24.0)
        weeks = math.ceil(baseline_study_hours / weekly_hours)
        return max(1, weeks)

    @classmethod
    def generate_path(cls, request: PathPlannerRequest) -> PathPlannerResponse:
        goal_title = cls.extract_goal_title(request.goal)
        path_id = f"PATH-{request.learner_id}-001"

        # 1. Mastered skills lookup set (case-insensitive lookup helper)
        mastered_set: Set[str] = set()
        for m in request.mastered_skills:
            if m.mastery >= m.required or m.mastery >= 0.8:
                mastered_set.add(m.skill.strip().lower())

        # 2. Map of skills to learn from skill_gaps
        skills_to_plan: Dict[str, SkillGapInput] = {
            g.skill.strip(): g for g in request.skill_gaps
        }

        # 3. Check for implicitly required prerequisite skills that are missing
        # (e.g. if RAG is requested, ensure Embeddings is present if not mastered)
        implicit_additions: Dict[str, SkillGapInput] = {}
        for skill_name in list(skills_to_plan.keys()):
            for prereq in SKILL_PREREQUISITES.get(skill_name, []):
                prereq_lower = prereq.strip().lower()
                if (
                    prereq_lower not in mastered_set
                    and prereq not in skills_to_plan
                    and prereq not in implicit_additions
                ):
                    # Add missing prerequisite milestone with inferred default values
                    implicit_additions[prereq] = SkillGapInput(
                        skill=prereq,
                        current_mastery=0.0,
                        required_mastery=0.70,
                        gap=0.70,
                        importance=0.80,
                        priority=0.56,
                    )
        skills_to_plan.update(implicit_additions)

        # 4. Build active dependency relationships (only unmastered dependencies count)
        dependencies: Dict[str, Set[str]] = {}
        for skill_name in skills_to_plan.keys():
            raw_prereqs = SKILL_PREREQUISITES.get(skill_name, [])
            active_prereqs = {
                p for p in raw_prereqs
                if p.strip().lower() not in mastered_set and p in skills_to_plan
            }
            dependencies[skill_name] = active_prereqs

        # 5. Priority-aware Topological Sort
        ordered_milestones: List[Milestone] = []
        completed_on_path: Set[str] = set()
        remaining_skills = dict(skills_to_plan)

        while remaining_skills:
            # Find all candidates whose active prerequisites are satisfied
            ready_candidates = [
                name for name, prereqs in dependencies.items()
                if name in remaining_skills and prereqs.issubset(completed_on_path)
            ]

            if not ready_candidates:
                # Cycle fallback or circular dependency: pick highest priority remaining
                ready_candidates = list(remaining_skills.keys())

            # Pick the candidate with the highest priority (tie-break: largest gap)
            best_skill = max(
                ready_candidates,
                key=lambda s: (
                    remaining_skills[s].priority,
                    remaining_skills[s].gap,
                    remaining_skills[s].importance,
                ),
            )

            skill_data = remaining_skills.pop(best_skill)
            completed_on_path.add(best_skill)

            # Collect unmastered prerequisites for this milestone output
            milestone_prereqs = [
                p for p in SKILL_PREREQUISITES.get(best_skill, [])
                if p.strip().lower() not in mastered_set and p in skills_to_plan
            ]

            reason = SKILL_REASONS.get(
                best_skill,
                f"Essential milestone for advancing toward {goal_title} competency.",
            )

            estimated_weeks = cls.estimate_duration(
                gap=skill_data.gap,
                weekly_hours=request.weekly_hours,
            )

            raw_resources = SKILL_RESOURCES.get(best_skill, [
                {"title": f"Mastering {best_skill} Comprehensive Guide", "type": "documentation", "url": "https://docs.python.org", "duration": "4 hrs"},
                {"title": f"Hands-on {best_skill} Project", "type": "project", "url": "https://github.com", "duration": "6 hrs"},
            ])
            milestone_resources = [LearningResource(**r) for r in raw_resources]

            ordered_milestones.append(
                Milestone(
                    step=len(ordered_milestones) + 1,
                    skill=best_skill,
                    reason=reason,
                    current_mastery=skill_data.current_mastery,
                    target_mastery=skill_data.required_mastery,
                    gap=skill_data.gap,
                    priority=skill_data.priority,
                    prerequisites=milestone_prereqs,
                    estimated_weeks=estimated_weeks,
                    resources=milestone_resources,
                )
            )

        total_weeks = (
            sum(m.estimated_weeks for m in ordered_milestones if m.estimated_weeks is not None)
            if request.weekly_hours is not None
            else None
        )

        return PathPlannerResponse(
            learner_id=request.learner_id,
            goal=goal_title,
            path=LearningPath(
                path_id=path_id,
                milestones=ordered_milestones,
            ),
            total_estimated_weeks=total_weeks,
        )

    @classmethod
    def get_goal_skills(cls, goal_name: str) -> GoalSkillsResponse:
        goal_key = goal_name.strip().lower()
        # Find matching key in catalog
        catalog_skills = GOAL_SKILL_CATALOG.get(goal_key)
        if not catalog_skills:
            for k, skills in GOAL_SKILL_CATALOG.items():
                if k in goal_key or goal_key in k:
                    catalog_skills = skills
                    break
            if not catalog_skills:
                catalog_skills = GOAL_SKILL_CATALOG["ai engineer"]

        skill_info_list = [
            SkillPrerequisiteInfo(
                skill=s,
                prerequisites=SKILL_PREREQUISITES.get(s, []),
            )
            for s in catalog_skills
        ]

        return GoalSkillsResponse(
            goal=goal_name.strip(),
            skills=skill_info_list,
        )
