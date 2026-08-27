# AgriInfluence AI - Repository Guidance

## Project purpose

AgriInfluence AI is a North American agricultural influencer-marketing management platform for an agricultural technology company.

The intended workflow is:

1. Influencer discovery
2. Influencer evaluation
3. Campaign matching
4. Outreach
5. Collaboration management
6. Content delivery
7. Campaign performance analysis

## Current status

This project is in the planning and initialization stage. Do not generate application code, scaffold frameworks, install dependencies, or create databases unless the user explicitly asks for implementation.

When implementation begins, favor small, testable increments that a beginner can understand and run locally.

## Planned technology stack

- Frontend: React, TypeScript, Vite, Tailwind CSS
- Backend: Python, FastAPI, SQLAlchemy
- Database: SQLite for the initial local application
- Charts: Recharts

Do not replace or substantially expand this stack without explaining the reason and obtaining user agreement.

## Architecture direction

Use a practical modular monolith:

- One React frontend
- One FastAPI backend
- One relational database
- REST/JSON communication between frontend and backend

Do not introduce microservices, message brokers, event sourcing, a workflow engine, or complex dependency-injection infrastructure unless a demonstrated requirement justifies them.

Backend responsibilities should remain separated:

- API routes handle HTTP input and output.
- Schemas validate API requests and responses.
- Services contain business workflows and rules.
- SQLAlchemy models represent persisted data.
- Integrations isolate AI providers and external services.

Frontend code should be organized primarily by business feature, with shared components used only when they are genuinely reusable.

## Core business modules

- Influencers
- Campaigns
- Collaborations
- Outreach
- Deliverables
- Matching
- Analytics
- AI assistance
- Users and administration, when deployment requires them

`Collaboration` is the central relationship between an influencer and a campaign. Outreach activity, deliverables, compensation, pipeline status, and performance should attach to that relationship where appropriate.

## Business terminology

Use these terms consistently in code, API contracts, database models, tests, and documentation:

- `Influencer`: a creator or industry voice being evaluated or engaged.
- `Campaign`: a marketing initiative with goals, requirements, dates, and budget.
- `Collaboration`: the relationship between one Influencer and one Campaign.
- `Deliverable`: a piece of content or other agreed output for a Collaboration.
- `Match Score`: an explainable measure of an Influencer's fit for a Campaign.
- `Performance Metric`: a measured campaign, collaboration, influencer, or content result.

Do not introduce alternate names for these concepts without a clear domain reason.

## Recommended implementation order

Build the non-AI workflow first:

1. Project foundation
2. Influencer CRUD, social accounts, tags, search, and filters
3. Campaign CRUD and requirements
4. Campaign-influencer collaborations and pipeline stages
5. Outreach history and deliverable tracking
6. Explainable, deterministic Match Score
7. Basic decision-oriented analytics
8. AI outreach drafts and influencer analysis
9. Authentication, deployment hardening, and external integrations

The first end-to-end milestone should let a user create an influencer, create a campaign, add the influencer to it, update the collaboration stage, and complete a deliverable.

## Product and data rules

- Prefer explicit relational data over large unstructured records.
- Distinguish missing values from zero values.
- Define metrics such as engagement rate, reach, and conversion before calculating them.
- Match Scores must expose their component factors and weights.
- AI output is an editable draft, never an unquestioned fact or automatic external action.
- The core workflow must continue to function when AI is unavailable.
- Start with manual entry and CSV import rather than depending on social-platform scraping.
- Record metric source and reporting period when performance data is stored.
- Treat contact details, pricing, correspondence, and internal notes as sensitive data.

## Development conventions

- Build one feature at a time through small, reviewable changes.
- Do not generate or redesign the whole application in one task.
- Keep frontend and backend modules separated, with communication through explicit API contracts.
- Prefer readable code over clever abstractions. Add abstractions only when concrete uses justify them.
- Use TypeScript types consistently. Avoid `any` unless a narrow, documented integration boundary makes it unavoidable.
- Keep business logic outside FastAPI route handlers. Routes should coordinate input, services, and responses.
- Validate all API inputs and enforce important integrity rules in the database.
- Run tests or the relevant lint, type, build, or migration checks after meaningful changes.
- Do not silently change unrelated files. Preserve user changes and clearly report incidental edits when they are unavoidable.
- Explain important architectural decisions and their practical tradeoffs in beginner-friendly language.
- Avoid unnecessary dependencies. Before adding one, explain the problem it solves and prefer an established, well-maintained package.
- Preserve existing working functionality during later changes. Add regression coverage when changing established behavior.
- Use Alembic migrations from the first persisted schema change.
- Keep SQLAlchemy models reasonably portable so PostgreSQL remains a future option.
- Add focused tests alongside business rules and important API behavior.
- Never commit secrets, API keys, generated databases, dependency directories, or local environment files.

## Verification expectations

When code exists, run the smallest relevant checks first, followed by the broader test suite when practical. Report exactly what was run and any checks that could not be run.

Do not claim that a feature works solely because files were created. Verify behavior through tests or a reproducible manual check.

## Documentation expectations

Keep setup instructions and architecture notes synchronized with the implementation. When introducing a new environment variable, migration step, external service, or developer command, document it in the appropriate project README.

This is a portfolio project. Treat readability, a clear commit history, and accurate documentation as part of the product:

- Keep commits focused on one coherent change and use descriptive commit messages.
- Do not mix formatting or unrelated cleanup into feature commits.
- Choose clear domain-oriented names and document non-obvious decisions.
- Keep setup instructions reproducible for a new developer reviewing the project.
- Update documentation in the same change when behavior, architecture, or setup changes.
