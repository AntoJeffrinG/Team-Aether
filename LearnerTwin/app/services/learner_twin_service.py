from __future__ import annotations

from typing import List, Optional
from sqlalchemy.orm import Session

from LearnerTwin.app.models.learner_twin import LearnerSkillModel, LearnerTwinModel
from LearnerTwin.app.schemas.learner_twin import (
    LearnerTwinPatchRequest,
    LearnerTwinResponse,
    LearnerTwinState,
    NormalizedSkill,
    OnboardingProfileInput,
)


class LearnerTwinService:

    @staticmethod
    def calculate_completeness(
        goal: Optional[dict],
        experience: Optional[dict],
        skills_count: int,
        preferences: Optional[dict],
        constraints: Optional[dict],
    ) -> float:
        """
        Check whether these 5 areas are present:
        - Goal (title/domain)
        - Experience (level/years)
        - Skills (at least 1)
        - Learning preferences (learning_style)
        - Weekly availability (weekly_hours)
        """
        score = 0.0

        if goal and (goal.get("title") or goal.get("domain")):
            score += 0.2

        if experience and (experience.get("level") or experience.get("years") is not None):
            score += 0.2

        if skills_count > 0:
            score += 0.2

        if preferences and preferences.get("learning_style"):
            score += 0.2

        if constraints and constraints.get("weekly_hours") is not None:
            score += 0.2

        return round(score, 2)

    @classmethod
    def create_or_replace_twin(
        cls, db: Session, onboarding_data: OnboardingProfileInput
    ) -> LearnerTwinResponse:
        learner_id = onboarding_data.user_id

        # Normalize skills: level -> mastery, default confidence 0.75 for self_reported
        normalized_skills: List[NormalizedSkill] = []
        for name, skill_info in onboarding_data.skills.items():
            conf = 0.75 if skill_info.source == "self_reported" else 0.8
            normalized_skills.append(
                NormalizedSkill(
                    name=name,
                    mastery=skill_info.level,
                    confidence=conf,
                    source=skill_info.source,
                )
            )

        goal_dict = onboarding_data.goal.model_dump(exclude_none=True) if onboarding_data.goal else None
        exp_dict = onboarding_data.experience.model_dump(exclude_none=True) if onboarding_data.experience else None
        pref_dict = onboarding_data.preferences.model_dump(exclude_none=True) if onboarding_data.preferences else None
        const_dict = onboarding_data.constraints.model_dump(exclude_none=True) if onboarding_data.constraints else None

        completeness = cls.calculate_completeness(
            goal=goal_dict,
            experience=exp_dict,
            skills_count=len(normalized_skills),
            preferences=pref_dict,
            constraints=const_dict,
        )

        # Safe upsert for twin model to handle concurrent requests
        try:
            twin = db.query(LearnerTwinModel).filter(LearnerTwinModel.learner_id == learner_id).first()
            if not twin:
                twin = LearnerTwinModel(
                    learner_id=learner_id,
                    goal=goal_dict,
                    experience=exp_dict,
                    preferences=pref_dict,
                    constraints=const_dict,
                    profile_completeness=completeness,
                )
                db.add(twin)
            else:
                twin.goal = goal_dict
                twin.experience = exp_dict
                twin.preferences = pref_dict
                twin.constraints = const_dict
                twin.profile_completeness = completeness
            db.flush()
        except Exception:
            db.rollback()
            twin = db.query(LearnerTwinModel).filter(LearnerTwinModel.learner_id == learner_id).first()
            if twin:
                twin.goal = goal_dict
                twin.experience = exp_dict
                twin.preferences = pref_dict
                twin.constraints = const_dict
                twin.profile_completeness = completeness
                db.flush()

        # Update skills without creating duplicates
        for n_skill in normalized_skills:
            try:
                skill_record = (
                    db.query(LearnerSkillModel)
                    .filter(
                        LearnerSkillModel.learner_id == learner_id,
                        LearnerSkillModel.skill_name == n_skill.name,
                    )
                    .first()
                )
                if skill_record:
                    skill_record.mastery = n_skill.mastery
                    skill_record.confidence = n_skill.confidence
                    skill_record.source = n_skill.source
                else:
                    db.add(
                        LearnerSkillModel(
                            learner_id=learner_id,
                            skill_name=n_skill.name,
                            mastery=n_skill.mastery,
                            confidence=n_skill.confidence,
                            source=n_skill.source,
                        )
                    )
                db.flush()
            except Exception:
                pass

        db.commit()
        if twin:
            try:
                db.refresh(twin)
            except Exception:
                pass

        return cls.get_twin(db, learner_id)

    @classmethod
    def get_twin(cls, db: Session, learner_id: str) -> Optional[LearnerTwinResponse]:
        twin = db.query(LearnerTwinModel).filter(LearnerTwinModel.learner_id == learner_id).first()
        if not twin:
            return None

        skills_records = (
            db.query(LearnerSkillModel)
            .filter(LearnerSkillModel.learner_id == learner_id)
            .all()
        )

        skills = [
            NormalizedSkill(
                name=s.skill_name,
                mastery=s.mastery,
                confidence=s.confidence,
                source=s.source,
            )
            for s in skills_records
        ]

        return LearnerTwinResponse(
            learner_id=twin.learner_id,
            goal=twin.goal,
            experience=twin.experience,
            skills=skills,
            preferences=twin.preferences,
            constraints=twin.constraints,
            state=LearnerTwinState(profile_completeness=twin.profile_completeness),
        )

    @classmethod
    def patch_twin(
        cls, db: Session, learner_id: str, patch_data: LearnerTwinPatchRequest
    ) -> Optional[LearnerTwinResponse]:
        twin = db.query(LearnerTwinModel).filter(LearnerTwinModel.learner_id == learner_id).first()
        if not twin:
            return None

        if patch_data.goal is not None:
            twin.goal = patch_data.goal.model_dump(exclude_none=True)

        if patch_data.experience is not None:
            twin.experience = patch_data.experience.model_dump(exclude_none=True)

        if patch_data.preferences is not None:
            twin.preferences = patch_data.preferences.model_dump(exclude_none=True)

        if patch_data.constraints is not None:
            twin.constraints = patch_data.constraints.model_dump(exclude_none=True)

        if patch_data.skills is not None:
            for n_skill in patch_data.skills:
                skill_record = (
                    db.query(LearnerSkillModel)
                    .filter(
                        LearnerSkillModel.learner_id == learner_id,
                        LearnerSkillModel.skill_name == n_skill.name,
                    )
                    .first()
                )
                if skill_record:
                    skill_record.mastery = n_skill.mastery
                    skill_record.confidence = n_skill.confidence
                    skill_record.source = n_skill.source
                else:
                    db.add(
                        LearnerSkillModel(
                            learner_id=learner_id,
                            skill_name=n_skill.name,
                            mastery=n_skill.mastery,
                            confidence=n_skill.confidence,
                            source=n_skill.source,
                        )
                    )

        db.flush()

        # Recalculate completeness
        all_skills = db.query(LearnerSkillModel).filter(LearnerSkillModel.learner_id == learner_id).count()
        twin.profile_completeness = cls.calculate_completeness(
            goal=twin.goal,
            experience=twin.experience,
            skills_count=all_skills,
            preferences=twin.preferences,
            constraints=twin.constraints,
        )

        db.commit()
        db.refresh(twin)

        return cls.get_twin(db, learner_id)
