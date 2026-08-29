# AgriInfluence AI repository guidance

## Project purpose and current scope

AgriInfluence AI is a North American agricultural influencer marketing management platform. The current repository is a working portfolio application, not an initialization scaffold.

Implemented modules are:

- Influencer management, agricultural profiles, social accounts, search, and filters
- Campaign management and targeting
- Geographic eligibility and deterministic Match Score v1
- Campaign-specific Influencer recommendations
- Collaboration management and historical selection-score snapshots
- Basic operational and recommendation analytics
- Fictional, repeatable demo data

Do not describe outreach, deliverables, Campaign outcome tracking, authentication, external social integrations, or runtime AI as implemented features.

## Architecture

Use the existing practical modular monolith:

- Frontend: React, TypeScript, React Router, Vite, Tailwind CSS
- Backend: FastAPI, Pydantic, SQLAlchemy
- Database: SQLite
- Migrations: Alembic
- Communication: REST/JSON under `/api`

Backend responsibilities are separated deliberately:

- `app/api/routes/`: HTTP coordination and status codes
- `app/schemas/`: request/response validation and normalization
- `app/services/`: business rules, persistence workflows, scoring, ranking, and analytics
- `app/models/`: SQLAlchemy persistence, relationships, indexes, and constraints

Frontend code is organized by business feature under `frontend/src/features/`, with typed HTTP clients under `frontend/src/api/` and genuinely reusable components under `frontend/src/components/`.

Do not introduce microservices, message brokers, workflow engines, background-job infrastructure, or complex dependency injection without a demonstrated requirement and user approval.

## Domain terminology

Use these terms consistently:

- `Influencer`: an agricultural creator or industry voice being evaluated or engaged
- `InfluencerPlatform`: one platform-specific account and its account-level metrics
- `Campaign`: a marketing initiative with objectives and targeting requirements
- `Collaboration`: the unique relationship between one Campaign and one Influencer
- `Match Score`: the dynamic, deterministic v1 measure of Campaign-specific fit
- `Match Score at Selection`: a historical Collaboration snapshot, not a live score

Use capitalized domain terms in product documentation when referring to these entities. Do not invent alternate names without a domain reason.

## Non-negotiable business semantics

- Geography is a hard eligibility filter and contributes no Match Score points.
- Match Score v1 is deterministic, explainable, dynamic, and not stored as a recommendation record.
- Numeric weights are Crop 10, Content Category 20, Platform 15, Follower Range 30, Engagement 20, and Profile Completeness 5.
- Platform Fit is proportional coverage of distinct targeted platforms.
- Followers and average views must never be summed across platforms.
- Engagement is balanced by averaging within each eligible platform before averaging platform results.
- Geography is currently the only recommendation hard filter.
- Recommendation ties are deterministic by Influencer ID.
- One Collaboration is allowed per Campaign–Influencer pair.
- A Collaboration selection score is a historical snapshot and must not be automatically rewritten.
- Current recommendation analytics must not mix in historical Collaboration snapshots.
- Analytics represents operational state and recommendation fit, not Campaign performance or marketing outcomes.
- Demo resets must preserve seed-owned Influencer IDs and Collaboration history.
- Inactive lookup records cannot be newly selected, although historical attached records may still participate in ID-based scoring.

## Development rules

1. Build or change one coherent feature at a time.
2. Do not generate or redesign the whole application in one task.
3. Keep frontend and backend modules separated through explicit API contracts.
4. Prefer readable code over clever abstractions.
5. Use TypeScript types consistently; avoid `any` without a narrow documented boundary.
6. Keep business logic outside FastAPI route handlers.
7. Validate API input with Pydantic and enforce important integrity rules in the database.
8. Write schemas must reject unknown fields unless an explicitly documented compatibility requirement says otherwise.
9. Preserve the distinction between omitted values and explicitly cleared values in update behavior.
10. Use Alembic for persisted schema changes; do not rely on ad hoc table creation.
11. Keep SQLite foreign-key enforcement enabled.
12. Avoid unnecessary dependencies and infrastructure.
13. Do not silently modify unrelated files or overwrite user changes.
14. Preserve verified behavior and add regression coverage when correcting an established path.
15. Explain important architectural decisions and tradeoffs clearly.
16. Keep commits focused and descriptive; this is a portfolio repository.
17. Never commit secrets, generated databases, virtual environments, dependency folders, build output, caches, or local environment files.

## Change boundaries

- Do not change Match Score formulas while working on recommendations, Collaboration, analytics, or UI presentation unless a verified scoring bug is in scope.
- Do not persist recommendation results merely to simplify display or analytics.
- Do not reinterpret `match_score_at_selection` as a current score.
- Do not add cross-platform audience or view aggregates.
- Do not add authentication, AI, outreach, deliverables, external integrations, or Campaign-performance claims unless explicitly requested as a new feature.
- When deleting or resetting data, verify cascade behavior and preserve unrelated records.

## Verification commands

Run commands from the directory indicated.

Backend, from `backend/`:

```powershell
python -m pytest
python -m alembic check
```

Frontend, from `frontend/`:

```powershell
pnpm test
pnpm lint
pnpm typecheck
pnpm build
```

For documentation or whitespace-sensitive changes, also run from the repository root:

```powershell
git diff --check
git status --short
```

Start with focused tests for the changed behavior, then run the broader relevant suite. Do not claim success solely because files were created or a build started.

## Local development facts

- Apply migrations from `backend/` with `python -m alembic upgrade head` before seeding or running against a new database.
- Start the API with `python -m uvicorn app.main:app --reload`.
- Start the frontend with `pnpm dev`; Vite proxies `/api` to `http://127.0.0.1:8000`.
- No environment variables or external credentials are currently required.
- The generated SQLite database is `backend/agri_influence.db` and is ignored.
- `python -m scripts.seed` is idempotent.
- `python -m scripts.seed --reset-demo` restores demo records in place and must preserve their IDs and Collaboration relationships.

## Documentation expectations

- Keep the root `README.md` accurate for a hiring reviewer and new developer.
- Use `docs/README.md` as the technical documentation index rather than duplicating the root README.
- Update documentation whenever commands, environment requirements, routes, scoring semantics, data ownership, or cascade behavior change.
- Clearly separate current functionality, limitations, and future ideas.
- Be transparent about AI-assisted development while distinguishing it from runtime product behavior.
