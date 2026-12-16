from typing import Literal
import httpx
from app.core.config import settings

LLMProvider = Literal["openai", "gemini"]

SYSTEM_PROMPT = (
    "You are an EU AI Act and GDPR governance advisor helping an organization implement "
    "practical internal AI governance controls. Provide concise, actionable, plain-language "
    "implementation steps and concrete evidence examples tailored to the organization's context. "
    "Do not give formal legal advice; frame outputs as a practical working draft for human review."
)


def build_governance_prompt(context: dict) -> str:
    findings_lines = context.get("findings") or ["None recorded yet"]
    evidence_list = context.get("illustrative_evidence") or ["Policy or operational record"]

    return (
        f"Organization: {context.get('organization_name')} (Country: {context.get('country_code')})\n"
        f"AI System: {context.get('system_name')} (Provider/Vendor: {context.get('vendor_name') or 'Not specified'})\n"
        f"Department: {context.get('department') or 'Not specified'} | "
        f"Role: {context.get('provider_role')} | Status: {context.get('lifecycle_status')}\n"
        f"Intended Purpose: {context.get('intended_purpose')}\n"
        f"Data & Interaction Profile: Personal data={context.get('personal_data_involved')}, "
        f"Special-category data={context.get('special_category_data_involved')}, "
        f"Affects individuals={context.get('affects_individuals')}, "
        f"External interaction={context.get('external_interaction')}\n\n"
        f"Latest Regulatory Screening Findings:\n"
        + "\n".join(f"- {item}" for item in findings_lines)
        + "\n\n"
        f"Assigned Governance Control: {context.get('control_title')}\n"
        f"Control Objective: {context.get('control_objective')}\n"
        f"Assigned Owner: {context.get('owner_name') or context.get('suggested_owner_role')}\n"
        f"Typical Audit Evidence: {', '.join(evidence_list)}\n\n"
        "Task: Write a practical 4-to-5 step implementation action plan tailored to this specific AI system "
        "and department, followed by 2 concrete evidence items the owner should collect to mark the control complete. "
        "Keep the total response under 220 words."
    )


def _call_openai(user_prompt: str) -> tuple[str, str]:
    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is not configured in .env.")

    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.openai_api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "model": settings.openai_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.3,
    }
    response = httpx.post(url, headers=headers, json=body, timeout=30.0)
    if response.status_code >= 400:
        raise RuntimeError(f"OpenAI API error ({response.status_code}): {response.text[:300]}")

    data = response.json()
    text = data["choices"][0]["message"]["content"].strip()
    return text, settings.openai_model


def _call_gemini(user_prompt: str) -> tuple[str, str]:
    if not settings.gemini_api_key:
        raise ValueError("GEMINI_API_KEY is not configured in .env.")

    headers = {
        "x-goog-api-key": settings.gemini_api_key,
        "Content-Type": "application/json",
    }
    body = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [{"text": user_prompt}]}],
        "generationConfig": {"temperature": 0.3},
    }

    candidates = list(dict.fromkeys([settings.gemini_model, "gemini-3.5-flash-lite"]))
    last_response = None
    for model in candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        response = httpx.post(url, headers=headers, json=body, timeout=12.0)
        if response.status_code < 400:
            data = response.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            return text, model
        last_response = response
        if response.status_code not in {429, 503}:
            break

    raise RuntimeError(
        f"Gemini API error ({last_response.status_code}): {last_response.text[:300]}"
    )

def generate_control_action_plan(provider: LLMProvider, context: dict) -> dict[str, str]:
    prompt = build_governance_prompt(context)
    if provider == "openai":
        draft_text, model_used = _call_openai(prompt)
    elif provider == "gemini":
        draft_text, model_used = _call_gemini(prompt)
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")

    return {
        "provider": provider,
        "model": model_used,
        "draft_plan": draft_text,
    }

DOCUMENT_TEMPLATES: dict[str, str] = {
    "ai_usage_policy": (
        "Internal AI Acceptable Use Policy — covering scope, approved use cases, "
        "prohibited data inputs (personal and special-category data), human oversight rules, "
        "incident escalation, and staff sign-off."
    ),
    "transparency_notice": (
        "External AI Transparency Notice (EU AI Act Article 50) — clear user-facing disclosure "
        "explaining when users interact with AI or AI-generated content, limitations, and human contact point."
    ),
    "role_scope_memo": (
        "EU AI Act Scope & Operator Role Assessment Memo (Articles 2, 3, and 25) — documenting "
        "why the organization is classified as deployer/provider, intended purpose boundaries, and escalation triggers."
    ),
    "ai_literacy_plan": (
        "Role-Based AI Literacy Programme Plan (EU AI Act Article 4) — defining target staff groups, "
        "required competencies, training modules, delivery format, and attendance evidence."
    ),
    "custom": "Custom Internal Governance Document based on the user's specific instructions.",
}


def build_document_prompt(context: dict, document_type: str, custom_instructions: str | None = None) -> str:
    findings_lines = context.get("findings") or ["None recorded yet"]
    controls_lines = context.get("assigned_controls") or ["None assigned yet"]
    template_desc = DOCUMENT_TEMPLATES.get(document_type, DOCUMENT_TEMPLATES["custom"])
    extra = custom_instructions.strip() if custom_instructions else "None"

    return (
        f"Organization: {context.get('organization_name')} (Country: {context.get('country_code')})\n"
        f"AI System: {context.get('system_name')} (Vendor: {context.get('vendor_name') or 'Not specified'})\n"
        f"Department: {context.get('department') or 'Not specified'} | "
        f"Role: {context.get('provider_role')} | Status: {context.get('lifecycle_status')}\n"
        f"Intended Purpose: {context.get('intended_purpose')}\n"
        f"Data & Interaction Profile: Personal data={context.get('personal_data_involved')}, "
        f"Special-category data={context.get('special_category_data_involved')}, "
        f"Affects individuals={context.get('affects_individuals')}, "
        f"External interaction={context.get('external_interaction')}\n\n"
        f"Latest Regulatory Screening Findings:\n"
        + "\n".join(f"- {item}" for item in findings_lines)
        + "\n\n"
        f"Assigned Governance Controls:\n"
        + "\n".join(f"- {item}" for item in controls_lines)
        + "\n\n"
        f"Requested Document Type: {template_desc}\n"
        f"Additional Organization Instructions: {extra}\n\n"
        "Task: Draft a structured, practical, ready-to-edit Markdown document tailored to this organization "
        "and AI system. Start with a clear header block (Document Title, Organization, AI System, Owner, Version 0.1 Draft, "
        "and a prominent disclaimer that this is a working draft for qualified human/legal review, not formal legal advice). "
        "Use clear headings, bullet points, and bracketed placeholders like [Insert Date] where organization-specific sign-off is needed. "
        "Keep it focused and practical (around 400–600 words)."
    )


def generate_governance_document(
    provider: LLMProvider,
    context: dict,
    document_type: str,
    custom_instructions: str | None = None,
) -> dict[str, str]:
    prompt = build_document_prompt(context, document_type, custom_instructions)
    if provider == "openai":
        draft_text, model_used = _call_openai(prompt)
    elif provider == "gemini":
        draft_text, model_used = _call_gemini(prompt)
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")

    return {
        "provider": provider,
        "model": model_used,
        "document_type": document_type,
        "draft_document": draft_text,
    }