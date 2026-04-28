#!/usr/bin/env python3
"""
Dev Agent - Orchestrates OpenCode + Gemini Flash validation
Automates the full backend/frontend development loop.

Usage:
    python automate.py --backend
    python automate.py --frontend
"""

import os
import re
import sys
import time
import json
import argparse
import requests
import subprocess
from datetime import datetime
from pathlib import Path

# Try to load from .env file if it exists
def load_dotenv():
    env_path = Path(".env")
    if env_path.exists():
        with open(env_path, "r") as f:
            for line in f:
                if "=" in line and not line.strip().startswith("#"):
                    key, value = line.strip().split("=", 1)
                    os.environ[key.strip()] = value.strip()

load_dotenv()

# ─────────────────────────────────────────────
# CONFIG — edit these to match your project
# ─────────────────────────────────────────────
SPRING_BOOT_PORT    = 8080
SPRING_HEALTH_URL   = f"http://localhost:{SPRING_BOOT_PORT}/actuator/health"
BACKEND_IMPL_FILE   = "BACKEND_IMPL.md"
FRONTEND_IMPL_FILE  = "FRONTEND_IMPL.md"
GEMINI_API_KEY      = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL        = "gemini-3-flash-preview"
GEMINI_API_URL      = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
)

OPENROUTER_API_KEY   = os.environ.get("OPENROUTER_API_KEY", "").strip()
OPENROUTER_MODEL     = "minimax/minimax-m2.5:free"
OPENROUTER_API_URL   = "https://openrouter.ai/api/v1/chat/completions"

# Preference: which one to try first for validation?
PRIMARY_VALIDATOR    = "gemini" if GEMINI_API_KEY else "openrouter"
OPENCODE_CMD        = "/Users/saikiran/.opencode/bin/opencode"
OPENCODE_MODEL      = "opencode/minimax-m2.5-free" # MiniMax 2.5
MAX_RETRIES         = 3            # max fix attempts per phase before stopping
SPRING_BOOT_TIMEOUT = 120          # seconds to wait for Spring Boot startup

# ─────────────────────────────────────────────
# COLOURS
# ─────────────────────────────────────────────
GREEN  = "\033[92m"; YELLOW = "\033[93m"
RED    = "\033[91m"; BLUE   = "\033[94m"
BOLD   = "\033[1m";  RESET  = "\033[0m"

import threading
import itertools

def log(msg, colour=RESET):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"{colour}{BOLD}[{ts}]{RESET} {colour}{msg}{RESET}")

class Spinner:
    def __init__(self, message="Working...", colour=YELLOW):
        self.message = message
        self.colour = colour
        self.stop_running = False
        self.thread = None

    def _spin(self):
        spinner = itertools.cycle(["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"])
        while not self.stop_running:
            sys.stdout.write(f"\r{self.colour}{next(spinner)} {self.message}{RESET}")
            sys.stdout.flush()
            time.sleep(0.1)
        sys.stdout.write("\r" + " " * (len(self.message) + 2) + "\r")

    def __enter__(self):
        self.stop_running = False
        self.thread = threading.Thread(target=self._spin)
        self.thread.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop_running = True
        if self.thread:
            self.thread.join()

# ─────────────────────────────────────────────
# IMPL PLAN — READ / WRITE / PARSE
# ─────────────────────────────────────────────

def read_impl(path):
    with open(path, "r") as f:
        return f.read()

def write_impl(path, content):
    with open(path, "w") as f:
        f.write(content)

def parse_phases(content):
    """
    Returns list of dicts:
      {number, title, raw, status, start_idx, end_idx}
    """
    pattern = re.compile(r"(## Phase (\d+):([^\n]+))", re.MULTILINE)
    matches = list(pattern.finditer(content))
    phases  = []

    for i, m in enumerate(matches):
        start = m.start()
        end   = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        raw   = content[start:end]

        if "✅ COMPLETED" in raw or "✅ PASSED" in raw:
            status = "completed"
        elif "❌" in raw or "FAILED" in raw:
            status = "failed"
        else:
            status = "pending"

        phases.append({
            "number":    int(m.group(2)),
            "title":     m.group(3).strip(),
            "raw":       raw,
            "status":    status,
            "start_idx": start,
            "end_idx":   end,
        })
    return phases

def get_next_phase(phases):
    for p in phases:
        if p["status"] != "completed":
            return p
    return None

def mark_phase_status(impl_path, phase, status, notes=""):
    content     = read_impl(impl_path)
    phase_block = content[phase["start_idx"]:phase["end_idx"]]

    status_line = (
        "**Phase Status:** ✅ COMPLETED"
        if status == "completed"
        else "**Phase Status:** ❌ FAILED — see notes below"
    )

    # Replace existing status line or append
    if "**Phase Status:**" in phase_block:
        phase_block = re.sub(r"\*\*Phase Status:\*\*[^\n]*", status_line, phase_block)
    else:
        phase_block += f"\n{status_line}\n"

    # Replace or append validation notes
    notes_section = f"**Cursor Validation Notes:**\n{notes}"
    if "**Cursor Validation Notes:**" in phase_block:
        phase_block = re.sub(
            r"\*\*Cursor Validation Notes:\*\*.*?(?=\n---|\Z)",
            notes_section,
            phase_block,
            flags=re.DOTALL,
        )
    else:
        phase_block += f"\n{notes_section}\n"

    new_content = content[: phase["start_idx"]] + phase_block + content[phase["end_idx"] :]
    write_impl(impl_path, new_content)
    log(f"  Impl plan updated for Phase {phase['number']}", BLUE)

# ─────────────────────────────────────────────
# OPENCODE
# ─────────────────────────────────────────────

def build_prompt(phase, impl_file, retry=False, error_notes=""):
    if retry:
        return (
            f"Fix the issues in Phase {phase['number']} ({phase['title']}) "
            f"from {impl_file}. "
            f"The validation failed with these notes:\n{error_notes}\n"
            f"Fix every issue listed, then mark **Phase Status:** ✅ COMPLETED "
            f"in the impl plan when done."
        )
    return (
        f"Work on Phase {phase['number']} ({phase['title']}) "
        f"from {impl_file}. "
        f"Follow all instructions, deliverables, and acceptance criteria exactly. "
        f"When fully done, mark **Phase Status:** ✅ COMPLETED in the impl plan."
    )

def list_opencode_models():
    log("  Listing available OpenCode models...", YELLOW)
    try:
        result = subprocess.run([OPENCODE_CMD, "models"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"\n{BOLD}Available Models:{RESET}")
            for line in result.stdout.splitlines():
                if "minimax" in line.lower():
                    print(f"    {GREEN}→ {line.strip()}{RESET}")
                else:
                    print(f"      {line.strip()}")
            print("")
        else:
            log("  Could not list models.", RED)
    except Exception as e:
        log(f"  Error listing models: {e}", RED)

def run_opencode(prompt):
    log(f"  OpenCode ▶  {prompt[:90]}...", BLUE)
    start_time = time.time()
    try:
        env = os.environ.copy()
        if GEMINI_API_KEY:
            env["GOOGLE_GENERATIVE_AI_API_KEY"] = GEMINI_API_KEY
        
        process = subprocess.Popen(
            [OPENCODE_CMD, "run", "--model", OPENCODE_MODEL, "--message", prompt],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env,
            bufsize=1
        )

        output_captured = []
        for line in process.stdout:
            print(f"    {YELLOW}│{RESET} {line.strip()}")
            output_captured.append(line)
            sys.stdout.flush()

        process.wait(timeout=1800)
        
        # If it failed with a model error, list models for the user
        full_output = "".join(output_captured)
        if "Model not found" in full_output or "ModelNotFoundError" in full_output:
            log(f"  ERROR: Model '{OPENCODE_MODEL}' not found.", RED)
            list_opencode_models()
            sys.exit(1)

        elapsed = time.time() - start_time
        log(f"  OpenCode finished in {elapsed:.1f}s", BLUE)
        return process.returncode == 0
    except subprocess.TimeoutExpired:
        log("  OpenCode timed out (30 min limit).", RED)
        return False
    except FileNotFoundError:
        log(f"  '{OPENCODE_CMD}' not found. Run: which opencode", RED)
        sys.exit(1)

# ─────────────────────────────────────────────
# SPRING BOOT HEALTH
# ─────────────────────────────────────────────

def wait_for_spring_boot():
    log(f"  Waiting for Spring Boot on port {SPRING_BOOT_PORT}...", YELLOW)
    deadline = time.time() + SPRING_BOOT_TIMEOUT
    start_time = time.time()
    
    with Spinner("Spring Boot is starting...", YELLOW):
        while time.time() < deadline:
            try:
                r = requests.get(SPRING_HEALTH_URL, timeout=3)
                if r.status_code == 200:
                    elapsed = time.time() - start_time
                    log(f"  Spring Boot up ✅ (took {elapsed:.1f}s)", GREEN)
                    return True
            except Exception:
                pass
            time.sleep(2)
            
    log(f"  Spring Boot did not start within {SPRING_BOOT_TIMEOUT}s ❌", RED)
    return False

# ─────────────────────────────────────────────
# HTTP TESTS (curl commands from phase)
# ─────────────────────────────────────────────

def run_http_tests(phase):
    results = {}
    bash_blocks = re.findall(r"```bash(.*?)```", phase["raw"], re.DOTALL)

    for block in bash_blocks:
        # Extract each curl command (may span multiple lines via backslash)
        raw_curls = re.findall(r"(curl\b[^\n]+(?:\n\s+[^\n]+)*)", block)
        for raw_curl in raw_curls:
            cmd = raw_curl.strip().replace("\\\n", " ")
            if not cmd:
                continue
            label = cmd[:70]
            try:
                full_cmd = cmd + " -s -o /tmp/_curl_body.txt -w '%{http_code}'"
                proc = subprocess.run(
                    ["bash", "-c", full_cmd],
                    capture_output=True, text=True, timeout=15,
                )
                code = proc.stdout.strip().replace("'", "")
                try:
                    body = Path("/tmp/_curl_body.txt").read_text()[:400]
                except Exception:
                    body = ""
                results[label] = {"status_code": code, "body": body, "passed": code.startswith("2")}
            except Exception as e:
                results[label] = {"status_code": "ERROR", "body": str(e), "passed": False}

    return results

# ─────────────────────────────────────────────
# GEMINI FLASH VALIDATION
# ─────────────────────────────────────────────

def call_llm(prompt, provider=None):
    """
    Calls the LLM provider (Gemini or OpenRouter). 
    Supports automatic fallback if one is not configured or fails.
    """
    target_provider = provider or PRIMARY_VALIDATOR
    
    if target_provider == "gemini":
        if not GEMINI_API_KEY:
            return call_llm(prompt, provider="openrouter")
        
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 2048},
        }
        backoff = [5, 15] # Short backoff before trying fallback
        for attempt, wait in enumerate(backoff, 1):
            try:
                r = requests.post(GEMINI_API_URL, json=payload, timeout=60)
                if r.status_code == 429:
                    if OPENROUTER_API_KEY:
                        log(f"  Gemini rate limited (429). Falling back to OpenRouter...", YELLOW)
                        return call_llm(prompt, provider="openrouter")
                    log(f"  Gemini rate limited (429). Waiting {wait}s...", YELLOW)
                    time.sleep(wait)
                    continue
                r.raise_for_status()
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
            except Exception as e:
                log(f"  Gemini error: {e}", RED)
                if OPENROUTER_API_KEY: return call_llm(prompt, provider="openrouter")
                return ""
                
    elif target_provider == "openrouter":
        if not OPENROUTER_API_KEY:
            if provider is None and GEMINI_API_KEY: # If we started with openrouter as primary but it's missing
                return call_llm(prompt, provider="gemini")
            log("  No OpenRouter key found.", RED)
            return ""
            
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/DevAgent", 
            "X-Title": "Dev Agent Automation"
        }
        payload = {
            "model": "minimax/minimax-m2.5:free",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2
        }
        try:
            log(f"  Calling OpenRouter ({OPENROUTER_MODEL})...", BLUE)
            r = requests.post(OPENROUTER_API_URL, json=payload, headers=headers, timeout=60)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            log(f"  OpenRouter error: {e}", RED)
            return ""

    return ""

def validate_phase(phase, test_results, impl_type):
    test_summary = (
        json.dumps(test_results, indent=2)
        if test_results
        else "No HTTP tests (frontend phase or no curl commands found)."
    )
    prompt = f"""
You are a senior {impl_type} developer validating a completed development phase.

## Phase Details
{phase['raw']}

## HTTP Test Results
{test_summary}

## Your Task
Review the acceptance criteria and test results. Determine PASSED or FAILED.

Respond ONLY in this exact format:

**Validation Result:** ✅ PHASE PASSED
(or)
**Validation Result:** ❌ PHASE FAILED

**Notes:**
- **<Check Name>:** ✅ description  (or ❌ what failed and exact fix needed)
- ...

Be specific on failures so the developer knows exactly what to fix.
"""
    log("  Validating implementation...", BLUE)
    response = call_llm(prompt)
    if not response:
        return False, "Validation failed: No LLM response."
    passed = "PHASE PASSED" in response
    return passed, response

# ─────────────────────────────────────────────
# NOTIFICATION (macOS)
# ─────────────────────────────────────────────

def notify(title, message):
    script = f'display notification "{message}" with title "{title}" sound name "Glass"'
    subprocess.run(["osascript", "-e", script], check=False)

# ─────────────────────────────────────────────
# MAIN LOOP
# ─────────────────────────────────────────────

def run_loop(impl_path, impl_type):
    log("=" * 56, BOLD)
    log(f"  Dev Agent  |  {impl_type.upper()}  |  {impl_path}", BOLD)
    log("=" * 56, BOLD)

    if not Path(impl_path).exists():
        log(f"Impl plan not found: {impl_path}", RED)
        sys.exit(1)

    while True:
        content = read_impl(impl_path)
        phases  = parse_phases(content)
        phase   = get_next_phase(phases)

        if phase is None:
            log("\n🎉  All phases complete!", GREEN)
            notify(f"{impl_type.upper()} Complete ✅", "All phases passed. Time to review!")
            break

        log(f"\n{'─'*56}", YELLOW)
        log(f"  Phase {phase['number']}: {phase['title']}", YELLOW)
        log(f"{'─'*56}", YELLOW)

        phase_passed = False
        error_notes  = ""

        for attempt in range(1, MAX_RETRIES + 1):
            log(f"  Attempt {attempt}/{MAX_RETRIES}", BLUE)

            # Re-read phase in case impl plan was updated
            content = read_impl(impl_path)
            phases  = parse_phases(content)
            phase   = next(p for p in phases if p["number"] == phase["number"])

            prompt = build_prompt(
                phase, impl_path,
                retry=(attempt > 1),
                error_notes=error_notes,
            )
            run_opencode(prompt)

            # Backend: wait for Spring Boot, run HTTP tests
            if impl_type == "backend":
                spring_up    = wait_for_spring_boot()
                test_results = run_http_tests(phase) if spring_up else {}
                if test_results:
                    ok = sum(1 for v in test_results.values() if v["passed"])
                    log(f"  HTTP tests: {ok}/{len(test_results)} passed",
                        GREEN if ok == len(test_results) else RED)
            else:
                test_results = {}

            # Re-read phase before validation (OpenCode may have updated impl plan)
            content = read_impl(impl_path)
            phases  = parse_phases(content)
            phase   = next(p for p in phases if p["number"] == phase["number"])

            phase_passed, notes = validate_phase(phase, test_results, impl_type)
            error_notes = notes

            if phase_passed:
                log(f"  Phase {phase['number']} PASSED ✅", GREEN)
                mark_phase_status(impl_path, phase, "completed", notes)
                notify(f"Phase {phase['number']} Passed ✅", phase["title"])
                break
            else:
                log(f"  Phase {phase['number']} FAILED ❌", RED)
                mark_phase_status(impl_path, phase, "failed", notes)

                if attempt == MAX_RETRIES:
                    log(f"  Phase {phase['number']} failed {MAX_RETRIES} times. Needs your attention.", RED)
                    notify(f"Phase {phase['number']} Stuck ❌", "Manual intervention needed.")
                    log("  Fix the issue manually, then re-run automate.py.", YELLOW)
                    sys.exit(1)

    log("\nDone. 🚀", GREEN)

# ─────────────────────────────────────────────
# ENTRY
# ─────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Dev Agent — OpenCode + Gemini validation loop")
    group  = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--backend",  action="store_true")
    group.add_argument("--frontend", action="store_true")
    args = parser.parse_args()

    run_loop(
        impl_path = BACKEND_IMPL_FILE if args.backend else FRONTEND_IMPL_FILE,
        impl_type = "backend"         if args.backend else "frontend",
    )
