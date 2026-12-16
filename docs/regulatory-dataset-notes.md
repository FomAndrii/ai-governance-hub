# Regulatory dataset notes — 11 November 2026

## How to interpret the dataset

`regulatory_requirements.json` is a structured issue-spotting catalogue, not a legal opinion. It deliberately stores applicability conditions and caveats alongside each reference. The platform should not convert a requirement into an unconditional task merely because an AI system exists in the inventory.

### Status values

- `current`: the cited provision is generally applicable now, but its factual trigger still has to be met.
- `current_conditional`: the provision is in application, but applies only to a defined system, role, data use or content context.
- `future`: the provision is scheduled to apply on the recorded date.
- `future_preparation`: screen and plan now; the main obligations are scheduled for a later date.
- `voluntary_alignment`: an optional management-system alignment item, not legislation.

`effective_from` is the first application date relevant to the row's described obligation. It does not replace the trigger conditions or transitional rules.

## Critical legal distinctions represented

1. **AI literacy (AI Act Article 4):** providers and deployers must take measures to support literacy. The current amended wording says this does not require guaranteeing a specific literacy level for every individual. A training register is an operational evidence mechanism, not a statutory prescribed certificate.
2. **Prohibited practices (Article 5):** the pre-existing prohibitions apply from 2 February 2025. New points 5(1)(ba) and (bb) apply from 2 December 2026.
3. **High-risk AI systems:** under the AI Act as amended by Regulation (EU) 2026/1744, the relevant Chapter III Sections 1–3 obligations are scheduled for 2 December 2027 for Article 6(2)/Annex III systems and 2 August 2028 for Article 6(1)/Annex I systems. A product screen may be useful before those dates, but do not label future requirements as already applicable.
4. **Article 26:** these are deployer duties for high-risk systems and include conditional requirements. The six-month logging provision is not a general rule to retain all AI data for six months.
5. **Article 27 FRIA:** this is limited to specified deployers and use cases; it is not a universal SME assessment.
6. **Article 50:** distinguish provider duties in paragraphs 1 and 2 from deployer duties in paragraphs 3 and 4. Do not apply the public-interest text disclosure rule to all AI-generated business text.
7. **GDPR Article 22:** screen decisions based solely on automated processing with legal or similarly significant effects. A meaningful human decision is not automatically within Article 22, but superficial rubber-stamping is not meaningful human involvement.
8. **GDPR Article 30(5):** the under-250-person exception is conditional. The processing may still require records where it is non-occasional, likely to create risk, or includes special-category or criminal-offence data.
9. **GDPR Article 35:** a DPIA is required where processing is likely to result in high risk, not automatically for every AI system.
10. **Provider/deployer roles:** a third-party vendor's role must be assessed per processing purpose and contractual/data-flow facts. Never assume every vendor is a processor or that every customer is only a deployer.

## Source hierarchy

Use the consolidated EUR-Lex AI Act text and the authentic Official Journal acts as primary legal sources. Commission / AI Act Service Desk pages and supervisory authority guidance are interpretative support, not substitutes for legislation. GDPR interpretation should be checked against EDPB guidance and Belgian DPA guidance where relevant. ISO/IEC 42001 is a voluntary copyrighted standard; this project stores only high-level alignment references and does not reproduce standard text or claim certification.

## Product design rule

The rules engine should return `applicable`, `potentially_applicable`, `not_indicated_by_answers`, `not_yet_applicable`, or `needs_human_review`, each with a rationale. Avoid a single green/red “compliant” score. The current demo function is intentionally only keyword triage and must not be used as a legal decision engine.
