# Project Context

## Purpose
Build a pragmatic A-share (China mainland equities) quantitative research codebase.

Primary goals:
- Acquire and normalize A-share market data
- Explore factors/strategies in notebooks and scripts
- Backtest and evaluate strategies with reproducible results
- Keep the project lightweight, understandable, and iterative

## Tech Stack
- Python (uv-managed), src/ layout
- Data/analysis: pandas, numpy
- Visualization: matplotlib
- Data source: AkShare (A-share market data)
- Tooling: pytest, ruff
- Target Python: >=3.11 (uv may provision newer CPython in local env)

## Project Conventions

### Code Style
- Prefer small, readable modules with explicit names
- Use type hints for public functions and cross-module interfaces
- Follow ruff for linting/import sorting; line length 100
- Prefer pure functions for transforms (input df -> output df) when practical
- Keep I/O at boundaries (data ingestion / persistence modules)

### Architecture Patterns
- src/ layout:
  - src/quantify_stock/ for library code
  - tests/ for pytest tests
- Separate concerns:
  - ingestion: retrieving raw data (AkShare)
  - normalization: schema, types, calendars, adjustments
  - research: notebooks/scripts that import library functions
  - backtesting: strategy evaluation and metrics
- Prefer local, file-based storage first (Parquet/CSV) before adding services

### Testing Strategy
- Use pytest for unit tests and lightweight integration tests
- Keep tests deterministic (avoid network calls unless explicitly marked)
- Test shape/schema of dataframes (columns, dtypes, index) for stability
- Add smoke tests for critical imports and CLI entry points

### Git Workflow
- Default: feature branches off main, merge via PR (squash merge preferred)
- Commit messages: concise, optionally conventional (feat/fix/chore)
- Keep changes small and spec-driven when behavior changes

## Domain Context
- A-share identifiers: commonly 6-digit codes with exchange context (e.g., 000001, 600000)
- Trading calendar: CN holidays, suspensions, and limit-up/down rules can affect returns
- Corporate actions: splits/dividends require adjusted prices for research
- Data quality: missing days, symbol changes, and delisting events must be handled
- Timezone: Asia/Shanghai; daily bars represent trading days, not calendar days

## Important Constraints
- Do not commit secrets or credentials
- Avoid scraping patterns that violate upstream terms; respect rate limits
- Keep dependencies minimal; add heavier frameworks only when justified
- Ensure reproducibility: lock dependencies with uv.lock and pin important behaviors

## External Dependencies
- AkShare (data acquisition; upstream sources vary by endpoint)
