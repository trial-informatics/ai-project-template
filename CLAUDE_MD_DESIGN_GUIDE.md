# CLAUDE.md Hierarchical Design Guide

## Purpose of This Document

This document defines how an AI coding agent should design a hierarchical `CLAUDE.md` structure for a software project.

The goal is not to create one large instruction file.
The goal is to decide what guidance belongs at each level of the project so Claude can understand, navigate, and safely modify the codebase.

Use this document when creating, reviewing, or refactoring project-level AI guidance files.

> **Relationship to this template**: this is the general design theory. In projects created from
> this template the tool-neutral rules live in `AGENTS.md`, and root `CLAUDE.md` imports it with
> `@AGENTS.md`; where this guide says "root `CLAUDE.md`", read it as `AGENTS.md` unless the content
> is specific to Claude Code. The applied system — map files (`ARCHITECTURE.md`,
> `.claude/LEXICON.md`, `.claude/rules/GOTCHAS.md`), their loading policy, and the update-guarantee
> hook — is documented in [docs/CODE_CARTOGRAPHY.md](docs/CODE_CARTOGRAPHY.md). When the two
> disagree, the applied system wins for projects created from this template.

---

## Loading Mechanics (verified, Claude Code v2.1.198+)

Placement decisions below depend on how files are actually loaded:

| Location | Loaded |
|---|---|
| Root `CLAUDE.md` | Every session, at start |
| `.claude/rules/*.md` **without** `paths:` frontmatter | **Every session, at start (eager)** |
| `.claude/rules/*.md` **with** `paths:` frontmatter | When Claude touches matching files |
| Subfolder `CLAUDE.md` | When Claude reads/edits files in that folder |
| Anything else (e.g. `ARCHITECTURE.md`, `.claude/LEXICON.md`) | Never automatically — only via an instruction/pointer |

**Pitfall**: putting a scoped rule in `.claude/rules/` and forgetting the `paths:` frontmatter
makes it load in every session. Reserve frontmatter-less rules files for content that must always
be in context (e.g. global gotchas).

Placement principle: **if the AI cannot know the moment it needs the information (traps, unknown
unknowns), load it eagerly. If the AI knows it is missing something (structure, terminology —
known unknowns), a pointer in root `CLAUDE.md` is enough.**

---

## Core Principle

`CLAUDE.md` files should act as an operating guide for AI coding agents.

They should help Claude answer these questions:

1. What is this project?
2. Where should I look first?
3. What rules must I follow before editing?
4. What commands should I run to verify changes?
5. What mistakes should I avoid?
6. Which instructions apply globally, and which apply only to a specific folder or file type?

Do not use `CLAUDE.md` as a long README, product document, or historical archive.

---

## Recommended Hierarchy

Use this hierarchy when the project is large enough to need scoped guidance.

```text
project/
├── CLAUDE.md
├── CLAUDE.local.md
├── ARCHITECTURE.md            # entry points & dependency map (pointer-loaded)
├── .claude/
│   ├── LEXICON.md             # business terms ↔ code names (pointer-loaded)
│   └── rules/
│       ├── GOTCHAS.md         # global traps (no frontmatter → eager-loaded)
│       ├── api.md             # scoped rules (paths: frontmatter → lazy-loaded)
│       ├── testing.md
│       ├── security.md
│       └── data-pipeline.md
├── backend/
│   └── CLAUDE.md
├── frontend/
│   └── CLAUDE.md
├── scripts/
│   └── CLAUDE.md
├── tests/
│   └── CLAUDE.md
└── docs/
```

Not every project needs every file.

Small projects may only need:

```text
project/
└── CLAUDE.md
```

Medium projects may need:

```text
project/
├── CLAUDE.md
├── backend/
│   └── CLAUDE.md
└── frontend/
    └── CLAUDE.md
```

Large projects may need:

```text
project/
├── CLAUDE.md
├── .claude/rules/
├── backend/CLAUDE.md
├── frontend/CLAUDE.md
├── pipeline/CLAUDE.md
├── infra/CLAUDE.md
└── tests/CLAUDE.md
```

---

## Decision Rule: Where Should Information Go?

Use this rule to decide where each instruction belongs.

### Put it in root `CLAUDE.md` when:

The instruction applies to the whole repository.

Examples:

* Project purpose
* Overall architecture map
* Main entry points
* Global development commands
* Global coding conventions
* Global security rules
* Global verification expectations
* Repository-wide change management rules

### Put it in a folder-level `CLAUDE.md` when:

The instruction applies only to a specific folder or subsystem.

Examples:

* Backend architecture rules
* Frontend component conventions
* Data pipeline execution rules
* Script safety rules
* Test structure and test data rules
* Infrastructure deployment rules

### Put it in `.claude/rules/*.md` when:

The instruction applies to a specific file pattern, task type, or cross-cutting concern.

Examples:

* Rules for all API route files
* Rules for all test files
* Rules for authentication code
* Rules for database migration files
* Rules for generated files
* Rules for clinical, financial, or compliance-sensitive logic

### Put it in a map file when:

The information answers "where should I go / what must I not touch", not "how do I edit".

* Entry points, module responsibilities, dependency direction, no-go zones
  → `ARCHITECTURE.md` (pointer from `AGENTS.md`)
* Business terms vs. code/DB names, easily-confused pairs
  → `.claude/LEXICON.md` (pointer from root `CLAUDE.md`)
* Traps that apply to every module and are easy to hit without noticing
  → `.claude/rules/GOTCHAS.md` (no frontmatter — eager-loaded; keep it short)

Depth rule: maps hold **breadth** (one line per module — cheap, stable). **Depth** (how to work
inside a module) belongs in that module's `CLAUDE.md`. Implementation details belong nowhere —
the code is the source of truth.

### Put it in `CLAUDE.local.md` when:

The instruction is personal, machine-specific, or not safe to commit.

Examples:

* Local environment paths
* Personal workflow preferences
* Local database names
* Temporary test credentials
* Machine-specific setup notes
* Developer-specific shortcuts

### Do not put it in any `CLAUDE.md` when:

The information is not useful for AI coding work.

Examples:

* Long company history
* Marketing copy
* Outdated project decisions
* Full product requirements
* Long meeting notes
* Generic programming advice
* Information already obvious from the code

---

## Root `CLAUDE.md` Design

The root `CLAUDE.md` should provide a repository-wide map and global operating rules.

It should be short enough for Claude to read often and accurate enough to guide safe changes.

### Root `CLAUDE.md` should answer:

* What does this project do?
* Who uses it?
* What are the major folders?
* Where are the main entry points?
* How should Claude approach a task?
* What commands verify the project?
* What rules apply everywhere?
* What changes are risky?
* What should Claude report after making changes?

### Root `CLAUDE.md` should include:

```md
# Project Guide for Claude

## Project Purpose
[One sentence describing what this project does.]

## Architecture Map
- `[folder]/`: [responsibility]
- `[folder]/`: [responsibility]
- `[folder]/`: [responsibility]
<!-- When this map grows beyond a handful of lines, move it to ARCHITECTURE.md
     and keep only a pointer here: "Before exploring, read ARCHITECTURE.md" -->

## Main Entry Points
- App entry: `[path]`
- API routes: `[path]`
- Core logic: `[path]`
- Data models / schemas: `[path]`
- Tests: `[path]`

## How Claude Should Work
1. Read this file first.
2. Identify the relevant subsystem.
3. Read the nearest folder-level `CLAUDE.md` if present.
4. Inspect implementation and tests before editing.
5. Follow existing patterns before adding new abstractions.
6. Make the smallest safe change.
7. Run the most relevant verification command.

## Commands
- Install: `[command]`
- Run: `[command]`
- Test: `[command]`
- Lint: `[command]`
- Type check: `[command]`
- Build: `[command]`
<!-- Projects from this template standardize these as make setup / run / test / format / check.
     Completion criterion: `make check` passes. -->

## Global Rules
- Follow existing project structure.
- Keep changes minimal and focused.
- Do not reformat unrelated files.
- Do not introduce new frameworks unless explicitly requested.
- Do not change public API behavior without explaining impact.
- Do not change database schemas without migration planning.
- Do not commit secrets, credentials, or real user data.

## Verification
Before finishing:
- Run the smallest relevant test.
- If shared logic changed, run broader tests.
- If tests cannot be run, explain why.
- Report files changed, verification performed, and remaining risks.
```

### Root `CLAUDE.md` should not include:

* Detailed backend-only rules
* Detailed frontend-only rules
* Long API endpoint documentation
* Full database schema explanation
* Large architecture essays
* Personal preferences
* Environment-specific secrets
* Temporary debugging notes

---

## Folder-Level `CLAUDE.md` Design

A folder-level `CLAUDE.md` should explain how to work inside that specific folder.

It should be more specific than the root file and should not repeat global rules unless the folder has an important exception.

### Create folder-level `CLAUDE.md` when:

* The folder has its own architecture.
* The folder has different commands.
* The folder has different safety rules.
* The folder contains code that is often misunderstood.
* The folder contains high-risk logic.
* The folder has many files and several submodules.
* Claude repeatedly makes mistakes in that area.

### Do not create folder-level `CLAUDE.md` when:

* The folder is small and self-explanatory.
* The root `CLAUDE.md` is enough.
* The guidance would only repeat root-level rules.
* The folder contains generated files and should not be edited.

---

## Backend `CLAUDE.md` Template

Use this template when the project has a backend subsystem.

```md
# Backend Guide for Claude

## Scope
This folder contains backend API, business logic, database access, and external integrations.

## Key Paths
- `src/api/`: API routes and request/response schemas
- `src/services/`: business logic
- `src/repositories/`: database access
- `src/models/`: database or domain models
- `src/integrations/`: external service clients
- `tests/`: backend tests

## How to Work in This Folder
1. Find the route, service, and model involved.
2. Check existing patterns before adding new logic.
3. Keep API handlers thin if a service layer exists.
4. Check call sites before changing function signatures.
5. Check tests before editing shared logic.

## Backend Rules
- Keep business logic out of route handlers.
- Preserve existing error response formats.
- Validate inputs at the API boundary.
- Preserve retry, timeout, and fallback behavior for integrations.
- Do not change database schemas without migration planning.
- Do not change response shapes without checking clients.

## Verification
- Run backend unit tests for the touched module.
- Run integration tests if API behavior changed.
- If database logic changed, check migrations, fixtures, and seed data.
```

---

## Frontend `CLAUDE.md` Template

Use this template when the project has a frontend subsystem.

```md
# Frontend Guide for Claude

## Scope
This folder contains the user interface, client-side state, API client logic, and frontend types.

## Key Paths
- `src/pages/`: page-level components
- `src/components/`: reusable UI components
- `src/api/`: API client functions
- `src/hooks/`: reusable hooks
- `src/types/`: frontend types
- `src/styles/`: styling or theme files
- `tests/`: frontend tests

## How to Work in This Folder
1. Check nearby components before creating new ones.
2. Reuse existing UI patterns.
3. Keep API calls in the existing client layer.
4. Check loading, error, empty, and success states.
5. Check whether backend response types are already defined.

## Frontend Rules
- Do not duplicate shared components.
- Do not duplicate API types if shared types exist.
- Preserve existing styling conventions.
- Preserve accessibility patterns.
- Avoid mixing business logic directly into presentation components.
- For UI changes, describe what should be visually verified.

## Verification
- Run type check.
- Run relevant frontend tests.
- Run build if shared UI or routing changed.
```

---

## Scripts `CLAUDE.md` Template

Use this template when the project has operational scripts, migration helpers, batch jobs, or one-off utilities.

```md
# Scripts Guide for Claude

## Scope
This folder contains scripts, batch jobs, migration helpers, and operational utilities.

## Key Paths
- `[path]`: [purpose]
- `[path]`: [purpose]

## Script Safety Rules
- Do not run destructive scripts without explicit approval.
- Do not delete files, records, buckets, indexes, or tables without confirmation.
- Prefer dry-run mode when available.
- Log actions clearly.
- Do not hardcode secrets or credentials.
- Use environment variables or documented config files.
- Make scripts idempotent when possible.

## Before Editing
- Check how the script is invoked.
- Check whether the script is used in CI, deployment, or production operations.
- Check whether it touches real data.
- Check whether rollback is possible.

## Verification
- Run with a safe sample input.
- Use dry-run mode if available.
- Explain risks before suggesting production execution.
```

---

## Tests `CLAUDE.md` Template

Use this template when the project has a complex test structure.

```md
# Tests Guide for Claude

## Scope
This folder contains automated tests, fixtures, mocks, and test utilities.

## Key Paths
- `unit/`: unit tests
- `integration/`: integration tests
- `e2e/`: end-to-end tests
- `fixtures/`: test data
- `mocks/`: test doubles or mocked services

## Testing Rules
- Do not remove tests to make failures disappear.
- Prefer updating tests only when behavior intentionally changes.
- Keep fixtures realistic but free of real user data.
- Reuse existing test helpers.
- Add tests near the relevant module when possible.
- Cover failure paths when changing error handling.

## Verification
- Run the smallest relevant test first.
- Run broader tests if shared logic changed.
- Report any skipped tests and why they were skipped.
```

---

## `.claude/rules` Design

Use `.claude/rules` for scoped rules that apply by file pattern or concern.

This is useful when a rule should follow the file, not the folder.

Examples:

* API route files across multiple backend packages
* Authentication files across backend and frontend
* Database migration files
* Test files across all modules
* Generated files
* Compliance-sensitive files

---

## `.claude/rules/api.md` Template

```md
---
paths:
  - "backend/src/api/**/*.py"
  - "backend/src/routes/**/*.py"
---

# API Rules

- Keep route handlers thin.
- Validate request inputs at the boundary.
- Preserve existing error response format.
- Do not change response schemas without checking clients.
- Update tests when request or response behavior changes.
```

---

## `.claude/rules/testing.md` Template

```md
---
paths:
  - "**/*test*"
  - "**/tests/**"
---

# Testing Rules

- Do not delete or weaken tests to make failures pass.
- Add or update tests when behavior changes.
- Prefer the smallest relevant test first.
- Use existing fixtures and helpers.
- Do not use real user data in tests.
```

---

## `.claude/rules/security.md` Template

```md
---
paths:
  - "**/auth/**"
  - "**/security/**"
  - "**/permissions/**"
  - "**/*auth*"
---

# Security Rules

- Be careful with authentication, authorization, and permission logic.
- Do not bypass validation, middleware, or access checks.
- Do not log secrets, tokens, credentials, or sensitive data.
- Do not weaken security behavior unless explicitly requested.
- Explain risk clearly when changing security-sensitive code.
```

---

## `.claude/rules/database.md` Template

```md
---
paths:
  - "**/models/**"
  - "**/schemas/**"
  - "**/migrations/**"
  - "**/*migration*"
---

# Database and Schema Rules

- Check all references before renaming or removing fields.
- Do not create destructive migrations without explicit approval.
- Explain backward compatibility impact.
- Update fixtures and tests when schema behavior changes.
- Do not change stored data formats without migration planning.
```

---

## `.claude/rules/generated.md` Template

```md
---
paths:
  - "**/generated/**"
  - "**/*.generated.*"
  - "**/dist/**"
  - "**/build/**"
---

# Generated File Rules

- Do not edit generated files directly.
- Find and edit the source file or generator instead.
- If generated files must be updated, run the appropriate generation command.
- Do not commit build artifacts unless this project intentionally tracks them.
```

---

## `CLAUDE.local.md` Design

Use `CLAUDE.local.md` for local, personal, or machine-specific information.

This file should usually be ignored by git.

### Good content for `CLAUDE.local.md`

```md
# Local Claude Notes

## Local Commands
- Run local backend: `[command]`
- Run local frontend: `[command]`

## Local Environment
- Local database name: `[name]`
- Local test data path: `[path]`

## Personal Workflow
- Prefer running `[command]` before final verification.
- Use `[tool]` for local debugging.
```

### Do not put in `CLAUDE.local.md`

* Real secrets
* API keys
* Passwords
* Production credentials
* Private user data

Even local files should avoid storing sensitive values.

---

## Information Placement Checklist

When deciding where to place a rule, ask:

1. Does this apply to the whole repo?

   * Yes → root `CLAUDE.md`

2. Does this apply only to one folder or subsystem?

   * Yes → folder-level `CLAUDE.md`

3. Does this apply to specific file patterns across folders?

   * Yes → `.claude/rules/*.md`

4. Is this personal or machine-specific?

   * Yes → `CLAUDE.local.md`

5. Is this long, historical, or not directly useful for coding?

   * Yes → do not put it in `CLAUDE.md`

---

## When to Split a `CLAUDE.md`

Split a large `CLAUDE.md` when:

* It exceeds roughly 200 lines.
* It contains many folder-specific rules.
* It mixes frontend, backend, database, and deployment rules together.
* Claude often follows irrelevant rules for unrelated tasks.
* Rules conflict with each other.
* The same section keeps growing with exceptions.

Split by:

* subsystem
* file pattern
* risk area
* verification workflow

---

## When Not to Split

Do not split when:

* The project is small.
* The instruction is global.
* Splitting would create many tiny files with repeated content.
* The rules are not stable yet.
* The team will not maintain the files.

Unmaintained `CLAUDE.md` files are worse than missing ones.

---

## Quality Criteria for Good `CLAUDE.md` Files

A good `CLAUDE.md` is:

* Short
* Accurate
* Specific
* Actionable
* Easy to update
* Focused on code navigation and safe modification
* Clear about verification
* Clear about what not to do

A bad `CLAUDE.md` is:

* Too long
* Duplicative
* Outdated
* Full of generic advice
* Full of product marketing language
* Mixed with unrelated personal preferences
* Conflicting across different levels
* Missing actual commands

---

## Common Anti-Patterns

Avoid these patterns:

### 1. One huge root file

Problem:
Claude receives too much irrelevant context.

Better:
Keep root concise and move subsystem rules into folder-level files.

### 2. Repeating the same rule everywhere

Problem:
Rules become harder to maintain and may drift.

Better:
Put global rules only in root. Put local exceptions in folder-level files.

### 3. Vague instructions

Bad:
“Write clean code.”

Better:
“Follow existing service/repository separation. Keep route handlers thin.”

### 4. Invented commands

Bad:
Adding commands that are not confirmed by project files.

Better:
Mark uncertain commands as `Needs confirmation`.

### 5. Outdated architecture notes

Problem:
Claude may follow old patterns.

Better:
Remove outdated notes or mark them clearly as legacy.

### 6. Mixing personal preferences with project rules

Problem:
Team-level guidance becomes polluted.

Better:
Put personal preferences in `CLAUDE.local.md`.

### 7. Treating generated files as editable

Problem:
Claude edits output files instead of sources.

Better:
Add generated file rules.

---

## Recommended Workflow for Creating the Hierarchy

When asked to design `CLAUDE.md` files for a project, Claude should follow this process:

1. Inspect the repository structure.
2. Identify major subsystems.
3. Identify project commands from existing files.
4. Identify main entry points.
5. Identify risky areas:

   * API contracts
   * database schemas
   * authentication and permissions
   * external integrations
   * generated files
   * compliance-sensitive logic
6. Decide whether root-only guidance is enough.
7. If needed, propose folder-level `CLAUDE.md` files.
8. If needed, propose `.claude/rules` files.
9. Mark uncertain information as `Needs confirmation`.
10. Keep every file concise and non-duplicative.

---

## Output Format When Designing a CLAUDE.md Hierarchy

When Claude designs a hierarchy, it should return:

```text
Recommended structure:
- CLAUDE.md
- backend/CLAUDE.md
- frontend/CLAUDE.md
- .claude/rules/api.md
- .claude/rules/testing.md

Reasoning:
- Root file contains global project map and commands.
- Backend file contains service/API/database rules.
- Frontend file contains UI/API-client/type rules.
- API rule applies to route files across backend.
- Testing rule applies to all test files.

Files to create:
1. `CLAUDE.md`
2. `backend/CLAUDE.md`
3. `frontend/CLAUDE.md`
4. `.claude/rules/api.md`
5. `.claude/rules/testing.md`

Needs confirmation:
- Exact test command
- Exact build command
- Whether generated files are committed
- Whether database migrations are managed manually or automatically
```

---

## Final Rule

The best `CLAUDE.md` hierarchy is not the most detailed one.

The best hierarchy is the smallest set of accurate, scoped, and maintainable instructions that helps Claude safely understand and modify the project.
