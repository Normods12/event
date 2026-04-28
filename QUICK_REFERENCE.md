# Event Ticketing Portal — Quick Reference

## Project Structure
```
event-ticketing-portal/
├── backend/
│   ├── src/
│   ├── pom.xml
│   ├── mvnw
│   └── application.properties
├── frontend/
│   ├── src/
│   ├── package.json
│   ├── vite.config.js
│   └── .env
├── BACKEND_IMPL.md
├── FRONTEND_IMPL.md
├── automate.py
├── docker-compose.yml
└── README.md
```

---

## One-Time Setup (First Time Ever)

### 1. Clone your template
```bash
git clone https://github.com/Normods12/Frontend-Backend-Template event-ticketing-portal
cd event-ticketing-portal
```

### 2. Customize project names
```bash
# Backend: edit pom.xml
# Change <artifactId> to: event-ticketing-backend
# Change <name> to: Event Ticketing Portal

# Frontend: edit package.json
# Change "name": "frontend" to "name": "event-ticketing-frontend"
```

### 3. Update environment files
**Backend `.env`:**
```
DB_URL=jdbc:postgresql://localhost:5432/event_ticketing_db
DB_USER=postgres
DB_PASSWORD=yourpassword
JWT_SECRET=your-secret-key-min-32-chars-long
GEMINI_API_KEY=your-gemini-key
```

**Frontend `.env`:**
```
VITE_API_BASE_URL=http://localhost:8080
VITE_STRIPE_KEY=pk_test_... (if using Stripe)
```

### 4. Create PostgreSQL database
```bash
# Using pgAdmin or psql:
CREATE DATABASE event_ticketing_db;
```

### 5. One-time agent setup
```bash
# Install Python dependencies
pip3 install requests

# Set Gemini API key in shell profile
echo 'export GEMINI_API_KEY="your-key-here"' >> ~/.zshrc
source ~/.zshrc

# Verify OpenCode CLI is accessible
which opencode
# Should output a path
```

---

## Standard Development Workflow

### Day 1: Start New Feature Phase

**1. Read Implementation Plan**
```bash
# Backend
cat BACKEND_IMPL.md | grep -A 30 "## Phase X:"

# Frontend
cat FRONTEND_IMPL.md | grep -A 30 "## Phase X:"
```

**2. Spin up automation agent**
```bash
# Backend work
python3 automate.py --backend

# Let it run... (don't touch anything)
# Get notification when Phase 1 passes

# Frontend work
python3 automate.py --frontend
```

**3. You do this while agent runs:**
- Review acceptance criteria
- Prepare test environment (Postman collection)
- Set up mock data if needed
- Read through Phase details for context

### During Development (Agent is working)

**What the agent does automatically:**
- OpenCode reads phase requirements
- OpenCode writes code
- Script waits for Spring Boot (backend) or Vite dev server (frontend)
- Script runs validation tests
- Gemini Flash scores the phase
- If failed: error notes written to impl plan, OpenCode retries
- If passed: moves to next phase automatically

**Your only interruptions:**
- Desktop notifications (macOS) with sound
- Only when a phase is stuck after 3 attempts or all phases pass

### Phase Complete: Your Validation

When agent says "Backend Complete ✅" (all phases passed):

**1. Manual Testing (Your Job)**
```bash
# Open Postman
# Import Swagger collection from: http://localhost:8080/swagger-ui.html
# Run full test suite

# Or manually test critical paths:
curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test"}'

curl "http://localhost:8080/api/events?category=Tech"

# Test seat locking concurrency (hard part)
# Open two browser windows, try to select same seat
```

**2. Code Review (Optional)**
```bash
# Check what was generated
git log --oneline | head -20

# Review key files
git show HEAD:src/main/java/com/eventportal/ticketing/entity/Seat.java
```

**3. Commit to Git**
```bash
git add .
git commit -m "Backend Phase 1-8: Complete event ticketing backend

- Phase 1: Auth & JWT
- Phase 2: Events & Venues API
- Phase 3: Seat locking with concurrency control
- Phase 4: Booking engine & payment
- Phase 5: Analytics dashboard
- Phase 6: Email & QR codes
- Phase 7: Security & rate limiting
- Phase 8: Tests & deployment"

git push origin main
```

---

## File Structure to Remember

### Backend Phases
| Phase | Focus | Impl Plan Section |
|-------|-------|------------------|
| 1 | Auth, DB, JWT | Authentication Infrastructure |
| 2 | Events, Venues, Search | Event & Venue APIs |
| 3 | **Seat Locking** | **KILL SHOT** |
| 4 | Bookings, Payment | Checkout Engine |
| 5 | Analytics | Dashboard |
| 6 | Email, QR codes | Notifications |
| 7 | Rate limit, validation | Security |
| 8 | Tests, Deploy | CI/CD |

### Frontend Phases
| Phase | Focus | Impl Plan Section |
|-------|-------|------------------|
| 1 | Auth UI, Context | Login/Register Pages |
| 2 | Event search, filters | Browsing Interface |
| 3 | **Seat Map, Real-time** | **KILL SHOT** |
| 4 | Stripe, Checkout | Payment Flow |
| 5 | User Dashboard | Booking History |
| 6 | Organizer Panel | Event Management |
| 7 | Search, Wishlist, Theme | Optimizations |
| 8 | Tests, Deploy | CI/CD |

---

## Key Endpoints to Know

### Authentication
```
POST /api/auth/register
POST /api/auth/login
POST /api/auth/refresh
GET /api/users/me
```

### Events
```
GET /api/events (with filters: category, date, location)
GET /api/events/{id}
POST /api/events (organizer only)
GET /api/events/{id}/venue
```

### Seats (THE KILL SHOT)
```
GET /api/events/{eventId}/seats (live availability)
POST /api/events/{eventId}/seats/{seatId}/hold (lock for 5 min)
POST /api/events/{eventId}/seats/{seatId}/release (unlock)
```

### Bookings
```
POST /api/bookings (create with held seats)
GET /api/bookings/{id}
GET /api/bookings/user/me
```

### Analytics (Organizer)
```
GET /api/analytics/events/{eventId}/capacity
GET /api/analytics/events/{eventId}/revenue
GET /api/analytics/events/{eventId}/trends
```

---

## Troubleshooting

### Agent stuck on a phase
**Symptom:** Same phase failing 3 times, notification says "Phase X Stuck"

**Fix:**
```bash
# 1. Open impl plan
nano BACKEND_IMPL.md

# 2. Find the failed phase, read error notes

# 3. Use Antigravity/OpenCode manually to fix the specific issue

# 4. Mark phase as pending (remove ❌)
# Change: **Phase Status:** ❌ FAILED
# To: **Phase Status:** ⏳ PENDING

# 5. Re-run agent
python3 automate.py --backend
# It picks up from that phase
```

### Spring Boot not starting
**Symptom:** Agent says "Spring Boot did not start within 120s"

**Fix:**
```bash
# 1. Check PostgreSQL is running
brew services list | grep postgres

# 2. Check application.properties for correct DB URL
cat backend/src/main/resources/application.properties

# 3. Check logs
tail -f backend/logs/application.log

# 4. Try manual start
cd backend && ./mvnw spring-boot:run
```

### Frontend dev server issues
**Symptom:** "Port 5173 already in use" or dev server won't start

**Fix:**
```bash
# Kill process on port 5173
lsof -i :5173
kill -9 <PID>

# Or use different port
cd frontend && npm run dev -- --port 5174
```

### Gemini API errors
**Symptom:** Agent fails with "Gemini API error"

**Fix:**
```bash
# 1. Verify API key is set
echo $GEMINI_API_KEY
# Should output your key, not empty

# 2. Check if key is still valid
# Go to https://aistudio.google.com/apikey
# Regenerate if needed

# 3. Update in shell profile
nano ~/.zshrc
# Edit: export GEMINI_API_KEY="new-key"
source ~/.zshrc

# 4. Re-run agent
python3 automate.py --backend
```

---

## Performance Tips

### For Backend Development
- Use `./mvnw clean package -DskipTests` to skip tests during dev (faster builds)
- Enable hot reload: add `spring-boot-devtools` dependency
- Check SQL queries in logs: set `spring.jpa.show-sql=true`

### For Frontend Development
- Vite is fast — dev builds are instant
- Use React DevTools browser extension for debugging
- Monitor bundle size: `npm run build` then check `dist/` folder

### For Local Testing
- Use localhost, not 127.0.0.1 (CORS issues)
- Frontend: http://localhost:5173
- Backend: http://localhost:8080
- Swagger UI: http://localhost:8080/swagger-ui.html

---

## Important Reminder

✅ **What the agent does:**
- Writes code automatically
- Runs tests automatically  
- Validates phases with Gemini Flash
- Updates impl plan with results
- Retries failed phases 3 times
- Notifies you when done

❌ **What you still do:**
- Initial project setup (~10 min)
- Manual Postman testing after backend/frontend complete
- Code review and git commits (optional but recommended)
- Deployment to production

---

## Next Steps

1. **Backend Implementation**
   ```bash
   python3 automate.py --backend
   # Wait ~4-6 hours (depending on phase complexity)
   # You'll get notification when complete
   ```

2. **Manual Backend Testing**
   ```bash
   # Use Postman to test critical paths
   # Focus on seat locking concurrency
   # Verify payment flow works
   ```

3. **Frontend Implementation**
   ```bash
   python3 automate.py --frontend
   # Wait ~3-5 hours
   ```

4. **Integration Testing**
   ```bash
   # Frontend + Backend together
   # Full user flow: login → browse → select seats → checkout
   ```

5. **Deployment**
   ```bash
   # Docker containers for both
   # Docker Compose for local full-stack
   # Vercel for frontend, AWS/Heroku for backend
   ```

---

## Need Help?

**For implementation details:** Check the relevant impl plan (BACKEND_IMPL.md or FRONTEND_IMPL.md)

**For agent issues:** Review SETUP.md troubleshooting section or check agent logs

**For project architecture questions:** This quick reference has everything you need

Good luck! 🚀
