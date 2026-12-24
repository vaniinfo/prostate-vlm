"""Persistent local GPU job queue with machine-readable status.

    python scripts/run_queue.py run    --spec configs/queues/e1cv_v2.json [--detach]
    python scripts/run_queue.py status --spec configs/queues/e1cv_v2.json

* A job is **done** when a run directory ``outputs/runs/*_<job id>_*`` holds a
  ``results/results.json``. Done jobs are never re-run, so restarting the queue
  after an interruption only runs what is missing.
* Run directories without results (interrupted attempts) are kept and listed;
  a new attempt always creates a new run directory and a new log file
  ``<log_dir>/<job id>.attempt<N>.log`` - nothing is overwritten.
* Status is written atomically to ``outputs/queue/<name>.status.json`` (plus
  an append-only ``<name>.events.jsonl``) after every state change and every
  heartbeat, so another session can tell completed, running and interrupted
  jobs apart.
* Before each launch the free GPU memory is checked; the queue waits rather
  than starting a job that would not fit. Other processes are never stopped.
* Failed jobs are not retried automatically.
* ``--detach`` starts the runner as a detached background process so that it
  survives the end of the terminal session; its PID is in the status file.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
RUNS = ROOT / "outputs" / "runs"
QDIR = ROOT / "outputs" / "queue"


def now() -> str:
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def pid_alive(pid: int | None) -> bool:
    if not pid:
        return False
    try:
        import psutil

        return psutil.pid_exists(pid) and psutil.Process(pid).status() != "zombie"
    except Exception:  # noqa: BLE001
        return False


def gpu_free_gb() -> float | None:
    out = subprocess.run(
        ["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    try:
        return float(out.splitlines()[0]) / 1024
    except (ValueError, IndexError):
        return None


def run_dirs(job_id: str) -> tuple[list[Path], list[Path]]:
    """(completed, incomplete) run directories of a job, oldest first."""
    dirs = sorted(p for p in RUNS.glob(f"*_{job_id}_*") if p.is_dir())
    done = [p for p in dirs if (p / "results" / "results.json").is_file()]
    return done, [p for p in dirs if p not in done]


class Queue:
    def __init__(self, spec_path: Path):
        self.spec_path = spec_path
        raw = spec_path.read_bytes()
        self.spec = json.loads(raw)
        self.spec_sha = hashlib.sha256(raw).hexdigest()[:16]
        self.name = self.spec["name"]
        self.status_path = QDIR / f"{self.name}.status.json"
        self.events_path = QDIR / f"{self.name}.events.jsonl"
        self.log_dir = ROOT / self.spec["log_dir"]
        QDIR.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.status = self._load()

    # -------------------------------------------------------------- state
    def _load(self) -> dict:
        if self.status_path.is_file():
            st = json.loads(self.status_path.read_text("utf-8"))
        else:
            st = {"queue": self.name, "jobs": {}}
        st["spec"] = str(self.spec_path.relative_to(ROOT)).replace("\\", "/")
        st["spec_sha256_16"] = self.spec_sha
        for j in self.spec["jobs"]:
            st["jobs"].setdefault(j["id"], {"state": "pending", "attempts": []})
        return st

    def event(self, **kw) -> None:
        with self.events_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"time_utc": now(), **kw}) + "\n")

    def save(self) -> None:
        self.status["updated_utc"] = now()
        counts: dict[str, int] = {}
        for j in self.status["jobs"].values():
            counts[j["state"]] = counts.get(j["state"], 0) + 1
        self.status["counts"] = counts
        tmp = self.status_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.status, indent=1), encoding="utf-8")
        tmp.replace(self.status_path)

    def reconcile(self) -> None:
        """Bring the status in line with what is on disk and which PIDs live."""
        runner_alive = pid_alive(self.status.get("runner_pid"))
        for jid, j in self.status["jobs"].items():
            done, incomplete = run_dirs(jid)
            j["incomplete_run_dirs"] = [p.name for p in incomplete]
            for a in j["attempts"]:
                if a.get("state") == "running" and not pid_alive(a.get("pid")):
                    a["state"] = "interrupted"
                    a.setdefault("finished_utc", None)
            if done:
                j["state"] = "done"
                j["completed_run_dir"] = done[-1].name
            elif any(a.get("state") == "running" for a in j["attempts"]):
                j["state"] = "running"
            elif j["attempts"] and j["attempts"][-1].get("state") == "failed":
                j["state"] = "failed"
            elif incomplete:
                j["state"] = "interrupted"
            else:
                j["state"] = "pending"
        self.status["runner_alive"] = runner_alive

    # -------------------------------------------------------------- run
    def _next_log(self, jid: str) -> Path:
        # Logs written before this runner existed keep their names (e.g.
        # e1cv-adc-s42.log); queue attempts are numbered and never reuse a file.
        n = 1
        while (self.log_dir / f"{jid}.attempt{n}.log").exists():
            n += 1
        return self.log_dir / f"{jid}.attempt{n}.log"

    def launch(self, jid: str, cmd: list[str]) -> dict:
        log = self._next_log(jid)
        fh = log.open("w", encoding="utf-8")
        p = subprocess.Popen(
            [str(PY), "-X", "utf8", *cmd], cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT
        )
        a = {
            "attempt": len(self.status["jobs"][jid]["attempts"]) + 1,
            "state": "running",
            "pid": p.pid,
            "log": str(log.relative_to(ROOT)).replace("\\", "/"),
            "started_utc": now(),
            "gpu_free_gb_at_launch": gpu_free_gb(),
        }
        self.status["jobs"][jid]["attempts"].append(a)
        self.status["jobs"][jid]["state"] = "running"
        self.event(job=jid, event="launched", pid=p.pid, log=a["log"])
        self.save()
        return {"proc": p, "fh": fh, "attempt": a}

    def run(self) -> None:
        self.reconcile()
        if self.status.get("runner_alive") and self.status.get("runner_pid") != os.getpid():
            raise SystemExit(f"runner already alive (pid {self.status['runner_pid']})")
        self.status.update(
            runner_pid=os.getpid(),
            runner_started_utc=now(),
            git_commit=subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True
            ).stdout.strip(),
        )
        self.event(event="runner_start", pid=os.getpid())
        self.save()
        todo = [
            j
            for j in self.spec["jobs"]
            if self.status["jobs"][j["id"]]["state"] in ("pending", "interrupted")
        ]
        maxp = int(self.spec.get("max_parallel", 1))
        need = float(self.spec.get("min_free_gpu_gb", 4.0))
        active: dict[str, dict] = {}
        while todo or active:
            for jid in list(active):
                r = active[jid]
                code = r["proc"].poll()
                if code is None:
                    continue
                r["fh"].close()
                a = r["attempt"]
                a.update(exit_code=code, finished_utc=now())
                done, _ = run_dirs(jid)
                a["state"] = "done" if code == 0 and done else "failed"
                if done:
                    a["run_dir"] = done[-1].name
                self.event(job=jid, event=a["state"], exit_code=code)
                del active[jid]
                self.reconcile()
                self.save()
            while todo and len(active) < maxp:
                free = gpu_free_gb()
                if free is not None and free < need:
                    self.status["waiting_for_gpu"] = {"free_gb": round(free, 1), "need_gb": need}
                    break
                self.status.pop("waiting_for_gpu", None)
                j = todo.pop(0)
                active[j["id"]] = self.launch(j["id"], j["cmd"])
                time.sleep(20)  # let the job allocate before the next memory check
            self.status["heartbeat_utc"] = now()
            self.save()
            time.sleep(30)
        self.reconcile()
        self.status["finished_utc"] = now()
        self.event(event="runner_finished")
        self.save()


def detach(spec: Path) -> None:
    log = QDIR / f"{json.loads(spec.read_text('utf-8'))['name']}.runner.log"
    QDIR.mkdir(parents=True, exist_ok=True)
    args = [str(PY), "-X", "utf8", str(Path(__file__)), "run", "--spec", str(spec)]
    flags = 0
    if os.name == "nt":
        flags = 0x00000008 | 0x00000200 | 0x08000000  # DETACHED | NEW_GROUP | NO_WINDOW
    with log.open("a", encoding="utf-8") as fh:
        for extra in ((0x01000000,) if os.name == "nt" else ()) + (0,):  # try BREAKAWAY first
            try:
                p = subprocess.Popen(
                    args,
                    cwd=ROOT,
                    stdout=fh,
                    stderr=subprocess.STDOUT,
                    stdin=subprocess.DEVNULL,
                    creationflags=flags | extra,
                    start_new_session=os.name != "nt",
                )
                break
            except OSError:
                continue
    print(f"queue runner detached: pid {p.pid}, log {log}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("action", choices=["run", "status"])
    ap.add_argument("--spec", type=Path, required=True)
    ap.add_argument("--detach", action="store_true")
    a = ap.parse_args()
    spec = a.spec.resolve()
    if a.action == "run" and a.detach:
        detach(spec)
        return
    q = Queue(spec)
    if a.action == "run":
        q.run()
        return
    q.reconcile()
    q.save()
    print(f"queue {q.name}: {q.status['counts']}  runner_alive={q.status['runner_alive']}")
    for jid, j in q.status["jobs"].items():
        last = j["attempts"][-1] if j["attempts"] else {}
        print(f"  {j['state']:<12} {jid:<34} {j.get('completed_run_dir') or last.get('log', '')}")


if __name__ == "__main__":
    sys.exit(main())
