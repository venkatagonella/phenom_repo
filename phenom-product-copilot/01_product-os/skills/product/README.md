# Product-specific skills

Skills that serve one product area live here, one folder per area:

```
skills/product/
└── automations/            ← CRM Automations + Automation Engine
    ├── ae-trigger-migration/   → /ae-trigger-migration
    └── activity-generation/    → /activity-generation
```

Cross-product skills (Jira, PRD, slides, SR triage …) stay directly under `skills/`.

Rules:

- A folder with a `SKILL.md` is a skill. Its folder name is the `/command`, so it must be unique across all of `skills/`.
- Same metadata block as every skill (`metadata.owner`, `metadata.status`); see `.github/CONTRIBUTING.md`.
- New area: create `skills/product/<area>/` and put the first skill in it. Use the product area names from `knowledge/` where one exists (`automations`, `screening`, `interview-management`, `recruiter-hub`).
- `/update-product-os` (or `bash onboarding/link-skills.sh`) links them like any other skill.
