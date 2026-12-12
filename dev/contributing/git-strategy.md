# Git Strategy for AI-Assisted Development

## Branch Hierarchy

```
dev (protected)              # Integration line, PR only
├── feature/NNN-<slug>       # 1:1 with specs/NNN-<slug>/ (one spec)
│   ├── task/<TNNN-slug>     # 1:1 with a task ID in tasks.md (squashed)
│   └── div/<topic>          # Feature-level diversion
└── task/<item>              # Small standalone changes (direct PR to dev)

div/*                        # Dev-level diversions (cross-feature fixes)
```

## Branch Scope and Merge Style

| Branch | Based on | Merges to | How |
|--------|----------|-----------|-----|
| `task/*` (standalone) | `dev` | `dev` | PR (squash) |
| `task/*` (in feature) | `feature/*` | `feature/*` | Squash merge |
| `feature/NNN-<slug>` | `dev` | `dev` | PR (1-several commits) |
| `div/*` (feature-level) | `feature/*` | `feature/*` | Squash merge |
| `div/*` (dev-level) | `dev` | `dev` | PR (squash) |
| `release/X.Y.x` | tag `vX.Y.0` | `main` | PR (merge commit); see [Patch Releases](#patch-releases-and-backports) |

**`dev` is protected**: Always use PR to merge.

## Mapping to Spec Artifacts

`specs/NNN-<slug>/tasks.md` contains the task breakdown:

```markdown
## Phase 1: Setup
- [ ] T001 Create module skeleton in packages/.../kit/review/
- [ ] T002 [P] Add CLI entry in kit/review/__main__.py
```

**Workflow**:
1. `feature/NNN-<slug>` branch for the spec (spec.md, plan.md, tasks.md
   committed here first)
2. `task/<TNNN-slug>` branch for each task (e.g. `task/T001-module-skeleton`)
3. Complete task → mark `[X]` in tasks.md → squash-merge to `feature/*`
4. All tasks done → spec-reviewer check → PR `feature/*` to `dev`

Spec artifacts are permanent and merge with the feature. **Do not delete
them before PR** (this replaces the old COMMUNICATION.*.md convention,
which required deletion).

## Diversion Protocol

Diversions can be feature-level or dev-level. **Never branch div/* from task/***.

If you need a diversion while working on a task, checkpoint the task first,
then create the diversion from the appropriate base (feature/* or dev).

**Feature-level** (affects only this feature):
```bash
git switch -c div/<topic>-YYYYMMDD-HHMM feature/<name>
# ... fix ...
git switch feature/<name>
git merge --squash div/<topic>-...
git commit -m "refactor: <topic>"
git switch task/<item>
git rebase feature/<name>
```

**Dev-level** (affects multiple features, needs PR to dev):
```bash
git switch -c div/<topic>-YYYYMMDD-HHMM dev
# ... fix ...
# Create PR to dev, merge
git switch feature/<name>
git rebase dev
git switch task/<item>
git rebase feature/<name>
```

**Before any diversion**: checkpoint commit on current branch, and note the
diversion in the feature's tasks.md.

## Release Cadence

Work reaches users only through PyPI, so `dev` and `main` must not stall
behind long-running features.

- **`dev`: every few days.** Prefer small PRs that land soon over a feature
  branch that holds work for weeks.
- **`main`: about every two weeks.** Open a release PR `dev` → `main` that
  bumps `version` in `packages/shinymap/python/pyproject.toml` (drop `-dev`)
  and adds a CHANGELOG entry. On merge, `tag-on-merge.yml` tags `vX.Y.Z` and
  `python-publish.yml` publishes to PyPI. Then set `dev` back to the next
  `-dev` version.
- **Do not hold a release for an unfinished feature.** It ships in a later
  release. Patch releases (`0.3.1`, `0.3.2`, ...) are fine while pre-1.0.
- After a release, check that the version appears on PyPI; a tag alone does
  not mean it was published.
- **shinymapjp** is published by the same workflow, on shinymap's tag. Bump its
  `version` (`packages/shinymapjp/python/pyproject.toml` and `__version__`) in the
  release PR when it has changed since its last release; an unchanged version is
  skipped on upload. Check both packages on PyPI.

## Patch Releases and Backports

Once `dev` carries work for the next minor version, a patch release
(`X.Y.1`, `X.Y.2`, ...) cannot come from `dev`. It comes from
`release/X.Y.x`, a branch cut from the `vX.Y.0` tag and kept until `X.(Y+1).0`
ships.

1. **Fix on `dev` first.** A bug fix is a normal PR to `dev`. If it should
   also ship in the patch, label the PR `backport-X.Y`. Only small fixes that
   change no documented behavior go to a patch; a fix that makes previously
   accepted code raise is a judgement call the maintainer makes, and the
   CHANGELOG says so.
2. **Backport.** Cherry-pick the squashed commit onto `release/X.Y.x` with
   `git cherry-pick -x` (records the original commit) on a branch, and open a
   PR into `release/X.Y.x`. If the fix touched JS, regenerate the bundle with
   `make build` rather than resolving conflicts in `shinymap.global.js`. If
   the code around the fix has already changed on `dev`, write the fix again
   for `X.Y` in its own PR.
3. **Release.** On `release/X.Y.x`, bump the version to `X.Y.Z` (same files as
   a normal release) and add the `[X.Y.Z]` CHANGELOG section. Open a PR
   `release/X.Y.x` → `main`, merge it with a merge commit; `tag-on-merge.yml`
   tags and publishes as usual.
4. **Sync back.** Open a PR `main` → `dev`. Keep `dev`'s `-dev` version, and
   move the backported entries from `[Unreleased]` into the `[X.Y.Z]` section.

While `dev` still holds nothing for the next minor version, the patch can be
released from `dev` as a normal release (set the version to `X.Y.Z`, then back
to the next `-dev`).

## Non-Negotiable Rules

1. **Never edit `dev` directly** - always use a branch and PR
2. **Spec artifacts before implementation** - no feature branch without
   specs/NNN-<slug>/ (spec.md approved by user)
3. **Ask user for review before committing**
4. **Checkpoint before diversion**
5. **One intent per commit**
6. **Tasks squash to single commit**
7. **Mark tasks `[X]` in tasks.md in the same commit as the implementation**
8. **PR to merge into `dev`**

## Command Reference

```bash
# Start feature (planning session)
git switch -c feature/NNN-<slug> dev
# ... create specs/NNN-<slug>/{spec,plan,tasks}.md via /speckit-* ...

# Start task (implementation session)
git switch -c task/<TNNN-slug> feature/NNN-<slug>

# Complete task (in feature)
git switch feature/NNN-<slug>
git merge --squash task/<TNNN-slug>
git commit -m "feat: <task summary> (TNNN)"

# Complete feature (PR)
# Push feature/NNN-<slug>, create PR to dev

# Start standalone task
git switch -c task/<item> dev
```

## Rule of Thumb

- **feature/NNN-slug = one spec directory**
- **task/* = one tasks.md item, squashed**
- **Checkpoint before leaving any branch**
- **PR to merge into dev**
