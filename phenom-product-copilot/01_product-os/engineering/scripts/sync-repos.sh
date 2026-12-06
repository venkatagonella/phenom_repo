#!/usr/bin/env bash
# Clones any repo in repos.yaml that isn't present yet, and updates any that
# already exist. Read-only usage assumption: this workspace never pushes back
# to these repos.
#
# Usage:
#   ./sync-repos.sh                  # sync everything in repos.yaml
#   ./sync-repos.sh --only hrm       # only entries whose name/path matches "hrm"
#   ./sync-repos.sh --dry-run        # show what would happen, change nothing
#   ./sync-repos.sh --list           # list registered repos and exit
#
# A single repo failing (no access, bad branch, network) is reported and
# skipped — it does not abort the rest of the run.

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENGINEERING_ROOT="$(dirname "$SCRIPT_DIR")"
REPOS_ROOT="$ENGINEERING_ROOT/repos"
CONFIG_FILE="$SCRIPT_DIR/repos.yaml"

# Fail fast instead of blocking on a passphrase or host-key prompt — an
# interactive prompt in a 79-repo loop looks like a hang.
export GIT_TERMINAL_PROMPT=0
export GIT_SSH_COMMAND="${GIT_SSH_COMMAND:-ssh -o BatchMode=yes -o ConnectTimeout=15}"

ONLY_FILTER=""
DRY_RUN=false
LIST_ONLY=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --only)    ONLY_FILTER="${2:-}"; shift 2 ;;
    --only=*)  ONLY_FILTER="${1#*=}"; shift ;;
    --dry-run) DRY_RUN=true; shift ;;
    --list)    LIST_ONLY=true; shift ;;
    -h|--help)
      sed -n '2,14p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
      exit 0 ;;
    *)
      echo "Unknown option: $1 (try --help)" >&2
      exit 2 ;;
  esac
done

if [[ ! -f "$CONFIG_FILE" ]]; then
  echo "No repos.yaml found at $CONFIG_FILE" >&2
  exit 1
fi

cloned=0 updated=0 skipped=0 failed=0
declare -a FAILED_REPOS=()

# Minimal parser for the constrained repos.yaml format (list of
# name/url/path/branch entries). Not a general YAML parser.
name="" url="" path="" branch=""

reset_entry() { name="" url="" path="" branch=""; }

# Resolve the branch to read. A plain name is used as is. "latest:<prefix>"
# picks the newest monthly release branch on the remote, for teams that cut
# one branch per release (e.g. latest:release -> releaseNov26; also accepts
# releaseSept2025, releaseJuly26). Prints nothing if no branch matches.
resolve_branch() {
  local url="$1" want="$2"
  if [[ "$want" != latest:* ]]; then
    echo "$want"
    return 0
  fi
  local prefix="${want#latest:}"
  git ls-remote --heads "$url" 2>/dev/null \
    | sed 's#.*refs/heads/##' \
    | awk -v p="$prefix" '
        BEGIN { split("jan feb mar apr may jun jul aug sep oct nov dec", m, " ")
                for (i = 1; i <= 12; i++) idx[m[i]] = i; best = 0 }
        index($0, p) == 1 {
          rest = substr($0, length(p) + 1)
          if (rest !~ /^[A-Za-z]+[0-9][0-9]([0-9][0-9])?$/) next
          mon = tolower(substr(rest, 1, 3)); if (!(mon in idx)) next
          yr = rest; sub(/^[A-Za-z]+/, "", yr); if (length(yr) == 2) yr = "20" yr
          key = yr * 100 + idx[mon]
          if (key > best) { best = key; name = $0 }
        }
        END { if (name != "") print name }'
}

# Fetch only the branch we read, check it out and fast-forward it. Fetching a
# single explicit refspec works in single-branch clones and is not tripped up
# by remote branches whose names differ only in case (they collide on macOS
# and make a plain `git fetch` / `git pull` fail).
sync_branch() {
  local target="$1" want="$2"
  if ! git -C "$target" fetch --quiet origin "+refs/heads/$want:refs/remotes/origin/$want" 2>/dev/null; then
    echo "    ! could not fetch branch '$want'"
    return 1
  fi
  local current
  current="$(git -C "$target" rev-parse --abbrev-ref HEAD 2>/dev/null)"
  if [[ "$current" != "$want" ]]; then
    echo "    branch: $current -> $want"
    if ! git -C "$target" checkout --quiet -B "$want" "origin/$want" 2>/dev/null; then
      echo "    ! checkout failed (local changes?) — left as is"
      return 1
    fi
  elif ! git -C "$target" merge --ff-only --quiet "origin/$want" 2>/dev/null; then
    echo "    ! fast-forward failed (local changes or diverged) — left as is"
    return 1
  fi
  echo "    on $want @ $(git -C "$target" log -1 --format='%h %cs')"
}

process_entry() {
  [[ -n "$name" && -n "$url" && -n "$path" ]] || return 0

  if [[ -n "$ONLY_FILTER" && "$name" != *"$ONLY_FILTER"* && "$path" != *"$ONLY_FILTER"* ]]; then
    return 0
  fi

  if [[ "$LIST_ONLY" == true ]]; then
    printf '  %-32s %s%s\n' "$name" "$path" "${branch:+  (branch: $branch)}"
    return 0
  fi

  local target="$REPOS_ROOT/$path"

  if [[ "$DRY_RUN" == true ]]; then
    if [[ -d "$target/.git" ]]; then
      echo "would update  $name${branch:+  [$branch]}"
    else
      echo "would clone   $name -> $path${branch:+  [$branch]}"
    fi
    return 0
  fi

  if [[ -d "$target/.git" ]]; then
    echo "-> Updating $name ($path)"
    # Keep origin in line with repos.yaml (e.g. the 2026 move of Bitbucket
    # SSH from bitbucket.org to ssh.bitbucket.org).
    if [[ "$(git -C "$target" remote get-url origin 2>/dev/null)" != "$url" ]]; then
      git -C "$target" remote set-url origin "$url"
    fi
    local want
    if [[ -n "$branch" ]]; then
      want="$(resolve_branch "$url" "$branch")"
    else
      want="$(git -C "$target" rev-parse --abbrev-ref HEAD 2>/dev/null)"
    fi
    if [[ -z "$want" ]]; then
      echo "    ! no remote branch matches '$branch'"
      FAILED_REPOS+=("$name (branch $branch)")
      failed=$((failed + 1))
      return 0
    fi
    if sync_branch "$target" "$want"; then
      updated=$((updated + 1))
    else
      FAILED_REPOS+=("$name (branch $want)")
      failed=$((failed + 1))
    fi
  else
    local want=""
    [[ -n "$branch" ]] && want="$(resolve_branch "$url" "$branch")"
    echo "-> Cloning $name into $path${want:+  [$want]}"
    mkdir -p "$(dirname "$target")"
    local -a clone_args=(clone --quiet)
    [[ -n "$want" ]] && clone_args+=(--branch "$want")
    if git "${clone_args[@]}" "$url" "$target" 2>/dev/null; then
      cloned=$((cloned + 1))
    else
      # Retry without --branch: the pinned branch may have been renamed.
      if [[ -n "$want" ]] && git clone --quiet "$url" "$target" 2>/dev/null; then
        echo "    ! branch '$branch' not found — cloned default branch instead"
        FAILED_REPOS+=("$name (branch '$branch' missing, on default)")
        failed=$((failed + 1))
      else
        echo "    ! clone failed — check Bitbucket access for $name"
        rm -rf "$target" 2>/dev/null
        FAILED_REPOS+=("$name (clone)")
        failed=$((failed + 1))
      fi
    fi
  fi
}

if [[ "$LIST_ONLY" == true ]]; then
  echo "Registered repos${ONLY_FILTER:+ matching \"$ONLY_FILTER\"}:"
fi

while IFS= read -r line; do
  trimmed="$(echo "$line" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')"
  case "$trimmed" in
    "- name:"*)
      process_entry
      reset_entry
      name="$(echo "${trimmed#- name:}" | sed -e 's/^[[:space:]]*//' -e 's/^"//' -e 's/"$//')"
      ;;
    "url:"*)
      url="$(echo "${trimmed#url:}" | sed -e 's/^[[:space:]]*//' -e 's/^"//' -e 's/"$//')"
      ;;
    "path:"*)
      path="$(echo "${trimmed#path:}" | sed -e 's/^[[:space:]]*//' -e 's/^"//' -e 's/"$//')"
      ;;
    "branch:"*)
      branch="$(echo "${trimmed#branch:}" | sed -e 's/^[[:space:]]*//' -e 's/^"//' -e 's/"$//')"
      ;;
  esac
done < "$CONFIG_FILE"
process_entry

[[ "$LIST_ONLY" == true || "$DRY_RUN" == true ]] && exit 0

total=$((cloned + updated + failed))
if [[ "$total" -eq 0 ]]; then
  echo "Nothing matched${ONLY_FILTER:+ filter \"$ONLY_FILTER\"}. Add entries to $CONFIG_FILE or check the filter."
  exit 0
fi

echo ""
echo "Done. $cloned cloned, $updated updated, $failed failed."
if [[ "$failed" -gt 0 ]]; then
  echo ""
  echo "Needs attention:"
  for r in "${FAILED_REPOS[@]}"; do
    echo "  - $r"
  done
  echo ""
  echo "Most common cause is missing Bitbucket access. Ask in #rx-eng for read"
  echo "access to the repos above, then re-run: ./sync-repos.sh --only <name>"
fi
echo ""
echo "Reminder: use index/ (taxonomy -> capability-map -> domain file) to pick"
echo "which repos to read. Never edit anything under repos/."
