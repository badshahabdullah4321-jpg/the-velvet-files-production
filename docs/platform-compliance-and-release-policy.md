# Platform Compliance and Release Safety Policy
Version 1.0 | Effective: 2026-12-02 | Status: Mandatory project policy

## Absolute rule
The Velvet Files production must comply with the current applicable GitHub Terms of Service, GitHub Acceptable Use Policies and product policies, YouTube Terms of Service, YouTube Community Guidelines, YouTube channel monetisation policies, and applicable copyright/privacy laws. If a method's compliance is uncertain, STOP and obtain review; do not deploy it merely because it is technically possible.

This project policy is a conservative internal control, not legal advice and not a guarantee that a platform will approve content or monetisation. Platform terms and policies can change; re-check the official current versions before each season release and whenever a workflow/provider changes.

## GitHub safeguards
- Use only authorized accounts, repositories, tokens, scopes and integrations. Never request, print, commit, or expose passwords, OTPs, API keys, personal access tokens, signing keys, or other secrets.
- Store secrets only in the platform's designated secret store; never put them in source, logs, notebooks, artifacts, prompts, or issue comments.
- No rate-limit circumvention, account multiplication, fake activity, spam, abusive automation, unauthorized access, scraping contrary to applicable terms, or attempts to evade enforcement.
- Keep Actions permissions least-privilege. Workflows should run only on relevant paths/events, use pinned/reviewed dependencies where practical, and never deploy or publish as a side effect of tests.
- Respect GitHub usage limits and service availability. If a workflow is blocked, do not evade the restriction; diagnose and use an allowed route.
- Never claim an external worker, integration, or secret is configured unless a real authenticated test proves it.

## YouTube safeguards
- No upload, scheduling, premiere, livestream, or public/unlisted/private release without explicit owner approval for that specific release package.
- No artificial views, likes, comments, subscribers, watch time, engagement exchanges, bots, misleading redirects, or metadata/thumbnail deception.
- Titles, descriptions, tags, thumbnails, episode runtime and claims must accurately represent the actual video.
- Each episode must contain substantive original storytelling and meaningful creative contribution. Do not mass-produce near-identical or repetitive low-value videos. Automated generation alone does not establish monetisation eligibility.
- Review current YouTube Partner Programme and channel monetisation rules for reused, repetitious, inauthentic or mass-produced content before release. Never promise monetisation.
- Assess realistic altered/synthetic content for YouTube's disclosure requirements. If disclosure is required, apply it in the upload flow. Disclosure itself does not automatically make content ineligible for monetisation.
- No evasion of copyright enforcement, Content ID, strikes, age restrictions, geographic restrictions, or platform enforcement.

## Copyright, consent and asset rights
- Every video, image, face reference, voice, music track, sound effect, font, stock element and other third-party asset must have documented provenance, exact version, licence/permission, commercial-use status, territory, attribution obligations and SHA-256 hash.
- Obtain and retain written consent/authorization for any real person's voice, likeness or biometric-like reference use. Do not imitate a real person's voice or likeness without the required rights and consent.
- Use only original material or assets whose actual licence permits the intended commercial use and distribution. Provider marketing claims are not a substitute for the applicable model/asset licence.
- Unknown, conflicting, expired, research-only, non-commercial or territory-restricted rights block release.
- Do not upload confidential scripts, character references, personal data or unreleased material to an external provider until its terms, privacy, retention and processing are reviewed and approved.

## Required release gate
Before a season/episode can be marked release-ready, the package must include:
1. A passing asset-rights manifest with evidence and hashes for every included asset.
2. A documented originality/repetitiveness review and accurate metadata/thumbnail review.
3. A documented synthetic-content disclosure assessment; if disclosure is required, proof it was applied.
4. A current platform-policy review record for GitHub workflow use and YouTube release.
5. A clean security review: no secrets in repository history, logs, artifacts or release files.
6. Technical, creative, continuity, audio, subtitle and accessibility review.
7. Explicit owner approval tied to the exact final master SHA-256 and release metadata.

Any missing, unknown or failed item means BLOCKED. Passing automated checks cannot replace human/legal review or platform decisions. The project must never auto-publish.

## Change control and audit
- Re-check official policies at least before every season launch and after material platform/provider/policy changes.
- Record review date, reviewer, official policy URLs, version/change notes, and decision in the release package.
- Keep a durable audit trail for assets, prompts, model versions, edits, disclosures, QC results and owner approval.
- If a conflict arises between this policy and a platform's current rules, the stricter platform requirement controls; pause the affected workflow and revise the project.
