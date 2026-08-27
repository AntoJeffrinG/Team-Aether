from app.schemas.evidence import EvidenceType


EVIDENCE_RELIABILITY = {

    EvidenceType.SELF_REPORT: 0.30,

    EvidenceType.DIAGNOSTIC: 0.75,

    EvidenceType.ASSESSMENT: 0.85,

    EvidenceType.PRACTICE: 0.70,

    EvidenceType.PROJECT: 0.90,

    EvidenceType.COURSE_COMPLETION: 0.50,

    EvidenceType.CERTIFICATION: 0.95,

    EvidenceType.BEHAVIOR: 0.65,

    EvidenceType.FEEDBACK: 0.70,
}