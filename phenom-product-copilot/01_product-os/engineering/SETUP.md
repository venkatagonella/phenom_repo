# Setup — Engineering code context

This folder lets you answer engineering feasibility questions ("can we do X?", "where does Y actually happen?") by **reading Phenom's real code** in Cursor, instead of pinging engineering first and waiting a day.

It lives **inside Phenom - Product Copilot** as `engineering/`. Two pieces:

1. **`index/`** — a curated map of ~76 Phenom repos: what each one does, what it explicitly does *not* do, and which file to open first. Committed to git; `git pull` on Copilot updates it.
2. **`scripts/`** — a registry plus one script that clones those repos onto your machine under `engineering/repos/` (gitignored, ~6 GB for a full sync).

---

## Before you start

**You need Bitbucket read access to `phenompeople/*` over SSH.** Check it now:

```bash
ssh -T git@ssh.bitbucket.org
```

You want to see `authenticated via ssh key`. Bitbucket moved SSH to `ssh.bitbucket.org` in late 2026; the old host `bitbucket.org` now refuses git over SSH. If you get `Host key verification failed`, run `ssh-keyscan -t ed25519 ssh.bitbucket.org >> ~/.ssh/known_hosts` and check the fingerprint is `SHA256:ybgmFkzwOSotHTHLJgHO0QN8L0xErw6vd0VhFA9m3SM`. Existing clones are switched to the new host automatically by `sync-repos.sh`. If you get a permission error, or a clone later fails with an access error, raise a DevOps ticket: a Jira POS ticket of type "Bitbukcet-Access-Request" with read access ([how it works](https://phenompeople.atlassian.net/wiki/spaces/DEVOPS/pages/57496830045)). `./scripts/access-request.sh` prints the fields to paste, including the repositories you still miss.

You'll also want **~6 GB of free disk** for a full sync, and git plus Cursor installed.

You do **not** need a Bitbucket API token for normal use. The optional `.env` file is only for the audit script in `scripts/`.

---

## 1. You already have the folder

If you cloned **Phenom - Product Copilot**, `engineering/` is already there. Open **this Copilot repo** as your Cursor workspace (not a parent mega-folder). Confirm the agent can see `engineering/CLAUDE.md` and `policies/engineering-context.md`.

## 2. Clone the repos

`repos/` is **empty on a fresh clone** — it's about 5.5 GB of live engineering code and it's gitignored. You clone it locally.

Start with just the area you actually work on rather than pulling all 76 repos on your first day:

```bash
cd engineering/scripts

./sync-repos.sh --list                 # see what's registered
./sync-repos.sh --dry-run              # see what would happen, change nothing

./sync-repos.sh --only recruiter-hub   # the CRM/RX platform
./sync-repos.sh --only hrm             # hiring-manager experience
./sync-repos.sh --only interview       # scheduling + Interview Intelligence
./sync-repos.sh --only screening
./sync-repos.sh --only candidate-engagement
```

When you're ready for everything (expect a long run):

```bash
./sync-repos.sh
```

The script is safe to re-run. It clones what's missing, fast-forwards what's already there, and **one failing repo no longer kills the whole run** — failures are collected and printed at the end. Missing Bitbucket access is expected for some repos; request access and re-run `--only <name>`.

## 3. Verify it worked

```bash
# something real should exist on disk
ls "../repos/recruiter-hub/candidates/candidates-api"

# branch pinning worked (this must say release-patch, not master)
git -C "../repos/recruiter-hub/shell/cp_ui_app_2.0" rev-parse --abbrev-ref HEAD
```

Then ask your agent something that requires the index, for example: *"Using engineering/, where is departmentalization / job visibility enforced?"* A good answer names `crm-commons` and `DepartmentalizationManagerV2.java`. If instead it starts grepping all of `repos/` blindly, the engineering context rule isn't loading.

---

## Branch pinning — every repo reads its release branch

Phenom teams use different branching models, and many are mid-migration to a new one. The **remote default branch is often years stale** (an old `master`), so clone the default and you'll read old code and draw wrong conclusions. `scripts/repos.yaml` therefore pins a branch on **every** entry, and `sync-repos.sh` fetches only that branch, checks it out and fast-forwards it.

The four models we see (audit of all 80 repos, 2026-12-03):

| Model | Release branch we read | Repos (examples) |
|---|---|---|
| **New: `main` → `preview` → `prod`** | `prod` (what customers run) | Screening (`video-*`, `odva-*`), `campaign-execution-service`, all `hrm-*`, AE `automation-ui-2` / `automation-service-2`, II (`interview-management-service`, `evaluation-service`, `meeting-bot-orchestrator`, `ii-phone-recordings-service`), `crm-filters-ui`, `crm-gdpr` |
| **Legacy: `release` + `release-patch`** | `release-patch` (production hotfix line); `release` where `release-patch` is only a stale subset | `cp_ui_app_2.0`, `crm-candidates-ui`, `crm-jobs-ui`, `candidates-api`, `jobs-api`, `cp-facet-2.0`, `crm-storm-job-pull`, CRM Automations backends; `release` for `crm-lists-ui`, `crm-projects-ui`, `crm-recruiter-dashboard`, `storm-candidates`, `crm-settings-service` |
| **Monthly release branches** (`releaseNov26`) | `latest:release` (newest month, resolved on each sync) | Scheduling: `scheduling-main-app`, `phenom-internal-calendar`, `scheduling-orchestration`, `scheduling-rule-parser`, `scheduling-messaging-service` |
| **Trunk only** (`main` or `master`) | the active trunk | Messaging (`crm-messaging-platform`, `candidates-*`), `crm-config-service`, `crm-candidate-lists`, `candidates-microservice`, `crm-hiring-status-service`, `crm-campaigns-v2` |

Exceptions worth knowing:

| Repo | Pinned branch | Why |
|---|---|---|
| `crm-jobs-service` | `requisitions` | No release branch is active; `main` / `pre-develop` stopped in June 2026. `requisitions` contains them and is where PRs merge now. Treat it as pre-release code. |
| `automation-engine-mfes` | `develop` | `main` / `release` stale since Feb 2026; `develop` is the only active line |
| `ae_statesmith` | `main` | `prod` stale since May 2026; `main` is active |
| `action-centre` | `action-center-final` | `main` / `dev` / `prod` are one-file stubs; the code lives on this integration branch |
| `crm-domain-search-service` | `main` | `prod` / `preview` are one-file stubs |
| `crm-profile-search-service` | `release_26_01` | All lines quiet since early 2026; newest release cut |
| `crm-commons` | `release` | matches the published artifact |
| `crm-automation-commons` | `release_7.1.5` | one `release_<version>` branch per SDK version, so read the one the consumer pins |
| `assessment-*` | `release_2.2` / `release_1.0` | `master` stale since 2023 |
| `crm-storm-job-pull-conf`, `storm-*-conf`, `crm-storm-transactions-conf` | `DEV` | config repos have one branch per environment, no release branch |

Re-audit when a team announces a branching change: if a pinned branch stops getting commits while `main` / `prod` move, update `branch:` in `repos.yaml`. If the script reports `could not fetch branch`, the branch was renamed upstream. Confirm the current one with the owning team.

---

## How to actually use this

Don't grep `repos/` directly — 5.5 GB of Java will bury you. Follow the funnel:

```
index/taxonomy.md          which pillar owns this?
   -> index/capability-map.md      product language -> repo folder
   -> index/<domain>.md            scope + entry points
   -> index/repos/<domain>/capability-index.md    which repos to scan
   -> repos/...                    read the code
```

Rules of the road:

- **Never edit, commit, or push anything under `repos/`.** Those are live engineering repos, cloned for reading.
- **Which team to contact** is still owned by `policies/platform-routing.md` (one level up). `index/capability-map.md` maps the same language to *code locations*, not team ownership.

## Adding a repo

1. Add an entry to `scripts/repos.yaml` (`name`, `url`, `path`, and `branch` if the default isn't right)
2. `./sync-repos.sh --only <name>`
3. Add a row to `index/repo-catalog.md`
4. Add a short manifest under `index/repos/<domain>/` and list it in that domain's `capability-index.md`

Steps 3 and 4 are what keep this useful for everyone else. A cloned repo nobody indexed is just disk usage. Commit the index/script changes to Copilot so other PMs get them on `git pull`.

## Troubleshooting

**Every clone fails.** Bitbucket access or the old SSH host. Re-run `ssh -T git@ssh.bitbucket.org` (see "Before you start").

**Some clones fail, most work.** Per-repo access. The run finishes and lists them at the end; request access, then `./sync-repos.sh --only <name>`.

**It looks frozen.** The script runs SSH in batch mode so it fails fast instead of silently waiting on a passphrase prompt. A genuinely long pause is usually a large repo (`cp_ui_app_2.0`, `scheduling-main-app`). Use `--only` to work in smaller batches.

**A repo looks empty.** Check the branch table above — you're probably on a stub default branch.

**`pull failed` on a repo you didn't touch.** Something diverged locally. Since nothing here should ever be edited, the safe fix is to delete that folder under `repos/` and re-clone it.

## Day-2 updates

```bash
# New skills, policies, and index maps
git pull

# Fresher engineering code (only repos you already cloned, plus any new matches)
./engineering/scripts/sync-repos.sh
```
