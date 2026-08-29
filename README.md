# AgriInfluence AI

AgriInfluence AI is a North American agricultural influencer marketing management platform. It centralizes agricultural influencer records, Campaign planning, geographic eligibility, deterministic Match Score calculations, Campaign–Influencer recommendations, Collaboration workflows, and basic operational analytics.

This repository is a feature-complete portfolio application for its current scope. Despite the product name, the running application does not use an AI model or external AI service; its Match Score and recommendations are deterministic and explainable.

## Business background

Agricultural influencer data, Campaign targeting requirements, collaboration progress, and recommendation decisions are often fragmented across spreadsheets and disconnected workflows. That makes it difficult for a marketing team to compare creators consistently, understand why a creator fits a Campaign, and preserve the context behind a selection.

AgriInfluence AI brings those activities into one application. It combines agricultural profile data with Campaign requirements, applies geography as an eligibility rule, produces a transparent Match Score, and carries selected Influencers into a structured Collaboration workflow.

## Key features

- Influencer CRUD with contact details, location, language, notes, workflow status, farm profile, and multiple social accounts.
- Agricultural lookup relationships for farm types, crops, tractor brands, and content categories.
- Influencer search and filtering by keyword, platform, country, region, crop, category, follower range, and status.
- Campaign CRUD with objectives, geography, crops, platforms, categories, follower range, budget, dates, and status.
- Geographic eligibility as a hard filter before scoring.
- Deterministic Match Score v1 with a dimension-level breakdown and human-readable reasons.
- Campaign-specific Influencer recommendations ranked by current Match Score.
- Collaboration CRUD with workflow status, type, cost, deadline, notes, and an optional historical selection-score snapshot.
- Basic Analytics for operational totals, status/platform distributions, and current recommendation quality.
- Twenty-five repeatable fictional agricultural Influencer profiles for local demonstration.
- Loading, empty, error, retry, responsive navigation, and focused accessibility behavior in the frontend.

## End-to-end workflow

```text
Influencer Database
        ↓
Campaign Creation
        ↓
Geographic Eligibility
        ↓
Match Score
        ↓
Ranked Recommendations
        ↓
Collaboration
        ↓
Analytics
```

The current scope stops at Collaboration management and operational/recommendation analytics. It does not include outreach delivery, content deliverables, advertising integrations, or Campaign outcome tracking.

## Match Score v1

Geography is evaluated first as a hard eligibility filter. It does not contribute numeric points. A Campaign with geographic restrictions requires the Influencer's normalized country—and, where applicable, normalized region—to match. An ineligible Influencer receives eligibility reasons but no numeric score.

Geographically eligible Influencers are scored from 0 to 100:

| Dimension | Maximum |
|---|---:|
| Crop Fit | 10 |
| Content Category Relevance | 20 |
| Platform Fit | 15 |
| Follower Range Fit | 30 |
| Engagement Quality | 20 |
| Agricultural Profile Completeness | 5 |

Important scoring behavior:

- Crop and content-category scores use proportional coverage of Campaign target lookup IDs.
- Platform Fit uses proportional coverage of distinct targeted platforms. If a Campaign targets YouTube and Instagram and an Influencer has only YouTube, Platform Fit is `7.5 / 15`.
- Follower Range Fit uses the highest follower count among accounts on eligible platforms. Followers are never summed across platforms.
- Engagement is averaged within each eligible platform first, then across platform-level averages, before applying the v1 engagement bands.
- Profile Completeness awards one point for each populated agricultural area: farm type, farm size with unit, crops, tractor brands, and content categories.
- A scoring dimension with no Campaign restriction receives full points; missing evidence for a restricted dimension receives no assumed value.
- Extra crops, categories, or platforms do not reduce a score.
- Dimension scores and the total are rounded to two decimal places.

The result includes `scoring_version = "v1"`, a dimension breakdown, and human-readable reasons. Match Scores are calculated dynamically from current Campaign and Influencer data and are not stored as recommendation records.

## Recommendation logic

For a selected Campaign, the recommendation service:

1. Applies geographic eligibility.
2. Excludes geographically ineligible Influencers.
3. Reuses the Match Score service for each eligible Influencer.
4. Sorts by total score descending and Influencer ID ascending for deterministic ties.

Recommendations are Campaign-specific. The same Influencer may rank differently for different Campaigns because geography, crops, categories, platforms, follower preferences, and other Campaign requirements differ. Recommendation responses include relevant account-level platform data, the v1 score breakdown, and match reasons. No cross-platform follower or average-view totals are calculated.

## Collaboration management

A Collaboration represents one Influencer working with one Campaign. Only one Collaboration may exist for a given Campaign–Influencer pair.

Supported workflow statuses are:

- Shortlisted
- Contacted
- Negotiating
- Product Sent
- Content Creating
- Published
- Completed
- Rejected

Collaborations can record type, cost and three-letter currency, product sample, start date, deadline, and notes. Cost and currency must be supplied together, and the start date cannot be after the deadline.

Two score concepts are intentionally separate:

- **Current Match Score** is recalculated dynamically from current Campaign and Influencer data.
- **Match Score at Selection** is an optional historical Collaboration snapshot, captured with its scoring version when a marketer starts a Collaboration from a recommendation. Later Campaign, Influencer, or Collaboration changes do not recalculate that snapshot.

Changing Collaboration status does not affect the current Match Score. Deleting a Collaboration does not delete its Campaign or Influencer. At the database level, deleting a Campaign or Influencer does cascade to Collaborations that reference that parent.

## Basic Analytics

The Analytics dashboard reports:

- Total Influencers, Campaigns, and Collaborations.
- Active Campaigns.
- Active and completed Collaborations.
- Influencers by platform and workflow status.
- Campaigns and Collaborations by status.
- Eligible recommendation count and average current Match Score for Active Campaigns.
- Top Campaign–Influencer recommendation pairs.
- Top Active Campaigns by average current recommendation score.

Active Collaboration counts include Shortlisted, Contacted, Negotiating, Product Sent, Content Creating, and Published. Completed and Rejected are terminal states.

Platform buckets count distinct Influencers within each platform. Because one Influencer can appear in multiple platform buckets, those buckets are not a unique-audience total and should not be summed. The application does not show cross-platform follower totals or combined average-view totals.

Recommendation analytics use current dynamic Match Scores for geographically eligible Campaign–Influencer pairs. Historical `match_score_at_selection` values are not mixed into current analytics. These metrics describe operational state and recommendation fit, not Campaign performance, conversions, or marketing outcomes.

## Architecture

AgriInfluence AI is a practical modular monolith:

```text
React + TypeScript frontend
            │
       REST/JSON /api
            │
       FastAPI routes
            │
    Pydantic schemas
            │
      Service layer
            │
    SQLAlchemy models
            │
          SQLite
```

The backend separates responsibilities:

- **Routes** translate HTTP requests, responses, and status codes.
- **Schemas** validate and normalize API input and output.
- **Services** contain business rules, database workflows, scoring, ranking, and analytics calculations.
- **Models** define persisted entities, relationships, indexes, and integrity constraints.
- **Alembic migrations** version the database schema.

The frontend is organized by business feature, with typed API modules and reusable layout/state components.

### Technology stack

- Frontend: React 19, TypeScript, React Router, Vite 8, Tailwind CSS 4
- Backend: Python, FastAPI, SQLAlchemy 2, Pydantic
- Database: SQLite
- Migrations: Alembic
- Backend testing: Pytest
- Frontend testing: Vitest and React Testing Library
- Frontend quality checks: ESLint and TypeScript

### Data model

The central persisted entities are `Influencer`, `InfluencerPlatform`, `Campaign`, and `Collaboration`.

- One Influencer can own multiple platform accounts with account-level metrics.
- Influencers use many-to-many relationships with normalized farm type, crop, tractor brand, and content-category lookups.
- Campaign-owned country, region, and platform targets are stored separately; Campaign crop and category targets reuse shared lookups.
- Collaboration is the unique Campaign–Influencer relationship and may store a historical Match Score snapshot.
- SQLite foreign-key enforcement is enabled on every database connection. Parent-owned rows use deliberate cascade behavior, while shared lookup records are preserved.

### Application routes

Frontend routes:

- `/influencers` and `/influencers/:id`
- `/campaigns`, `/campaigns/new`, and `/campaigns/:id`
- `/collaborations`
- `/analytics`

Backend API groups:

- `GET /api/health`
- CRUD under `/api/influencers`
- CRUD under `/api/campaigns`
- `GET /api/campaigns/{campaign_id}/influencers/{influencer_id}/match-score`
- `GET /api/campaigns/{campaign_id}/recommendations`
- Active lookup catalogs under `/api/lookups/crops` and `/api/lookups/content-categories`
- CRUD and list filters under `/api/collaborations`
- `GET /api/analytics/overview`
- `GET /api/analytics/recommendations?limit=5`

FastAPI provides the complete interactive request and response schema at `/docs` while the backend is running. Write schemas reject unknown fields; validation failures use HTTP 422, missing resources use 404, and uniqueness conflicts use 409 where applicable.

## Local setup

### Prerequisites

- Python 3.12 (tested version)
- Node.js `20.19+` or `22.12+`
- pnpm 10 or newer (pnpm 11 was used for final verification)

### Backend

From the repository root:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m scripts.seed
python -m uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`.

- Health check: `http://127.0.0.1:8000/api/health`
- Interactive API documentation: `http://127.0.0.1:8000/docs`

No environment variables or external service credentials are required. The local SQLite database is created as `backend/agri_influence.db` and is ignored by Git.

### Frontend

From the repository root in a second terminal:

```powershell
cd frontend
pnpm install
pnpm dev
```

Open `http://localhost:5173`. During development, Vite proxies `/api` requests to the backend at `http://127.0.0.1:8000`.

## Seed data

The seed script creates 25 fictional agricultural Influencer profiles across selected US states and Canadian provinces. The names, contact details, platform accounts, and metrics are portfolio demonstration data and do not represent real creators or endorsements.

From `backend/`:

```powershell
python -m alembic upgrade head
python -m scripts.seed
```

Normal seeding is idempotent: rerunning it updates the same seed-owned profiles without creating duplicates. It restores seed-owned fields, lookup relationships, and platform accounts to their canonical demo values.

To explicitly perform the safe demo reset:

```powershell
python -m scripts.seed --reset-demo
```

`--reset-demo` updates demo Influencers in place. Their IDs and existing Collaboration relationships are preserved, unrelated non-demo Influencers remain untouched, and shared agricultural lookup records are reused rather than deleted. This behavior avoids triggering the database cascade that would occur if a referenced Influencer were deleted.

## Testing and verification

Backend checks, from `backend/`:

```powershell
python -m pytest
python -m alembic check
```

Frontend checks, from `frontend/`:

```powershell
pnpm test
pnpm lint
pnpm typecheck
pnpm build
```

The test suite covers domain validation, CRUD behavior, database constraints and cascades, migrations, seed safety, Match Score dimensions, recommendation ranking, Collaboration snapshots, analytics calculations, and focused frontend behavior. No test-coverage percentage is claimed because this repository does not currently publish a measured coverage report.

## Project structure

```text
agri-influence-ai/
├── AGENTS.md
├── README.md
├── docs/
│   └── README.md
├── backend/
│   ├── app/
│   │   ├── api/routes/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── migrations/
│   ├── scripts/
│   └── tests/
└── frontend/
    ├── src/
    │   ├── api/
    │   ├── components/
    │   ├── features/
    │   └── test/
    └── package.json
```

Generated databases, dependency directories, virtual environments, build output, caches, local environment files, and coverage output are excluded from Git.

## AI-assisted development process

Codex was used throughout the project for architecture discussion, implementation assistance, debugging, code review, testing, refactoring, and documentation support. The developer actively directed and reviewed the business requirements, feature priority, data-model decisions, Match Score rules and weights, geographic eligibility, validation behavior, testing requirements, and final acceptance decisions.

The repository was developed incrementally through feature-specific changes and review gates; it was not produced as a one-shot generation. The project does not claim that all code was manually typed. AI assistance is part of the development process, not a runtime dependency or an input to the numeric Match Score.

## Key engineering decisions

- **Influencer and InfluencerPlatform are separate models:** one Influencer can have multiple account-level profiles and metrics without flattening platform-specific data.
- **Agricultural attributes use normalized lookups:** farm types, crops, tractor brands, and categories remain consistent and filterable.
- **Geography is eligibility, not score:** an out-of-market Influencer cannot compensate for geography through unrelated points.
- **Match Score is dynamic:** current recommendations reflect current Campaign and Influencer data without persisting derived ranking records.
- **Selection score is historical:** Collaboration snapshots preserve the context of a marketer's selection without changing the live scoring service.
- **Demo reset is in place:** seed-owned Influencer identities and Collaboration history survive canonical demo restoration.
- **Analytics workloads are separated:** inexpensive database aggregates power operational KPIs, while dynamic recommendation analytics explicitly reuse the Match Score logic.
- **Platform metrics stay account-level:** follower and view counts are not combined into misleading cross-platform totals.

## Current limitations

- Local portfolio/demo scope; no production deployment configuration.
- No authentication, authorization, or user roles.
- No third-party social-media, advertising, or external analytics integrations.
- No list pagination.
- Recommendation analytics calculate current scores synchronously and are intended for portfolio-scale data.
- SQLite is suitable for local demonstration, not presented as a production multi-user database.
- No outreach messaging, content deliverables, conversion tracking, or Campaign outcome metrics.
- No runtime AI analysis or outreach assistant.
- Frontend tests are focused on high-value behavior rather than exhaustive UI coverage.

## Future improvements

- Add pagination and larger-dataset query controls.
- Introduce platform-specific engagement benchmarks and versioned scoring revisions.
- Add richer Campaign outcome and deliverable tracking with defined metric sources.
- Add authentication and role-based access.
- Support PostgreSQL and production deployment configuration.
- Add permitted external social-platform integrations and synchronization.
