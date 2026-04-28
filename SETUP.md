# Dev Agent — Setup Guide

## What this does
Fully automates your OpenCode → Gemini validation loop.
You run one command, walk away, get notified when backend or frontend is done.

---

## One-time Setup

### 1. Install Python dependencies
```bash
pip3 install requests
```

### 2. Get your Gemini Flash API key (free)
1. Go to https://aistudio.google.com/apikey
2. Click "Create API key"
3. Copy it

### 3. Add your API key to your shell profile
```bash
# Add this line to ~/.zshrc  (Mac default shell)
export GEMINI_API_KEY="your_key_here"

# Then reload:
source ~/.zshrc
```

### 4. Make sure OpenCode CLI works
```bash
which opencode
# Should return a path like /usr/local/bin/opencode
# If not found, check OpenCode docs for CLI install
```

### 5. Copy automate.py to your project root
Your project root should look like:
```
my-project/
├── backend/
├── frontend/
├── BACKEND_IMPL.md
├── FRONTEND_IMPL.md
└── automate.py        ← put it here
```

---

## Every New Project — Usage

### Backend
```bash
cd my-project
python3 automate.py --backend
```

### Frontend
```bash
python3 automate.py --frontend
```

That's it. You get a macOS notification + sound when done (or when a phase gets stuck).

---

## What happens automatically

```
For each incomplete phase in impl plan:
  1. OpenCode works on the phase
  2. Script waits for Spring Boot to start (backend only)
  3. Runs all curl tests from the phase's Testing Commands block
  4. Gemini Flash reviews results vs acceptance criteria
  5. Writes validation notes back into impl plan
  6. If PASSED → moves to next phase
  7. If FAILED → notes written, OpenCode retries with error context
  8. After 3 failed attempts → notifies you to intervene
```

---

## If a phase gets stuck (3 failures)
1. Open BACKEND_IMPL.md
2. Find the failed phase — read the Cursor Validation Notes
3. Fix manually in Antigravity or OpenCode
4. Mark **Phase Status:** as pending (remove ❌ line)
5. Re-run `python3 automate.py --backend` — it picks up from that phase

---

## Config you can change (top of automate.py)
| Variable | Default | What it does |
|---|---|---|
| `MAX_RETRIES` | 3 | Fix attempts before stopping |
| `SPRING_BOOT_TIMEOUT` | 120s | How long to wait for Spring Boot |
| `BACKEND_IMPL_FILE` | BACKEND_IMPL.md | Your backend impl plan filename |
| `FRONTEND_IMPL_FILE` | FRONTEND_IMPL.md | Your frontend impl plan filename |

---

## Important: Impl plan phase format
The script detects phase completion by looking for:
```
**Phase Status:** ✅ COMPLETED
```
Your impl plan already uses this format — no changes needed.
OpenCode must write this line when it finishes a phase (include this in the impl plan instructions Claude gives you).
