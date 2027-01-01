#!/bin/bash
# One run of one job:  bash run.sh WORK_FOLDER JOB with|without NUMBER
# Run prepare.py first. Needs Claude Code, signed in, and a Python with numpy and rasterio first on the PATH.
# Keep WORK_FOLDER outside this repository and outside your home folder, such as /tmp/tellgis-benchmark: the run
# can't read /Users or /home, nor this repository, the other runs or the answers. Each run costs about $0.20.
set -eu
[ $# -eq 4 ] || { sed -n 2,5p "$0"; exit 2; }
here=$(cd "$(dirname "$0")" && pwd -P); repo=$(dirname "$here")
mkdir -p "$1/runs"; work=$(cd "$1" && pwd -P); job=$2; condition=$3; id=$job-$condition-$4; run=$work/runs/$id
[ -d "$work/jobs/$job" ] || { echo "no job $job in $work/jobs: run prepare.py first"; exit 2; }
[ ! -e "$run" ] || { echo "$run already exists: choose another number"; exit 2; }
mkdir -p "$run"; cp -R "$work/jobs/$job/data" "$run/data"
if [ "$condition" = with ]; then mkdir -p "$run/.claude/skills"; cp -R "$repo/skills/tellgis" "$run/.claude/skills/tellgis"; fi

prompt=$(python3 - "$here/jobs.json" "$job" <<'PY'
import json, sys
question, answer = json.load(open(sys.argv[1], encoding="utf-8"))[sys.argv[2]].split("|")
print(f"{question}\n\nNobody can answer questions during this job, so make reasonable choices and say what you assumed. "
      f"Keep the final message short and end it with one line in exactly this form:\n{answer}")
PY
)
settings=$(python3 - "$repo" "$work/jobs" <<'PY'
import json, os, sys
python = os.path.realpath(sys.base_prefix)
print(json.dumps({"sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False,
                              "filesystem": {"denyRead": [*sys.argv[1:], "/Users", "/home"], "allowRead": [python]}}}))
PY
)
cd "$run"
env -u CLAUDECODE -u CLAUDE_CODE_ENTRYPOINT claude -p "$prompt" --model "${MODEL:-claude-sonnet-5-6}" \
  --setting-sources project --strict-mcp-config --settings "$settings" --permission-mode acceptEdits \
  --tools "Bash,Read,Write,Edit,Glob,Grep,Skill" --max-budget-usd 1.5 --no-session-persistence \
  --output-format stream-json --verbose < /dev/null > "$work/runs/$id.jsonl" 2> "$work/runs/$id.err" || true
echo "$id finished: $work/runs/$id.jsonl"
