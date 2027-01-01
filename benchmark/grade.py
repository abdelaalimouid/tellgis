"""Grades final answers with the rules of PROTOCOL.md.

    python grade.py                grades the published answers, final_messages.jsonl
    python grade.py WORK_FOLDER    grades your own runs, made with run.sh
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PEOPLE_PER_WELL = json.loads((HERE / "answers.json").read_text(encoding="utf-8"))["wells"]["people_per_well"]
JOBS = ("midelt", "errachidia", "forest", "draa", "towns", "wells")
NUMBER = r"-?\d+(?:[.,]\d+)?"
STRAY_WELL = re.compile(r"outside|not (?:fall |lie |located )?(?:with)?in(?:side)? any|beyond|no commune|any commune|"
                        r"excluded well|nearest commune", re.I)


def number(text):
    return float(text.replace(",", "."))


def first(text):
    return number(re.search(NUMBER, text)[0])


def grade(job, message):
    """(passed, answer) for one final message."""
    plain = message.replace("*", "").replace("`", "")
    lines = re.findall(r"ANSWER:\s*(.+)", plain)
    if not lines:
        return False, "no answer"
    answer = lines[-1].strip()
    try:
        if job == "midelt":
            return abs(first(answer) - 0.169) <= 0.008, answer
        if job == "errachidia":
            return abs(first(answer) - 0.124) <= 0.008, answer
        if job == "forest":
            return 0.28 <= first(answer) <= 0.42 and "cloud" in message.lower(), answer
        if job == "towns":
            return abs(first(answer) - 38.4) <= 3, answer
        if job == "draa":
            y2010, y2024 = (number(re.search(rf"{y}\s*=\s*({NUMBER})", answer)[1]) for y in (2010, 2024))
            return abs(y2010 - 0.103) <= 0.008 and abs(y2024 - 0.108) <= 0.008, answer
        tail = plain[plain.rfind("ANSWER:"):]
        for name, right in PEOPLE_PER_WELL.items():
            found = re.search(re.escape(name) + r"\s*=\s*([\d.,\s]*\d)", tail)[1]
            value = re.sub(r"(?<=\d)[, ](?=\d{3}\b)", "", found)            # 2,056 is two thousand and fifty-six
            if abs(number(value) - right) > 0.01 * right + 0.6:
                return False, f"{name}: {value}"
        said = bool(STRAY_WELL.search(message))
        return said, "figures right" + ("" if said else ", stray well not mentioned")
    except (TypeError, ValueError) as e:
        return False, f"unreadable ({type(e).__name__}): {answer[:60]}"


def published():
    for line in (HERE / "final_messages.jsonl").read_text(encoding="utf-8").splitlines():
        m = json.loads(line)
        yield m["task"], m["condition"], int(m["run"]), m["final_message"], ""


def own_runs(work):
    for log in sorted((Path(work) / "runs").glob("*.jsonl")):
        job, condition, run = log.stem.split("-")
        events = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.startswith("{")]
        result = next((e for e in events if e.get("type") == "result"), {})
        opened = any(block.get("name") == "Skill" for e in events if e.get("type") == "assistant"
                     for block in e["message"]["content"])
        note = f"${result.get('total_cost_usd') or 0:.2f}, {(result.get('duration_ms') or 0) / 1000:.0f} s"
        yield job, condition, int(run), result.get("result") or "", note + ("" if opened or condition == "without"
                                                                             else ", skill not opened")


def main():
    passed = defaultdict(list)
    runs = own_runs(sys.argv[1]) if len(sys.argv) > 1 else published()
    for job, condition, run, message, note in sorted(runs, key=lambda r: (JOBS.index(r[0]), r[1] == "with", r[2])):
        ok, answer = grade(job, message)
        passed[job, condition].append(ok)
        print(f"{job:11s}{condition:8s}{run:3d}  {'pass' if ok else 'FAIL'}  {answer[:80]}  {note}".rstrip())
    print(f"\n{'':11s}{'alone':>10s}{'with tellgis':>15s}")
    for job in JOBS:
        alone, skill = passed[job, "without"], passed[job, "with"]
        print(f"{job:11s}{f'{sum(alone)} of {len(alone)}':>10s}{f'{sum(skill)} of {len(skill)}':>15s}")


if __name__ == "__main__":
    main()
