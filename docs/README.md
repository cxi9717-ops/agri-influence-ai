# AgriInfluence AI technical documentation

This directory is the entry point for implementation-focused notes. The root [README](../README.md) is the primary portfolio overview and contains setup, features, workflow, limitations, and development context.

## Architecture map

AgriInfluence AI is a modular monolith:

- `frontend/src/api/`: typed REST clients
- `frontend/src/features/`: feature-oriented pages, hooks, and components
- `frontend/src/components/`: shared layout and presentation components
- `backend/app/api/routes/`: thin FastAPI route handlers
- `backend/app/schemas/`: Pydantic API contracts and validation
- `backend/app/services/`: business logic and database workflows
- `backend/app/models/`: SQLAlchemy entities and relationships
- `backend/migrations/`: Alembic schema history
- `backend/tests/`: API, domain, migration, scoring, seed, and analytics tests

## Match Score semantics

Match Score v1 is implemented in `backend/app/services/match_scores.py`.

- Geography is a hard eligibility filter, not a score dimension.
- Eligible Influencers receive a deterministic 0–100 score.
- Weights are Crop 10, Content Category 20, Platform 15, Follower Range 30, Engagement 20, and Profile Completeness 5.
- Platform coverage is proportional and counts each platform once.
- Follower evaluation uses the highest eligible account value, never a cross-platform sum.
- Engagement is averaged within platform before being averaged across eligible platforms.
- Scores are calculated dynamically and identified by `scoring_version = "v1"`.

Campaign recommendations in `backend/app/services/recommendations.py` reuse this service, exclude geographically ineligible Influencers, and use deterministic tie ordering. Recommendation analytics also reuse the same scoring function.

## API structure

All backend endpoints are under `/api` and are grouped into:

- `/health`
- `/influencers`
- `/campaigns`
- `/campaigns/{campaign_id}/influencers/{influencer_id}/match-score`
- `/campaigns/{campaign_id}/recommendations`
- `/lookups/crops`
- `/lookups/content-categories`
- `/collaborations`
- `/analytics/overview`
- `/analytics/recommendations`

FastAPI's interactive OpenAPI documentation is available at `/docs` while the backend is running.

## Data and metric boundaries

- Platform metrics remain account-level; follower and average-view values are not combined across platforms.
- `match_score_at_selection` is a historical Collaboration snapshot.
- Current analytics use dynamically recalculated Match Scores and exclude historical snapshots.
- Analytics reports operational state and recommendation fit, not marketing outcomes.
- Demo Influencers are fictional and are restored in place so `--reset-demo` preserves their IDs and Collaboration relationships.

## Development and testing conventions

Backend business logic belongs in services rather than route handlers. Pydantic schemas validate API contracts, SQLAlchemy models enforce persistence constraints, and Alembic owns schema evolution.

Run from `backend/`:

```powershell
python -m pytest
python -m alembic check
```

Run from `frontend/`:

```powershell
pnpm test
pnpm lint
pnpm typecheck
pnpm build
```

Repository-wide implementation guidance is maintained in [AGENTS.md](../AGENTS.md).
