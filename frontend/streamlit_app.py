"""AI Systems Register screen for AI Governance Hub.

This UI calls the FastAPI backend; it does not connect to PostgreSQL directly.
Run from the repository root with:
    streamlit run frontend/streamlit_app.py
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Any

import requests
import streamlit as st

DEFAULT_API_URL = os.getenv("AIH_API_BASE_URL", "http://127.0.0.1:8000")
SYSTEM_TYPE_LABELS = {
    "generative_ai": "Generative AI / LLM",
    "ai_agent": "AI agent",
    "machine_learning": "Machine learning",
    "natural_language_processing": "Natural language processing",
    "computer_vision": "Computer vision",
    "other": "Other / unknown",
}
ROLE_LABELS = {
    "deployer": "Deployer (uses a third-party AI system)",
    "provider": "Provider (develops or places the system on the market)",
    "both": "Both provider and deployer",
    "unknown": "Not sure yet",
}
STATUS_LABELS = {
    "proposed": "Proposed",
    "pilot": "Pilot",
    "active": "Active",
    "suspended": "Suspended",
    "retired": "Retired",
}

CONTROL_STATUS_LABELS = {
    "not_started": "Not started",
    "in_progress": "In progress",
    "completed": "Completed",
    "not_applicable": "Not applicable",
}

YES_NO_UNKNOWN_LABELS = {
    "unknown": "Not sure",
    "yes": "Yes",
    "no": "No",
}
EXTERNAL_INTERACTION_LABELS = {
    "unknown": "Not sure",
    "internal": "Internal employees only",
    "customers": "Customers / clients",
    "public": "General public",
    "both": "Customers and general public",
}
DEPARTMENTS = [
    "Administration",
    "Finance",
    "HR",
    "IT",
    "Legal",
    "Marketing",
    "Operations",
    "Customer service",
    "Management",
    "Other",
]

def safe_index(options: list[str], value: str | None, fallback: int = 0) -> int:
    return options.index(value) if value in options else fallback

st.set_page_config(
    page_title="AI Systems Register | AI Governance Hub",
    page_icon="🧭",
    layout="wide",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1420px;}
      [data-testid="stMetric"] {background: #f7f8fa; border: 1px solid #e8eaee;
        padding: 14px 16px; border-radius: 12px;}
      div[data-testid="stForm"] {border: 1px solid #e8eaee; border-radius: 12px; padding: 18px;}
      .muted {color: #6b7280; font-size: 0.9rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


def api_url() -> str:
    return st.session_state.get("api_base_url", DEFAULT_API_URL).rstrip("/")


def api_get(path: str, **params: Any) -> requests.Response:
    return requests.get(f"{api_url()}{path}", params=params, timeout=8)


def api_post(path: str, payload: dict[str, Any]) -> requests.Response:
    return requests.post(f"{api_url()}{path}", json=payload, timeout=35)

def api_patch(path: str, payload: dict[str, Any]) -> requests.Response:
    return requests.patch(f"{api_url()}{path}", json=payload, timeout=8)

def show_api_error(exc: Exception) -> None:
    st.error(
        "The FastAPI backend could not be reached. Start the API first, then refresh this page. "
        f"Technical detail: {exc}"
    )


def fetch_organizations() -> list[dict[str, Any]]:
    response = api_get("/api/v1/organizations")
    response.raise_for_status()
    return response.json()


def render_first_organization_setup() -> None:
    st.info("There is no organization in the database yet. Create a demo organization to start.")
    with st.form("create_first_organization"):
        name = st.text_input("Organization name", placeholder="e.g. Demo Consulting BV")
        country_code = st.text_input("Country code", value="BE", max_chars=2)
        submitted = st.form_submit_button("Create organization", type="primary")
        if submitted:
            if len(name.strip()) < 2:
                st.error("Please enter an organization name with at least two characters.")
            else:
                try:
                    response = api_post(
                        "/api/v1/organizations",
                        {"name": name.strip(), "country_code": country_code.strip().upper()},
                    )
                    response.raise_for_status()
                    st.session_state["organization_id"] = response.json()["id"]
                    st.success("Organization created.")
                    st.rerun()
                except requests.RequestException as exc:
                    show_api_error(exc)


def render_registration_form(organization_id: str) -> None:
    with st.expander("＋ Register a new AI system", expanded=False):
        with st.form("register_ai_system", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("AI system name *", placeholder="e.g. ChatGPT Enterprise")
                vendor_name = st.text_input("Provider / vendor", placeholder="e.g. OpenAI")
                department = st.selectbox(
                    "Department",
                    ["Administration", "Finance", "HR", "IT", "Legal", "Marketing", "Operations", "Customer service", "Management", "Other"],
                )
                system_type = st.selectbox(
                    "Type of AI system",
                    options=list(SYSTEM_TYPE_LABELS),
                    format_func=lambda value: SYSTEM_TYPE_LABELS[value],
                )
            with col2:
                lifecycle_status = st.selectbox(
                    "Lifecycle status",
                    options=list(STATUS_LABELS),
                    format_func=lambda value: STATUS_LABELS[value],
                )
                provider_role = st.selectbox(
                    "Your organization's role (initial estimate)",
                    options=list(ROLE_LABELS),
                    index=0,
                    format_func=lambda value: ROLE_LABELS[value],
                )
                personal_data = st.selectbox(
                    "Does it involve personal data?", ["unknown", "yes", "no"],
                    format_func=lambda value: {"unknown": "Not sure", "yes": "Yes", "no": "No"}[value],
                )
                purpose = st.text_area(
                    "Intended purpose *",
                    placeholder="Describe what the system does and why the company uses it.",
                    height=112,
                )

            description = st.text_area(
                "Additional description (optional)",
                placeholder="Add context that may help someone understand this system.",
                height=75,
            )
            submitted = st.form_submit_button("Save AI system", type="primary")

            if submitted:
                if len(name.strip()) < 2:
                    st.error("AI system name must contain at least two characters.")
                elif len(purpose.strip()) < 10:
                    st.error("Please describe the intended purpose in at least 10 characters.")
                else:
                    payload = {
                        "organization_id": organization_id,
                        "name": name.strip(),
                        "vendor_name": vendor_name.strip() or None,
                        "intended_purpose": purpose.strip(),
                        "description": description.strip() or None,
                        "department": department,
                        "system_type": system_type,
                        "provider_role": provider_role,
                        "lifecycle_status": lifecycle_status,
                        "personal_data_involved": personal_data,
                        "special_category_data_involved": "unknown",
                        "affects_individuals": "unknown",
                        "external_interaction": "unknown",
                        "metadata": {},
                    }
                    try:
                        response = api_post("/api/v1/ai-systems", payload)
                        if response.status_code == 404:
                            st.error("The organization was not found. Select or create an organization in the sidebar.")
                        else:
                            response.raise_for_status()
                            st.success(f"{name.strip()} was added to the AI Systems Register.")
                            st.rerun()
                    except requests.RequestException as exc:
                        show_api_error(exc)


def render_edit_form(selected: dict[str, Any]) -> None:
    with st.expander("✏️ Edit selected AI system", expanded=False):
        with st.form(f"edit_ai_system_{selected['id']}"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("AI system name *", value=selected.get("name") or "")
                vendor_name = st.text_input(
                    "Provider / vendor",
                    value=selected.get("vendor_name") or "",
                    placeholder="e.g. OpenAI",
                )
                department = st.selectbox(
                    "Department",
                    options=DEPARTMENTS,
                    index=safe_index(DEPARTMENTS, selected.get("department"), fallback=len(DEPARTMENTS) - 1),
                )
                system_type_keys = list(SYSTEM_TYPE_LABELS)
                system_type = st.selectbox(
                    "Type of AI system",
                    options=system_type_keys,
                    index=safe_index(system_type_keys, selected.get("system_type"), fallback=len(system_type_keys) - 1),
                    format_func=lambda value: SYSTEM_TYPE_LABELS[value],
                )
                status_keys = list(STATUS_LABELS)
                lifecycle_status = st.selectbox(
                    "Lifecycle status",
                    options=status_keys,
                    index=safe_index(status_keys, selected.get("lifecycle_status")),
                    format_func=lambda value: STATUS_LABELS[value],
                )

            with col2:
                role_keys = list(ROLE_LABELS)
                provider_role = st.selectbox(
                    "Your organization's role",
                    options=role_keys,
                    index=safe_index(role_keys, selected.get("provider_role")),
                    format_func=lambda value: ROLE_LABELS[value],
                )
                yn_keys = list(YES_NO_UNKNOWN_LABELS)
                personal_data = st.selectbox(
                    "Does it involve personal data?",
                    options=yn_keys,
                    index=safe_index(yn_keys, selected.get("personal_data_involved")),
                    format_func=lambda value: YES_NO_UNKNOWN_LABELS[value],
                )
                special_category_data = st.selectbox(
                    "Special-category data (health, biometrics, etc.)?",
                    options=yn_keys,
                    index=safe_index(yn_keys, selected.get("special_category_data_involved")),
                    format_func=lambda value: YES_NO_UNKNOWN_LABELS[value],
                )
                affects_individuals = st.selectbox(
                    "Does it make or support decisions affecting individuals?",
                    options=yn_keys,
                    index=safe_index(yn_keys, selected.get("affects_individuals")),
                    format_func=lambda value: YES_NO_UNKNOWN_LABELS[value],
                )
                ext_keys = list(EXTERNAL_INTERACTION_LABELS)
                external_interaction = st.selectbox(
                    "Who interacts with or sees the outputs?",
                    options=ext_keys,
                    index=safe_index(ext_keys, selected.get("external_interaction")),
                    format_func=lambda value: EXTERNAL_INTERACTION_LABELS[value],
                )

            purpose = st.text_area(
                "Intended purpose *",
                value=selected.get("intended_purpose") or "",
                height=100,
            )
            description = st.text_area(
                "Additional description (optional)",
                value=selected.get("description") or "",
                height=75,
            )
            submitted = st.form_submit_button("Save changes", type="primary")

            if submitted:
                if len(name.strip()) < 2:
                    st.error("AI system name must contain at least two characters.")
                elif len(purpose.strip()) < 10:
                    st.error("Please describe the intended purpose in at least 10 characters.")
                else:
                    payload = {
                        "name": name.strip(),
                        "vendor_name": vendor_name.strip() or None,
                        "department": department,
                        "system_type": system_type,
                        "lifecycle_status": lifecycle_status,
                        "provider_role": provider_role,
                        "personal_data_involved": personal_data,
                        "special_category_data_involved": special_category_data,
                        "affects_individuals": affects_individuals,
                        "external_interaction": external_interaction,
                        "intended_purpose": purpose.strip(),
                        "description": description.strip() or None,
                    }
                    try:
                        response = api_patch(f"/api/v1/ai-systems/{selected['id']}", payload)
                        response.raise_for_status()
                        st.success(f"Updated {name.strip()}.")
                        st.rerun()
                    except requests.RequestException as exc:
                        show_api_error(exc)

def render_screening_section(selected: dict[str, Any]) -> None:
    st.divider()
    st.subheader("Preliminary Regulatory Screening (EU AI Act & GDPR)")
    st.caption(
        "Evaluates the selected system's stored register attributes against preliminary triage rules "
        "to identify potential EU AI Act and GDPR obligations requiring human review."
    )

    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        if st.button("▶ Run preliminary screening", type="primary", key=f"screen_{selected['id']}"):
            try:
                resp = api_post(f"/api/v1/ai-systems/{selected['id']}/assessments", {})
                resp.raise_for_status()
                st.success("Preliminary screening completed and saved.")
                st.rerun()
            except requests.RequestException as exc:
                show_api_error(exc)
    with col_info:
        st.caption(
            f"Current inputs → Personal data: **{selected.get('personal_data_involved', 'unknown')}** · "
            f"Special-category data: **{selected.get('special_category_data_involved', 'unknown')}** · "
            f"External interaction: **{selected.get('external_interaction', 'unknown')}**"
        )

    try:
        history_resp = api_get(f"/api/v1/ai-systems/{selected['id']}/assessments")
        history_resp.raise_for_status()
        assessments = history_resp.json()
    except requests.RequestException as exc:
        show_api_error(exc)
        return

    if not assessments:
        st.info("No screening has been run for this AI system yet. Click **Run preliminary screening** above.")
        return

    latest = assessments[0]
    findings = latest.get("findings", [])

    if latest.get("outcome") == "REVIEW_REQUIRED":
        st.warning(
            f"**Outcome: Human Review Required** ({len(findings)} potential regulatory flag(s) identified) · "
            f"Run on {format_date(latest.get('created_at'))} · Ruleset `{latest.get('ruleset_version')}`"
        )
    else:
        st.success(
            f"**Outcome: No Flag From Limited Rules** · "
            f"Run on {format_date(latest.get('created_at'))} · Ruleset `{latest.get('ruleset_version')}`"
        )

    if findings:
        for finding in findings:
            with st.container(border=True):
                st.markdown(f"**🚩 {finding.get('finding_code')}**")
                st.write(finding.get("rationale"))
                if finding.get("human_review_required"):
                    st.caption("Status: Requires qualified human review")
    else:
        st.write(
            "No rules triggered based on current register inputs. Remember: absence of a flag does not "
            "establish compliance or non-applicability."
        )

    if len(assessments) > 1:
        with st.expander(f"Previous screening runs ({len(assessments) - 1} older)", expanded=False):
            for past in assessments[1:]:
                st.write(
                    f"- **{format_date(past.get('created_at'))}** — Outcome: `{past.get('outcome')}` "
                    f"({len(past.get('findings', []))} flag(s), ruleset `{past.get('ruleset_version')}`)"
                )

def render_controls_section(selected: dict[str, Any]) -> None:
    st.divider()
    st.subheader("Governance Controls & Action Plan")
    st.caption(
        "Assign concrete governance controls to this AI system, define owners and due dates, "
        "and track implementation progress."
    )

    try:
        catalog_resp = api_get("/api/v1/controls")
        catalog_resp.raise_for_status()
        available_controls = catalog_resp.json()

        rec_resp = api_get(f"/api/v1/ai-systems/{selected['id']}/recommended-controls")
        recommended_controls = rec_resp.json() if rec_resp.status_code == 200 else []

        assigned_resp = api_get(f"/api/v1/ai-systems/{selected['id']}/controls")
        assigned_resp.raise_for_status()
        assigned_controls = assigned_resp.json()
    except requests.RequestException as exc:
        show_api_error(exc)
        return

    # Progress summary metrics
    total_ctrl = len(assigned_controls)
    not_started_ctrl = sum(c.get("status") == "not_started" for c in assigned_controls)
    in_progress_ctrl = sum(c.get("status") == "in_progress" for c in assigned_controls)
    completed_ctrl = sum(c.get("status") == "completed" for c in assigned_controls)

    m_cols = st.columns(4)
    m_cols[0].metric("Assigned controls", total_ctrl)
    m_cols[1].metric("Not started", not_started_ctrl)
    m_cols[2].metric("In progress", in_progress_ctrl)
    m_cols[3].metric("Completed", completed_ctrl)

    # Assign a new control (only show controls not yet assigned to this system)
    assigned_ids = {item["control_id"] for item in assigned_controls}
    unassigned = [c for c in available_controls if c["control_id"] not in assigned_ids]

    assigned_ids = {item["control_id"] for item in assigned_controls}
    unassigned_recommended = [
        c for c in recommended_controls if c["control_id"] not in assigned_ids
    ]

    if unassigned_recommended:
        rec_lines = [
            f"- **[{c['priority']}] {c['title']}** — *Triggered by: {', '.join(c.get('triggered_by', []))}*"
            for c in unassigned_recommended
        ]
        st.info(
            f"**⭐ {len(unassigned_recommended)} Recommended Control(s) from Preliminary Screening:**\n\n"
            + "\n".join(rec_lines)
        )

    if unassigned:
        with st.expander("＋ Assign a recommended control", expanded=(total_ctrl == 0)):
            control_map = {c["control_id"]: c for c in unassigned}
            selected_ctrl_id = st.selectbox(
                "Select control",
                options=list(control_map.keys()),
                format_func=lambda cid: f"[{control_map[cid]['priority']}] {control_map[cid]['title']}",
                key=f"pick_ctrl_{selected['id']}",
            )
            chosen_ctrl = control_map[selected_ctrl_id]
            st.info(
                f"**Objective:** {chosen_ctrl['objective']}\n\n"
                f"**Suggested owner role:** {chosen_ctrl['suggested_owner_role']}"
            )

            with st.form(f"assign_ctrl_form_{selected['id']}", clear_on_submit=True):
                c1, c2, c3 = st.columns(3)
                with c1:
                    owner_name = st.text_input("Assigned owner", placeholder="e.g. Marketing Director")
                with c2:
                    set_due = st.checkbox("Set due date", value=True)
                    due_date = st.date_input("Due date", disabled=not set_due)
                with c3:
                    ctrl_status_keys = list(CONTROL_STATUS_LABELS)
                    init_status = st.selectbox(
                        "Initial status",
                        options=ctrl_status_keys,
                        format_func=lambda v: CONTROL_STATUS_LABELS[v],
                    )
                note = st.text_area(
                    "Action plan / implementation notes (optional)",
                    placeholder="Describe concrete steps, policy link, or training plan...",
                    height=75,
                )
                if st.form_submit_button("Assign control", type="primary"):
                    payload = {
                        "control_id": selected_ctrl_id,
                        "owner_name": owner_name.strip() or None,
                        "status": init_status,
                        "due_date": due_date.isoformat() if set_due else None,
                        "implementation_note": note.strip() or None,
                    }
                    try:
                        resp = api_post(f"/api/v1/ai-systems/{selected['id']}/controls", payload)
                        resp.raise_for_status()
                        st.success(f"Assigned '{chosen_ctrl['title']}'.")
                        st.rerun()
                    except requests.RequestException as exc:
                        show_api_error(exc)

    # Display and update assigned controls
    if not assigned_controls:
        st.info("No controls assigned yet. Expand **Assign a recommended control** above to build your action plan.")
        return

    st.markdown("**Action plan items**")
    for item in assigned_controls:
        status_label = CONTROL_STATUS_LABELS.get(item.get("status"), item.get("status"))
        owner_display = item.get("owner_name") or "Unassigned"
        due_display = format_date(item.get("due_date"))
        header = (
            f"[{item.get('priority', 'P2')}] {item.get('control_title')} — "
            f"**{status_label}** · Owner: {owner_display} · Due: {due_display}"
        )
        with st.expander(header, expanded=False):
            st.write(f"**Objective:** {item.get('control_objective')}")

            # --- AI Governance Copilot ---
            draft_state_key = f"ai_draft_{item['id']}"
            ai_col1, ai_col2 = st.columns([1, 2])
            with ai_col1:
                chosen_provider = st.selectbox(
                    "AI Copilot model",
                    options=["gemini", "openai"],
                    format_func=lambda p: "Google Gemini" if p == "gemini" else "OpenAI ChatGPT",
                    key=f"provider_{item['id']}",
                )
            with ai_col2:
                st.write("")
                st.write("")
                if st.button("✨ Generate tailored action plan", key=f"gen_btn_{item['id']}"):
                    with st.spinner("Generating tailored implementation steps..."):
                        try:
                            draft_resp = api_post(
                                f"/api/v1/ai-systems/{selected['id']}/controls/{item['id']}/draft-plan",
                                {"provider": chosen_provider},
                            )
                            if draft_resp.status_code >= 400:
                                detail = draft_resp.json().get("detail", draft_resp.text)
                                st.error(f"Copilot error: {detail}")
                            else:
                                st.session_state[draft_state_key] = draft_resp.json()
                        except requests.RequestException as exc:
                            show_api_error(exc)

            if draft_state_key in st.session_state:
                draft_data = st.session_state[draft_state_key]
                st.info(
                    f"**AI Draft ({draft_data['provider'].upper()} · `{draft_data['model']}`)** — "
                    "Review before saving:\n\n" + draft_data["draft_plan"]
                )
                if st.button("📥 Copy draft into notes & save", key=f"apply_draft_{item['id']}"):
                    existing_note = (item.get("implementation_note") or "").strip()
                    combined_note = (
                        f"{existing_note}\n\n{draft_data['draft_plan']}"
                        if existing_note
                        else draft_data["draft_plan"]
                    )
                    try:
                        save_resp = api_patch(
                            f"/api/v1/ai-systems/{selected['id']}/controls/{item['id']}",
                            {"implementation_note": combined_note},
                        )
                        save_resp.raise_for_status()
                        del st.session_state[draft_state_key]
                        st.success("Draft saved to implementation notes!")
                        st.rerun()
                    except requests.RequestException as exc:
                        show_api_error(exc)

            # --- Manual progress & notes editor ---
            with st.form(f"update_ctrl_{item['id']}"):
                u1, u2, u3 = st.columns(3)
                with u1:
                    upd_owner = st.text_input("Owner", value=item.get("owner_name") or "")
                with u2:
                    ctrl_status_keys = list(CONTROL_STATUS_LABELS)
                    upd_status = st.selectbox(
                        "Status",
                        options=ctrl_status_keys,
                        index=safe_index(ctrl_status_keys, item.get("status")),
                        format_func=lambda v: CONTROL_STATUS_LABELS[v],
                    )
                with u3:
                    has_existing_due = bool(item.get("due_date"))
                    keep_due = st.checkbox("Has due date", value=has_existing_due)
                    default_due = (
                        datetime.fromisoformat(item["due_date"]).date()
                        if has_existing_due
                        else datetime.now().date()
                    )
                    upd_due = st.date_input("Due date", value=default_due, disabled=not keep_due)

                upd_note = st.text_area(
                    "Implementation notes / evidence reference",
                    value=item.get("implementation_note") or "",
                    height=120,
                )
                if st.form_submit_button("Save progress", type="primary"):
                    upd_payload = {
                        "owner_name": upd_owner.strip() or None,
                        "status": upd_status,
                        "due_date": upd_due.isoformat() if keep_due else None,
                        "implementation_note": upd_note.strip() or None,
                    }
                    try:
                        upd_resp = api_patch(
                            f"/api/v1/ai-systems/{selected['id']}/controls/{item['id']}",
                            upd_payload,
                        )
                        upd_resp.raise_for_status()
                        st.success("Control progress updated.")
                        st.rerun()
                    except requests.RequestException as exc:
                        show_api_error(exc)

DOCUMENT_TYPE_LABELS = {
    "ai_usage_policy": "Internal AI Acceptable Use Policy",
    "transparency_notice": "External AI Transparency Notice (EU AI Act Art. 50)",
    "role_scope_memo": "EU AI Act Scope & Operator Role Memo (Art. 2, 3, 25)",
    "ai_literacy_plan": "Role-Based AI Literacy Programme Plan (EU AI Act Art. 4)",
    "custom": "Custom Governance Document",
}


def render_document_drafter_section(selected: dict[str, Any]) -> None:
    st.divider()
    st.subheader("Governance Document Drafter")
    st.caption(
        "Generate working first drafts of internal policies, notices, and governance memos "
        "grounded in this AI system's screening findings and assigned controls."
    )

    col1, col2 = st.columns([2, 1])
    with col1:
        doc_type = st.selectbox(
            "Document template",
            options=list(DOCUMENT_TYPE_LABELS.keys()),
            format_func=lambda k: DOCUMENT_TYPE_LABELS[k],
            key=f"doc_type_{selected['id']}",
        )
    with col2:
        doc_provider = st.selectbox(
            "AI Copilot model",
            options=["gemini", "openai"],
            format_func=lambda p: "Google Gemini" if p == "gemini" else "OpenAI ChatGPT",
            key=f"doc_provider_{selected['id']}",
        )

    custom_notes = st.text_input(
        "Additional organization context or instructions (optional)",
        placeholder="e.g. Include Belgian DPO review step and 6-month policy review cycle...",
        key=f"doc_notes_{selected['id']}",
    )

    doc_state_key = f"doc_draft_{selected['id']}"
    if st.button("📄 Generate working draft", type="primary", key=f"gen_doc_btn_{selected['id']}"):
        with st.spinner("Drafting governance document..."):
            try:
                resp = api_post(
                    f"/api/v1/ai-systems/{selected['id']}/draft-document",
                    {
                        "provider": doc_provider,
                        "document_type": doc_type,
                        "custom_instructions": custom_notes.strip() or None,
                    },
                )
                if resp.status_code >= 400:
                    detail = resp.json().get("detail", resp.text)
                    st.error(f"Document drafter error: {detail}")
                else:
                    st.session_state[doc_state_key] = resp.json()
            except requests.RequestException as exc:
                show_api_error(exc)

    if doc_state_key in st.session_state:
        draft_info = st.session_state[doc_state_key]
        st.info(
            f"**Working Draft ({draft_info['provider'].upper()} · `{draft_info['model']}`)** — "
            "Review and replace `[Insert ...]` placeholders before downloading."
        )
        edited_doc = st.text_area(
            "Editable document draft (Markdown)",
            value=draft_info["draft_document"],
            height=420,
            key=f"doc_editor_{selected['id']}",
        )
        safe_name = "".join(
            ch.lower() if ch.isalnum() else "_" for ch in selected["name"]
        ).strip("_")
        filename = f"{draft_info['document_type']}_{safe_name or 'ai_system'}.md"
        st.download_button(
            label="⬇️ Download draft (.md)",
            data=edited_doc.encode("utf-8"),
            file_name=filename,
            mime="text/markdown",
            key=f"dl_doc_{selected['id']}",
        )

def format_date(value: str | None) -> str:
    if not value:
        return "—"
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.strftime("%d %b %Y")
    except ValueError:
        return value[:10]


st.title("AI Systems Register")
st.caption("A central overview of the AI applications used by your organization.")

with st.sidebar:
    st.subheader("Connection")
    st.text_input("FastAPI address", value=DEFAULT_API_URL, key="api_base_url")
    try:
        health = api_get("/health")
        health.raise_for_status()
        st.success("Backend connected")
    except requests.RequestException as exc:
        st.error("Backend unavailable")
        st.caption("Start FastAPI in a separate terminal: uvicorn app.main:app --reload")
        st.stop()

    st.divider()
    st.subheader("Organization")
    try:
        organizations = fetch_organizations()
    except requests.RequestException as exc:
        show_api_error(exc)
        st.stop()

    if not organizations:
        st.caption("No organization has been created yet.")
    else:
        org_names = [org["name"] for org in organizations]
        preferred_id = st.session_state.get("organization_id")
        preferred_index = next(
            (i for i, org in enumerate(organizations) if org["id"] == preferred_id), 0
        )
        selected_org = st.selectbox(
            "Select organization",
            options=organizations,
            index=preferred_index,
            format_func=lambda org: org["name"],
        )
        st.session_state["organization_id"] = selected_org["id"]
        organization_id = selected_org["id"]
        st.caption(f"Country: {selected_org.get('country_code', '—')}")

        with st.expander("＋ Add organization", expanded=False):
            with st.form("add_another_organization", clear_on_submit=True):
                new_org_name = st.text_input(
                    "Organization name",
                    placeholder="e.g. Brussels Advisory BV",
                )
                new_country = st.text_input(
                    "Country code",
                    value="BE",
                    max_chars=2,
                )
                if st.form_submit_button("Create", type="primary"):
                    if len(new_org_name.strip()) < 2:
                        st.error("Please enter at least 2 characters.")
                    else:
                        try:
                            resp = api_post(
                                "/api/v1/organizations",
                                {
                                    "name": new_org_name.strip(),
                                    "country_code": new_country.strip().upper(),
                                },
                            )
                            resp.raise_for_status()
                            st.session_state["organization_id"] = resp.json()["id"]
                            st.rerun()
                        except requests.RequestException as exc:
                            show_api_error(exc)

if not organizations:
    render_first_organization_setup()
    st.stop()

organization_id = st.session_state["organization_id"]
render_registration_form(organization_id)

try:
    systems_response = api_get("/api/v1/ai-systems", organization_id=organization_id)
    systems_response.raise_for_status()
    systems = systems_response.json()
except requests.RequestException as exc:
    show_api_error(exc)
    st.stop()

# Summary cards
active_count = sum(item.get("lifecycle_status") == "active" for item in systems)
proposed_count = sum(item.get("lifecycle_status") == "proposed" for item in systems)
pilot_count = sum(item.get("lifecycle_status") == "pilot" for item in systems)
metric_cols = st.columns(4)
metric_cols[0].metric("Total AI systems", len(systems))
metric_cols[1].metric("Active", active_count)
metric_cols[2].metric("Proposed", proposed_count)
metric_cols[3].metric("In pilot", pilot_count)

st.subheader("Registered systems")
filter_cols = st.columns([2, 1, 1])
with filter_cols[0]:
    search_text = st.text_input("Search", placeholder="Search by system, provider or purpose")
with filter_cols[1]:
    departments = sorted({item.get("department") or "Not specified" for item in systems})
    department_filter = st.selectbox("Department", ["All"] + departments)
with filter_cols[2]:
    statuses = sorted({item.get("lifecycle_status", "unknown") for item in systems})
    status_filter = st.selectbox("Status", ["All"] + statuses)

filtered = systems
if search_text.strip():
    needle = search_text.strip().lower()
    filtered = [
        item for item in filtered
        if needle in " ".join(str(item.get(key) or "") for key in [
            "name", "vendor_name", "department", "intended_purpose", "description"
        ]).lower()
    ]
if department_filter != "All":
    filtered = [item for item in filtered if (item.get("department") or "Not specified") == department_filter]
if status_filter != "All":
    filtered = [item for item in filtered if item.get("lifecycle_status") == status_filter]

if not systems:
    st.info("No AI systems have been registered yet. Use **Register a new AI system** above to add the first one.")
elif not filtered:
    st.info("No systems match the selected filters. Try changing the search or filters.")
else:
    display_rows = []
    for item in filtered:
        display_rows.append({
            "AI system": item.get("name"),
            "Provider": item.get("vendor_name") or "Not specified",
            "Department": item.get("department") or "Not specified",
            "Intended purpose": item.get("intended_purpose"),
            "Status": STATUS_LABELS.get(item.get("lifecycle_status"), item.get("lifecycle_status", "Unknown")),
            "Personal data": item.get("personal_data_involved", "unknown").title(),
            "Registered": format_date(item.get("created_at")),
        })
    st.dataframe(
        display_rows,
        width="stretch",
        hide_index=True,
        column_config={
            "AI system": st.column_config.TextColumn("AI system", width="medium"),
            "Provider": st.column_config.TextColumn("Provider", width="medium"),
            "Department": st.column_config.TextColumn("Department", width="small"),
            "Intended purpose": st.column_config.TextColumn("Intended purpose", width="large"),
            "Status": st.column_config.TextColumn("Status", width="small"),
            "Personal data": st.column_config.TextColumn("Personal data", width="small"),
            "Registered": st.column_config.TextColumn("Registered", width="small"),
        },
    )

    selected_label = st.selectbox(
        "View record details",
        options=[f"{item['name']} · {item['id']}" for item in filtered],
    )
    selected_id = selected_label.split(" · ")[-1]
    selected = next(item for item in filtered if item["id"] == selected_id)
    with st.expander("Selected AI system details", expanded=False):
        left, right = st.columns(2)
        with left:
            st.write("**Name:**", selected.get("name"))
            st.write("**Provider:**", selected.get("vendor_name") or "Not specified")
            st.write("**Department:**", selected.get("department") or "Not specified")
            st.write("**Type:**", SYSTEM_TYPE_LABELS.get(selected.get("system_type"), selected.get("system_type")))
        with right:
            st.write("**Status:**", STATUS_LABELS.get(selected.get("lifecycle_status"), selected.get("lifecycle_status")))
            st.write("**Organization role:**", ROLE_LABELS.get(selected.get("provider_role"), selected.get("provider_role")))
            st.write("**Personal data:**", selected.get("personal_data_involved", "unknown"))
            st.write("**Registered:**", format_date(selected.get("created_at")))
        st.write("**Intended purpose**")
        st.write(selected.get("intended_purpose"))
        if selected.get("description"):
            st.write("**Additional description**")
            st.write(selected["description"])

    render_edit_form(selected)
    render_screening_section(selected)
    render_controls_section(selected)
    render_document_drafter_section(selected)

st.caption("MVP v1.0 · End-to-end AI Inventory, Preliminary Screening, Governance Action Plan, and Document Drafter.")