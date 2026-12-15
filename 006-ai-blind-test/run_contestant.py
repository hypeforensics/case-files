"""Runs one contestant on the 24 blind packets, 3 times. Usage: python run_contestant.py <name>
Answers: answers/<name>/run<k>/round_XX.json (+ .raw.txt raw output). Existing answers are skipped.
Models run in an empty temp folder; the answer key (key/) must NOT be on disk during the race
(delete it, then regenerate it after the race with make_packets.py, same seed).
API keys from environment variables: GEMINI_API_KEY (optionally GEMINI_API_KEY_2.._5), NVIDIA_API_KEY.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
ARENA = Path(tempfile.mkdtemp(prefix="arena_"))
PROMPT = (HERE / "prompt.md").read_text(encoding="utf-8")
RUNS = 3

CONTESTANTS = {
    "gemini":   {"label": "Gemini Flash", "api": "gemini-flash-latest"},  # free Google AI Studio API
    # free NVIDIA build.nvidia.com API
    "nemotron": {"label": "NVIDIA Nemotron 3.5 Super", "nv": "nvidia/nemotron-3.5-super-vl-120b-a12b"},
    "glm":      {"label": "GLM 5.3 Flash", "nv": "z-ai/glm-5.3-flash"},
    "minimax":  {"label": "MiniMax M3.1 Flash", "nv": "minimaxai/minimax-m3.1-flash"},
    "kimi":     {"label": "Kimi K3.1 Pro", "nv": "moonshotai/kimi-k3.1-pro"},
    "mistral":  {"label": "Mistral Large 4", "nv": "mistralai/mistral-large-4-1t-a52b"},  # dropped: connection kept failing
    # OpenCode free models (needs the opencode CLI)
    "mimo":     {"label": "Xiaomi MiMo V2.6 Flash", "cmd": ["opencode", "run", "-m", "opencode/mimo-v2.6-flash-free", "{P}"]},
    "deepseek": {"label": "DeepSeek V4.1 Flash", "cmd": ["opencode", "run", "-m", "opencode/deepseek-v4.1-flash-free", "{P}"]},  # dropped
}

GEMINI_KEYS = [v for k, v in sorted(os.environ.items()) if k.startswith("GEMINI_API_KEY") and v]
_gk = [0]


def gemini(model, prompt):
    """Anahtarlar sirayla: 429 (kota) gelince bir sonrakine gecer."""
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    last = None
    for _ in range(len(GEMINI_KEYS)):
        key = GEMINI_KEYS[_gk[0] % len(GEMINI_KEYS)]
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                                     data=body, headers={"Content-Type": "application/json"})
        try:
            d = json.load(urllib.request.urlopen(req, timeout=300))
            return "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])
        except urllib.error.HTTPError as ex:
            last = ex
            if ex.code != 429:
                raise
            _gk[0] += 1
    raise last


NV_KEY = os.environ.get("NVIDIA_API_KEY", "")


def nvidia(model, prompt):
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 16000}).encode()
    req = urllib.request.Request("https://integrate.api.nvidia.com/v1/chat/completions", data=body,
                                 headers={"Authorization": f"Bearer {NV_KEY}", "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=600))
    return d["choices"][0]["message"].get("content") or ""


def ask(c, prompt):
    if "nv" in c:
        return nvidia(c["nv"], prompt)
    if "api" in c:
        return gemini(c["api"], prompt)
    cmd = [prompt if a == "{P}" else a for a in c["cmd"]]
    cmd[0] = shutil.which(cmd[0]) or cmd[0]
    r = subprocess.run(cmd, cwd=ARENA, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL, timeout=300)
    return r.stdout + ("\n[stderr]\n" + r.stderr[-2000:] if r.returncode else "")


def parse(text, ids):
    for m in reversed(list(re.finditer(r"\{[^{}]*\"picks\"[^{}]*\}", text, re.S))):
        try:
            d = json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
        picks = [p for p in d.get("picks", []) if p in ids]
        if len(set(picks)) == 5:
            return {"picks": list(dict.fromkeys(picks)), "reason": d.get("reason", "")}
    return None


name = sys.argv[1]
c = CONTESTANTS[name]
only = int(sys.argv[2]) if len(sys.argv) > 2 else None  # optional: a single run (to run in parallel)
for run in range(1, RUNS + 1):
    if only and run != only:
        continue
    for pk in sorted((HERE / "packets").glob("round_*.txt")):
        out = HERE / "answers" / name / f"run{run}" / f"{pk.stem}.json"
        if out.exists():
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        data = pk.read_text(encoding="utf-8")
        ids = set(re.findall(r"^(S\d\d),", data, re.M))
        for attempt in range(4):
            try:
                raw = ask(c, PROMPT + data)
            except Exception as e:
                raw = f"[error] {e}"
            ans = parse(raw, ids)
            out.with_suffix(".raw.txt").write_text(raw, encoding="utf-8")
            if ans:
                break
            time.sleep(30 * (attempt + 1))
        if not ans:
            print(name, run, pk.stem, "NO ANSWER", flush=True)
            continue
        ans.update({"model": c["label"], "run": run, "round": pk.stem, "attempts": attempt + 1})
        out.write_text(json.dumps(ans, ensure_ascii=False), encoding="utf-8")
        print(name, run, pk.stem, ans["picks"], flush=True)
