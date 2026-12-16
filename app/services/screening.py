from datetime import date
from typing import Any

DATASET_AS_OF = date(2026, 12, 14)


def evaluate_simple_screening(answers: dict[str, Any]) -> dict[str, Any]:
    """Preliminary triage rules linked to the seeded regulatory catalogue.

    Returns flags, mapped requirement IDs, and questions for qualified human review.
    """
    findings = []
    purpose = (answers.get("intended_purpose") or "").lower()
    role = (answers.get("provider_role") or "unknown").lower()

    # Horizontal EU AI Act baseline for organizations acting as provider or deployer
    if role in {"provider", "deployer", "unknown"}:
        findings.append({
            "flag": "AI_ACT_SCOPE_AND_LITERACY",
            "requirement_ids": ["AIA-SCOPE-ROLE-001", "AIA-ART4-001"],
            "reason": "EU AI Act operator role verification and horizontal AI literacy duties apply to providers and deployers regardless of risk tier.",
            "next_step": "Confirm operator role (deployer/provider) and take proportionate AI literacy measures for staff using the system.",
            "legal_reference": "AI Act Articles 2, 3, 4 and 25",
        })

    # Prohibited AI practices screening (EU AI Act Article 5 — effective 2 Feb 2025)
    emotion_terms = ["emotion", "emotional", "affective state", "sentiment recognition", "facial expression"]
    if any(term in purpose for term in emotion_terms):
        findings.append({
            "flag": "POTENTIAL_PROHIBITED_EMOTION_RECOGNITION",
            "requirement_ids": ["AIA-ART5-001", "AIA-ART50-003"],
            "reason": (
                "System appears to infer or recognise emotions. EU AI Act Article 5(1)(f) prohibits AI systems "
                "used to infer emotions in the workplace or educational institutions (except strictly for medical or safety reasons). "
                "Where permitted, Article 50(3) requires informing exposed natural persons."
            ),
            "next_step": (
                "Immediately verify whether the use case occurs in a workplace, recruitment, or educational context. "
                "If so, halt deployment unless a strict medical or safety exception applies and is documented by legal counsel."
            ),
            "legal_reference": "AI Act Article 5(1)(f) and Article 50(3)",
        })

    other_art5_terms = [
        "social scoring",
        "subliminal",
        "manipulative",
        "exploit vulnerabilities",
        "untargeted scraping",
        "biometric categorisation",
        "biometric categorization",
        "predictive policing",
    ]
    if any(term in purpose for term in other_art5_terms):
        findings.append({
            "flag": "POTENTIAL_PROHIBITED_AI_PRACTICE",
            "requirement_ids": ["AIA-ART5-001"],
            "reason": "The described purpose contains indicators of a practice potentially prohibited under EU AI Act Article 5(1)(a)-(h).",
            "next_step": "Escalate immediately to Legal / AI Governance before pilot or production deployment.",
            "legal_reference": "AI Act Article 5(1)(a)-(h)",
        })

    if any(term in purpose for term in ["recruit", "candidate", "employee selection", "cv screening"]):
        findings.append({
            "flag": "POTENTIAL_ANNEX_III_EMPLOYMENT",
            "requirement_ids": ["AIA-ART6-ANNEXIII-001"],
            "reason": "The described purpose may fall within an employment-related Annex III use case.",
            "next_step": "Review exact intended purpose, Article 6(3) exclusions and current/future applicability with a qualified reviewer.",
            "legal_reference": "AI Act Article 6(2)-(3), Annex III point 4",
        })

    # Generative / synthetic media checks (effective 2 Dec 2026 under Reg. (EU) 2026/1744)
    if any(term in purpose for term in ["image", "video", "audio", "voice", "synthetic", "avatar", "media", "deepfake"]):
        findings.append({
            "flag": "AI_ACT_SYNTHETIC_CONTENT_AND_SAFECUARDS",
            "requirement_ids": ["AIA-ART5-002", "AIA-ART50-002"],
            "reason": (
                "System generates or manipulates synthetic media. Since 2 December 2026 (Reg. (EU) 2026/1744), "
                "Article 5(1)(ba)-(bb) prohibits non-consensual intimate/CSAM generation and Article 111(4) ends "
                "the Article 50(2) machine-readable marking transition period for all providers."
            ),
            "next_step": (
                "If acting as provider, verify machine-readable output marking (Art. 50(2)) and abuse safeguards (Art. 5(1a)). "
                "If acting as deployer, enforce acceptable-use rules and check Art. 50(4) disclosure duties."
            ),
            "legal_reference": "AI Act Articles 5(1)(ba)-(bb), 50(2), 50(4) and 111(4)",
        })

    if answers.get("special_category_data_involved") == "yes":
        findings.append({
            "flag": "GDPR_SPECIAL_CATEGORY_DATA",
            "requirement_ids": ["GDPR-ART9-001"],
            "reason": "Special-category personal data may be involved.",
            "next_step": "Identify Article 9(2) condition and safeguards; involve the DPO/privacy lead.",
            "legal_reference": "GDPR Article 9",
        })

    if answers.get("personal_data_involved") in {"yes", "unknown"}:
        findings.append({
            "flag": "GDPR_PERSONAL_DATA_REVIEW",
            "requirement_ids": [
                "GDPR-ART5-001",
                "GDPR-ART6-001",
                "GDPR-ART28-001",
                "GDPR-ART32-001",
            ],
            "reason": "Personal data is indicated or not yet ruled out.",
            "next_step": "Map data, purposes, roles, lawful basis, vendor access, security and retention.",
            "legal_reference": "GDPR Articles 5, 6, 24, 28 and 32 as applicable",
        })

    if answers.get("external_interaction") in {"customers", "public", "both"}:
        findings.append({
            "flag": "AI_ACT_ART50_TRANSPARENCY_SCREEN",
            "requirement_ids": ["AIA-ART50-001", "AIA-ART50-004"],
            "reason": "The system may interact with or expose content to natural persons.",
            "next_step": "Determine whether provider or deployer transparency duties under Article 50 apply to this exact system/content.",
            "legal_reference": "AI Act Article 50",
        })

    return {
        "dataset_as_of": DATASET_AS_OF.isoformat(),
        "ruleset_version": "catalog-0.3.0",
        "outcome": "REVIEW_REQUIRED" if findings else "NO_FLAG_FROM_LIMITED_RULES",
        "findings": findings,
        "limitations": [
            "Keyword matching is illustrative and incomplete.",
            "Absence of a flag does not establish non-applicability or compliance.",
            "A qualified person must review factual and legal classification.",
        ],
    }