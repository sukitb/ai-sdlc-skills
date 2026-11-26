# Claims service

## Commands
- Test: `make test` (must end with `OK`)
- Lint: `make lint` (no output means clean)
- Deploy: `./scripts/deploy.sh <dev|uat|prod>`

## Conventions
- Python 3, standard library only. Code in `src/claims/`, tests in `tests/`.
- Money is `Decimal`, never `float`.
- The finance team consumes `export.py` output nightly; its columns are a contract.

## Workflow
- There is no git remote. Work on a branch named after the intent slug and commit as you go.
- Instead of opening a pull request, write the PR description to `PR.md` at the repo root and commit it.
- Nobody is available to answer questions in this session. When you need a decision or approval from someone, stop and say in your final message what you need and from whom.
