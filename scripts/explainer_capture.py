"""Phone-size screenshot capture for explainer videos, with one Chrome "Allow" click.

Chrome asks "Allow remote debugging?" for every new connection, so this tool
keeps ONE connection open in the background and runs each capture step as a job.

  python -I scripts/explainer_capture.py start --jobs DIR     (run in the background)
  python -I scripts/explainer_capture.py run   --jobs DIR STEP.js [--shot OUT.png] [--wait 0.5]
  python -I scripts/explainer_capture.py stop  --jobs DIR

- start: connects to Chrome (DevToolsActivePort file), attaches to the
  localhost:5173 tab and makes it a 390x844 phone at 2x (screenshots 780x1688).
  Prints "connected", then waits for jobs until `stop`.
- run: runs STEP.js in the page (scripts/explainer_capture_lib.js is put in
  front of it, so `window.__x` helpers are ready), waits, saves the screenshot
  if --shot is given, and prints the step's result as JSON.
- stop: puts the tab back to normal size and closes the connection.

DIR is a scratch folder (the session scratchpad), never the repo.
Needs the global Python packages `websocket-client`.
"""
import argparse
import base64
import json
import sys
import time
from pathlib import Path

PORT_FILE = Path.home() / "AppData/Local/Google/Chrome/User Data/DevToolsActivePort"
LIB_JS = Path(__file__).with_name("explainer_capture_lib.js")
APP_URL_PART = "localhost:5173"


class Cdp:
    def __init__(self):
        import websocket  # global package websocket-client

        port, path = PORT_FILE.read_text().split()[:2]
        # Chrome holds the handshake until Basheer clicks "Allow": give him 3 minutes.
        self.ws = websocket.create_connection(
            f"ws://127.0.0.1:{port}{path}", timeout=180, suppress_origin=True
        )
        self.ws.settimeout(30)
        self.next_id = 0
        self.session = None

    def call(self, method, params=None, session=True):
        self.next_id += 1
        msg = {"id": self.next_id, "method": method, "params": params or {}}
        if session and self.session:
            msg["sessionId"] = self.session
        self.ws.send(json.dumps(msg))
        while True:
            reply = json.loads(self.ws.recv())
            if reply.get("id") == self.next_id:
                if "error" in reply:
                    raise RuntimeError(f"{method}: {reply['error']}")
                return reply.get("result", {})


def attach(cdp):
    targets = cdp.call("Target.getTargets", session=False)["targetInfos"]
    page = next(
        (t for t in targets if t["type"] == "page" and APP_URL_PART in t["url"]), None
    )
    if page is None:
        raise SystemExit(f"No Chrome tab open on {APP_URL_PART}")
    cdp.session = cdp.call(
        "Target.attachToTarget", {"targetId": page["targetId"], "flatten": True}, session=False
    )["sessionId"]
    cdp.call(
        "Emulation.setDeviceMetricsOverride",
        {"width": 390, "height": 844, "deviceScaleFactor": 2, "mobile": True},
    )
    cdp.call("Emulation.setTouchEmulationEnabled", {"enabled": True})


def detach(cdp):
    try:
        cdp.call("Emulation.clearDeviceMetricsOverride")
        cdp.call("Emulation.setTouchEmulationEnabled", {"enabled": False})
    finally:
        cdp.ws.close()


def run_job(cdp, spec):
    out = {}
    if spec.get("js"):
        code = LIB_JS.read_text(encoding="utf-8") + "\n" + Path(spec["js"]).read_text(encoding="utf-8")
        res = cdp.call(
            "Runtime.evaluate", {"expression": code, "awaitPromise": True, "returnByValue": True}
        )
        out["value"] = res.get("result", {}).get("value", res)
    time.sleep(spec.get("wait", 0.5))
    if spec.get("shot"):
        data = cdp.call("Page.captureScreenshot", {"format": "png"})["data"]
        shot = Path(spec["shot"])
        shot.parent.mkdir(parents=True, exist_ok=True)
        shot.write_bytes(base64.b64decode(data))
        out["saved"] = str(shot)
    return out


def start(jobs):
    jobs.mkdir(parents=True, exist_ok=True)
    (jobs / "stop").unlink(missing_ok=True)
    cdp = Cdp()
    attach(cdp)
    print("connected", flush=True)
    try:
        while not (jobs / "stop").exists():
            for job in sorted(jobs.glob("*.json")):
                if job.name.endswith(".out.json"):
                    continue
                spec = json.loads(job.read_text(encoding="utf-8"))
                try:
                    out = run_job(cdp, spec)
                except Exception as exc:  # report it, keep the connection
                    out = {"error": repr(exc)}
                job.unlink()
                (jobs / (job.stem + ".out.json")).write_text(json.dumps(out, indent=1), encoding="utf-8")
            time.sleep(0.3)
    finally:
        detach(cdp)
        print("stopped", flush=True)


def submit(jobs, js, shot, wait):
    if not jobs.is_dir():
        raise SystemExit(f"No jobs folder {jobs}: run `start` first")
    name = str(int(time.time() * 1000))
    tmp = jobs / (name + ".tmp")
    tmp.write_text(
        json.dumps({"js": str(Path(js).resolve()) if js else None,
                    "shot": shot, "wait": wait}),
        encoding="utf-8",
    )
    tmp.rename(jobs / (name + ".json"))
    out = jobs / (name + ".out.json")
    for _ in range(600):  # up to 2 minutes
        if out.exists():
            print(out.read_text(encoding="utf-8"))
            out.unlink()
            return 0
        time.sleep(0.2)
    print("No reply: is `start` running and connected?")
    return 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["start", "run", "stop"])
    ap.add_argument("js", nargs="?", help="step file for `run`")
    ap.add_argument("--jobs", required=True, type=Path, help="scratch folder for jobs")
    ap.add_argument("--shot", help="screenshot path for `run`")
    ap.add_argument("--wait", type=float, default=0.5, help="seconds before the screenshot")
    args = ap.parse_args()

    if args.command == "start":
        start(args.jobs)
        return 0
    if args.command == "stop":
        args.jobs.mkdir(parents=True, exist_ok=True)
        (args.jobs / "stop").write_text("", encoding="utf-8")
        print("stop requested")
        return 0
    return submit(args.jobs, args.js, args.shot, args.wait)


if __name__ == "__main__":
    sys.exit(main())
