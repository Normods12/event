# Event Ticketing Portal — Frontend Implementation Plan

## Overview
React + Vite frontend with Tailwind CSS, real-time seat selection UI with visual feedback, state management for shopping cart, and secure checkout flow.

---

## Phase 1: Project Setup & Authentication UI

### Objectives
- Initialize Vite + React project with TypeScript
- Set up Tailwind CSS for styling
- Implement authentication pages (login & register)
- Create global auth context and JWT token management
- Set up Axios interceptor for API calls with token attachment

### Deliverables
```
src/
├── components/
│   ├── auth/
│   │   ├── LoginForm.jsx
│   │   ├── RegisterForm.jsx
│   │   └── ProtectedRoute.jsx
│   └── layout/
│       ├── Header.jsx
│       └── Footer.jsx
├── context/
│   └── AuthContext.jsx (login, logout, token persistence, user state)
├── pages/
│   ├── LoginPage.jsx
│   ├── RegisterPage.jsx
│   └── HomePage.jsx
├── api/
│   └── axiosConfig.js (interceptor for JWT, error handling)
├── styles/
│   └── globals.css
├── App.jsx
├── main.jsx
└── index.html
```

### Acceptance Criteria
- Vite app creates React project with fast dev server
- Tailwind CSS installed and configured with custom color scheme (dark theme for premium feel)
- AuthContext provides: login(), logout(), getToken(), getUserId(), isAuthenticated()
- JWT token persisted in localStorage with auto-refresh mechanism
- Login page: username/password fields with validation and error display
- Register page: username, email, password fields with strength indicator
- Form validation: email regex, password strength (min 8 chars, uppercase, number, special char)
- Axios interceptor automatically attaches Bearer token to all requests
- 401 responses trigger auto-redirect to login page
- ProtectedRoute component wraps authenticated-only pages
- Navigation shows different menu items based on auth state
- Responsive design works on mobile (375px) and desktop (1920px)

### Testing Commands (for OpenCode)
```bash
# Install dependencies
npm install

# Start dev server
npm run dev
# Should open http://localhost:5173

# Build for production
npm run build

# Test register flow manually:
# 1. Open http://localhost:5173/register
# 2. Fill username, email, password
# 3. Submit → should call POST /api/auth/register
# 4. Verify JWT stored in localStorage: 
#    open DevTools → Application → localStorage → check 'authToken'

# Test login flow:
# 1. Open http://localhost:5173/login
# 2. Enter credentials
# 3. Submit → should call POST /api/auth/login and redirect to dashboard
# 4. Open DevTools → Network → verify POST request has JWT in localStorage after redirect
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 2: Event Browsing & Search UI

### Objectives
- Build event listing page with search and filter capabilities
- Implement event cards with key information display
- Create filtering by category, date range, and location
- Add pagination for large event lists
- Integrate with backend event API endpoints

### Deliverables
```
src/
├── components/
│   ├── events/
│   │   ├── EventCard.jsx (displays event image, title, date, location, price)
│   │   ├── EventList.jsx (maps events, handles pagination)
│   │   ├── FilterBar.jsx (category, date range, location inputs)
│   │   ├── SearchBar.jsx
│   │   └── EventDetailModal.jsx (quick preview of selected event)
│   └── common/
│       ├── Pagination.jsx
│       ├── LoadingSpinner.jsx
│       └── ErrorBoundary.jsx
├── pages/
│   ├── EventsPage.jsx (main events browsing)
│   └── EventDetailPage.jsx
├── hooks/
│   ├── useEvents.js (fetch events with filters, pagination)
│   └── useFetch.js (generic API fetching)
├── utils/
│   └── dateUtils.js
└── types/
    └── event.types.js (TypeScript types for Event, Filter, etc.)
```

### Acceptance Criteria
- EventList displays paginated events in 3-column grid (responsive: 1 col mobile, 2 col tablet, 3 col desktop)
- EventCard shows: event image, title, date, location, category badge, starting price, attendee count
- FilterBar provides: category dropdown (Tech, Music, Comedy, Sports, Other), date range picker (from/to), location search
- SearchBar allows full-text search by event title or description
- Filters persist in URL query params (shareable links)
- Pagination: prev/next buttons, jump to page number input
- Loading state shows spinner while API call in progress
- Error state displays user-friendly error message with retry button
- Each event card is clickable → navigates to detailed view
- API calls use useEvents hook with debouncing for search
- Responsive images with proper aspect ratios

### Testing Commands (for OpenCode)
```bash
# Verify events page loads
# 1. Run frontend dev server: npm run dev
# 2. Open http://localhost:5173/events
# 3. Wait for events to load from backend
# 4. Verify cards display with images, titles, dates

# Test filter by category
# 1. Click category dropdown → select "Tech"
# 2. Verify URL changes to: /events?category=Tech
# 3. Event list should filter (backend call made)

# Test date range filter
# 1. Select date range: today to 30 days from now
# 2. Event list updates automatically

# Test search
# 1. Type event name in search bar
# 2. Results update with debounce (0.5s delay)

# Test pagination
# 1. If > 10 events, pagination controls visible
# 2. Click next page → URL updates, list scrolls to top
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 3: Interactive Seat Selection & Real-time Availability (THE KILL SHOT)

### Objectives
- Build interactive seat map visualization
- Implement real-time seat status updates (AVAILABLE, HELD, BOOKED)
- Create seat selection with visual feedback (highlights held seats, disables booked)
- Implement 5-minute countdown timer for seat hold expiration
- Add seat locking with optimistic UI updates

### Deliverables
```
src/
├── components/
│   ├── seating/
│   │   ├── SeatMap.jsx (interactive canvas/SVG seat grid)
│   │   ├── Seat.jsx (individual seat component with status styling)
│   │   ├── SeatLegend.jsx (color legend: available=green, held=yellow, booked=gray)
│   │   ├── SectionLabel.jsx (A, B, C sections)
│   │   ├── HoldCountdownTimer.jsx (5-min timer for locked seat)
│   │   └── SeatMapContainer.jsx (wrapper with event details)
│   └── common/
│       └── Toast.jsx (show "seat held", "hold expiring soon" notifications)
├── hooks/
│   ├── useSeats.js (fetch seat statuses, poll for updates)
│   ├── useSeatSelection.js (manage selected seats array, hold logic)
│   └── usePoll.js (polling updates every 10s)
├── pages/
│   └── SeatSelectionPage.jsx (full page layout)
├── store/
│   └── cartStore.js (Zustand or Context: selected seats, total price)
└── styles/
    └── seatmap.css (SVG styling, hover effects, animations)
```

### Acceptance Criteria
- Seat map displays as grid with sections (e.g., A1-A20, B1-B20) or visual layout matching venue
- Seats color-coded: green=AVAILABLE (clickable), yellow=HELD by another user (disabled), gray=BOOKED (disabled)
- Clicking available seat: send POST `/api/events/{eventId}/seats/{seatId}/hold` immediately
- On success: seat turns yellow, countdown timer starts (5 minutes), seat added to cart
- On failure (409 conflict): show toast "Seat was just taken by someone else" + refresh seat status
- Multiple seats selectable (click to add, click again to deselect)
- Cart shows selected seats, price calculation per tier
- HoldCountdownTimer displays: "Hold expires in 4:32" (decreases every second)
- If timer reaches 0: seat automatically released, removed from cart, notification shown
- Seat statuses refresh every 10 seconds via polling (or WebSocket for real-time)
- Optimistic UI: seat immediately shows as held before API response (rollback on error)
- Section filters available (show only section A, B, C)
- "Clear Selection" button deselects all seats and releases holds

### Testing Commands (for OpenCode)
```bash
# Verify seat map loads
# 1. Navigate to event detail → click "Select Seats"
# 2. Seat grid displays with all seats in AVAILABLE state
# 3. Verify seat layout matches venue (check backend response)

# Test seat selection (single user)
# 1. Click seat A1 → should turn yellow, show countdown timer
# 2. API POST /api/events/1/seats/1/hold should succeed (HTTP 200)
# 3. Toast shows "Seat A1 held for 5 minutes"
# 4. Cart updates with selected seat

# Test concurrency (use two browser windows/incognito)
# Window 1: User A holds seat A1
# Window 2: User B tries to hold same seat A1
# Result: User B sees error "Seat already held by another user", seat remains available for them
# (Note: May see yellow after 10s refresh showing User A's hold)

# Test hold expiration
# 1. Hold a seat
# 2. Wait 5+ minutes without proceeding to checkout
# 3. Countdown reaches 0:00 → seat automatically released
# 4. Seat color changes back to green in UI
# 5. Cart automatically removes the seat

# Test manual release
# 1. Hold a seat
# 2. Click "Clear Selection" or deselect the seat
# 3. POST /api/events/1/seats/1/release called
# 4. Seat returns to green state
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 4: Checkout Flow & Payment Integration

### Objectives
- Build multi-step checkout wizard (review → payment → confirmation)
- Integrate Stripe or mock payment gateway
- Validate cart before checkout (verify seats still held)
- Handle payment errors gracefully
- Create booking confirmation page with QR code display

### Deliverables
```
src/
├── components/
│   ├── checkout/
│   │   ├── CartSummary.jsx (selected seats, pricing breakdown, total)
│   │   ├── BillingForm.jsx (name, email, phone, address fields)
│   │   ├── PaymentForm.jsx (Stripe card input or mock payment)
│   │   ├── OrderReview.jsx (final review before payment)
│   │   ├── CheckoutStepper.jsx (visual step indicator: cart → billing → payment → confirm)
│   │   └── PaymentError.jsx (error message with retry option)
│   └── booking/
│       ├── BookingConfirmation.jsx (confirmation message, booking ref)
│       ├── TicketDisplay.jsx (QR code, seat details, entry instructions)
│       └── DownloadTicketButton.jsx (PDF download)
├── pages/
│   ├── CheckoutPage.jsx
│   └── BookingConfirmationPage.jsx
├── hooks/
│   └── useCheckout.js (submit booking, handle payment)
├── store/
│   └── checkoutStore.js (billing info, payment state)
└── types/
    └── booking.types.js
```

### Acceptance Criteria
- Checkout stepper shows: Cart → Billing → Payment → Confirmation (active step highlighted)
- Step 1 (Cart): displays selected seats, can edit (remove seats), shows total price
- Step 2 (Billing): form fields for name, email, phone, address with validation
- Step 3 (Payment): Stripe card element (or mock payment form with test card 4111111111111111)
- Step 4 (Confirmation): displays booking reference, all ticket QR codes, download link
- Clicking "Confirm Payment" validates cart (re-check seats still held) before submitting to backend
- Cart validation: if any seat released by backend, show error "Seat A1 was released, please re-select"
- Payment submission: POST `/api/bookings` with seatIds, billingInfo, paymentToken
- Loading state during payment processing (disable button, show spinner)
- On success (HTTP 201): redirect to confirmation page
- On failure (HTTP 400/402): display error message, allow retry
- QR code displayed and downloadable as image
- "View Booking History" link navigates to user dashboard

### Testing Commands (for OpenCode)
```bash
# Test checkout flow (happy path)
# 1. Select seats (e.g., A1, A2)
# 2. Click "Proceed to Checkout"
# 3. Step 1: Verify cart shows seats, price calculated correctly
# 4. Click "Next" → Step 2
# 5. Fill billing info, click "Next" → Step 3
# 6. Enter Stripe test card: 4111 1111 1111 1111, future exp, CVC 123
# 7. Click "Confirm Payment"
# 8. Verify POST /api/bookings called with correct payload
# 9. On success: redirect to confirmation page
# 10. Display booking reference (e.g., BK-2024-00123)
# 11. QR code visible and downloadable

# Test cart validation failure
# 1. Start checkout with held seats
# 2. (In another window) manually release those seats from backend
# 3. Complete billing form, attempt payment
# 4. Should show error "Seat A1 is no longer available"
# 5. Allow user to return to seat selection

# Test payment error handling
# 1. Enter Stripe test card for declined payment: 4000000000000002
# 2. Click "Confirm Payment"
# 3. Should show error message: "Card declined. Please try another card."
# 4. User stays on payment step, can retry

# Test billing validation
# 1. Click "Next" without filling billing info
# 2. Form highlights missing/invalid fields
# 3. Email field: test invalid email format (e.g., "notanemail")
# 4. Phone field: test invalid phone (e.g., "123")
# 5. All validations should prevent proceeding to payment step
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 5: User Dashboard & Booking History

### Objectives
- Build user profile and booking history pages
- Display past bookings with ticket details and QR codes
- Allow users to view/download/share tickets
- Show upcoming events user has booked
- Implement basic account settings

### Deliverables
```
src/
├── components/
│   ├── dashboard/
│   │   ├── UserProfile.jsx (name, email, member since, edit profile link)
│   │   ├── BookingHistoryTable.jsx (list of bookings with status, date, amount)
│   │   ├── BookingCard.jsx (compact booking display with event, seats, QR)
│   │   ├── UpcomingEventsList.jsx (events user has booked, happening soon)
│   │   └── DownloadTicketsModal.jsx (batch download all tickets from a booking)
│   └── account/
│       ├── ProfileSettings.jsx (edit name, email, password)
│       └── PreferencesForm.jsx (notification settings, language)
├── pages/
│   ├── DashboardPage.jsx
│   ├── BookingHistoryPage.jsx
│   └── ProfileSettingsPage.jsx
├── hooks/
│   └── useUserBookings.js (fetch user bookings, format data)
└── types/
    └── user.types.js
```

### Acceptance Criteria
- Dashboard displays: user name, email, total bookings, upcoming events count
- Booking history table: event name, date, seats, total amount, booking status, booking ref
- Each booking expandable to show: full seat details, QR code, entry instructions
- QR codes downloadable as PNG or printable
- "View Event" link navigates to event details
- "Download Ticket" generates PDF with event info, seat details, QR code, booking ref
- Upcoming events section shows events user has booked happening within 30 days
- Edit profile form: name, email fields with validation, password change option
- Profile changes submitted to `PUT /api/users/profile` endpoint
- Account deletion option with confirmation dialog
- Responsive table on mobile (converts to cards)

### Testing Commands (for OpenCode)
```bash
# Navigate to dashboard
# 1. Login with test user
# 2. Click profile icon → "Dashboard" or navigate to /dashboard
# 3. Should display user info, booking count

# View booking history
# 1. Click "Booking History" tab
# 2. Should show all past bookings in table format
# 3. Each booking shows: event name, date, seats, amount, status
# 4. Click on a booking row → expands to show QR codes

# Download ticket
# 1. Click "Download Ticket" button on a booking
# 2. Browser downloads PDF file
# 3. PDF contains: event details, seat info, QR code, booking ref

# Edit profile
# 1. Click "Account Settings"
# 2. Edit name field → submit
# 3. Should call PUT /api/users/profile with new data
# 4. Success message displayed
# 5. Profile name updated immediately

# Test responsive on mobile
# 1. Open DevTools → Toggle device toolbar (375px width)
# 2. Booking history converts to card layout
# 3. All interactive elements remain accessible
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 6: Event Organizer Features & Analytics Dashboard

### Objectives
- Build event creation form for organizers
- Create analytics dashboard showing real-time seat availability and revenue
- Build event management pages (edit, cancel, view attendees)
- Implement role-based access control (ORGANIZER role only)

### Deliverables
```
src/
├── components/
│   ├── organizer/
│   │   ├── EventForm.jsx (create/edit event with all fields)
│   │   ├── VenueSelector.jsx (dropdown to choose existing venue)
│   │   ├── PricingTierBuilder.jsx (table to add/edit pricing tiers)
│   │   ├── CapacityDashboard.jsx (real-time seat counts: available/held/booked)
│   │   ├── RevenueChart.jsx (revenue trend over time)
│   │   ├── BookingsList.jsx (all bookings for an event, with filters)
│   │   ├── AttendeeList.jsx (names, emails, seat assignments)
│   │   └── EventStatusBadge.jsx (DRAFT, PUBLISHED, STARTED, COMPLETED)
│   └── analytics/
│       ├── EventAnalyticsPage.jsx
│       └── AnalyticsChart.jsx (using Chart.js or Recharts)
├── pages/
│   ├── OrganizerDashboard.jsx
│   ├── CreateEventPage.jsx
│   ├── EditEventPage.jsx
│   └── EventAnalyticsPage.jsx
├── hooks/
│   ├── useEventForm.js (create/update event)
│   ├── useEventAnalytics.js (fetch analytics with polling)
│   └── useOrganizerEvents.js (fetch organizer's events)
└── guards/
    └── OrganizerRoute.jsx (role-based access control)
```

### Acceptance Criteria
- EventForm: title, description, category, date, time, venue, capacity, status fields
- Form validation: required fields, date must be future, capacity > 0
- VenueSelector: dropdown of existing venues or option to create new
- PricingTierBuilder: table to add rows (tierName, price, seatRange), total seats match capacity
- Create event submit: POST `/api/events` with all data
- Edit event: pre-populate form, PUT `/api/events/{id}`
- CapacityDashboard: displays available/held/booked seat counts, real-time updates every 30s
- RevenueChart: line graph showing cumulative revenue over time (last 7 days)
- BookingsList: all bookings for event, filterable by status (pending/confirmed/cancelled)
- AttendeeList: CSV export button, search by name/email
- Only organizer who created event can edit/view analytics (authorization check)
- OrganizerRoute component restricts access to users with ORGANIZER role
- Event status badge shows: DRAFT (can edit), PUBLISHED (live), STARTED (in progress), COMPLETED

### Testing Commands (for OpenCode)
```bash
# Navigate to organizer dashboard
# 1. Login as ORGANIZER user
# 2. Navigate to /organizer/dashboard
# 3. Should show list of organizer's events with create button

# Create new event
# 1. Click "Create New Event"
# 2. Fill form: title, description, date (30 days out), venue, capacity, tiers
# 3. Add 2 pricing tiers: VIP (100 seats, 500 price), GA (400 seats, 200 price)
# 4. Click "Publish Event"
# 5. API call: POST /api/events with full payload
# 6. Redirect to event details page

# View event analytics
# 1. Click event in dashboard → "View Analytics"
# 2. Capacity dashboard shows: Available (500), Held (5), Booked (45)
# 3. Numbers update every 30s (simulate by making purchases in another window)
# 4. Revenue chart shows cumulative earnings over time

# Download attendee list
# 1. Click "Attendees" tab
# 2. Click "Export CSV"
# 3. Browser downloads CSV with: name, email, seat number, booking date

# Test authorization
# 1. Login as CUSTOMER user
# 2. Try to access /organizer/dashboard
# 3. Should redirect to /dashboard or show 403 Forbidden
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 7: Advanced Features & Performance Optimization

### Objectives
- Implement search autocomplete for event titles and locations
- Add wishlist/favorites functionality for events
- Implement service worker for offline support
- Optimize images and lazy loading
- Add dark/light theme toggle

### Deliverables
```
src/
├── components/
│   ├── search/
│   │   └── SearchAutocomplete.jsx (async dropdown with debounce)
│   ├── common/
│   │   ├── ThemeToggle.jsx (dark/light mode)
│   │   └── Image.jsx (lazy loading wrapper)
│   └── wishlist/
│       ├── WishlistButton.jsx (add/remove from favorites)
│       └── WishlistPage.jsx (display favorite events)
├── hooks/
│   ├── useLocalStorage.js (persist wishlist)
│   ├── useTheme.js (dark/light mode state)
│   └── useIntersectionObserver.js (lazy image loading)
├── utils/
│   └── imageOptimization.js (generate responsive image URLs)
├── service-worker/
│   └── sw.js (cache API responses, offline fallback)
└── styles/
    └── themes.css (dark and light theme variables)
```

### Acceptance Criteria
- Search autocomplete: debounced API call to `GET /api/events/search?q=` with dropdown results
- Autocomplete shows: event title, date, location, thumbnail
- Clicking result navigates to event detail
- Wishlist: heart icon on event cards, toggle add/remove to favorites
- Wishlist persisted in localStorage, synced with backend if user logged in
- WishlistPage: displays all favorited events, sortable by date/title
- Theme toggle: switches between light and dark CSS variables
- Theme preference persisted in localStorage
- Images use srcset for responsive sizes (mobile: 400px, tablet: 600px, desktop: 800px)
- Lazy loading images: only load when visible in viewport (Intersection Observer)
- Service worker caches API responses: event lists, event details (5 min TTL)
- Offline mode: show cached data if network unavailable, sync when back online
- Performance: Lighthouse score > 80 (mobile), < 3s First Contentful Paint

### Testing Commands (for OpenCode)
```bash
# Test search autocomplete
# 1. Click search bar on homepage
# 2. Type "te" → should debounce and call API
# 3. Results dropdown appears with matching events
# 4. Click result → navigate to event detail

# Test wishlist
# 1. Click heart icon on event card → should fill/outline
# 2. Check localStorage: localStorage.getItem('wishlist') should contain event ID
# 3. Navigate to /wishlist → should display favorited events
# 4. Click heart again → remove from wishlist

# Test theme toggle
# 1. Click theme toggle button in header
# 2. Page background/text colors should invert (light → dark, dark → light)
# 3. Refresh page → theme persists (check localStorage)

# Test image lazy loading
# 1. Open DevTools → Network → Images
# 2. Navigate to events page
# 3. Scroll down → images below fold should not load yet
# 4. Scroll to image location → image loads
# 5. Check network panel: requests only for visible images

# Test service worker caching
# 1. Open DevTools → Application → Service Workers
# 2. Should show registered SW for event portal
# 3. Go online, load events page
# 4. Go offline (DevTools → Network → Offline)
# 5. Page should still show cached events list
# 6. Go back online → sync any changes

# Check performance
# 1. Open DevTools → Lighthouse
# 2. Run audit (mobile)
# 3. Score should be > 80
# 4. FCP (First Contentful Paint) should be < 3s
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 8: Testing, Deployment & Documentation

### Objectives
- Write unit tests for components and hooks
- Create integration tests for critical user flows
- Set up E2E testing with Playwright
- Create user documentation and help pages
- Prepare deployment configuration

### Deliverables
```
src/
├── __tests__/
│   ├── components/
│   │   ├── LoginForm.test.jsx
│   │   ├── SeatMap.test.jsx
│   │   └── CheckoutStepper.test.jsx
│   ├── hooks/
│   │   ├── useSeats.test.js
│   │   └── useCheckout.test.js
│   └── integration/
│       ├── BookingFlow.test.jsx (login → select seats → checkout)
│       └── SeatLocking.test.jsx (concurrency: two users same seat)
├── e2e/
│   ├── auth.spec.js (Playwright)
│   ├── booking.spec.js
│   └── organizer.spec.js
├── docs/
│   ├── USER_GUIDE.md (how to browse, book, manage tickets)
│   ├── ORGANIZER_GUIDE.md (create events, view analytics)
│   ├── API_INTEGRATION.md (for developers using our platform)
│   └── FAQ.md
├── public/
│   └── help/ (static help pages)
└── root/
    ├── .github/workflows/ci.yml (GitHub Actions)
    ├── docker-compose.yml
    ├── Dockerfile
    ├── .env.example
    └── vercel.json (or netlify.toml)
```

### Acceptance Criteria
- Component tests: LoginForm validates email, password; handles submit, errors
- Hook tests: useSeats polling updates correctly, handles errors
- useCheckout test: validates cart, submits booking, handles payment errors
- Integration test: full booking flow (login → search → select seats → payment → confirmation)
- SeatLocking test: simulate two browser windows holding same seat simultaneously
- E2E tests: Playwright scripts for auth, booking, organizer dashboard
- All critical user flows have E2E tests
- Unit test coverage > 80% for components and hooks
- USER_GUIDE.md: screenshots, step-by-step instructions for booking
- ORGANIZER_GUIDE.md: how to create events, set pricing, view analytics
- FAQ.md: common issues, troubleshooting
- GitHub Actions CI/CD: runs tests on PR, builds on merge to main
- Docker image builds React app with Nginx
- Vercel/Netlify deployment configuration ready (environment variables documented)

### Testing Commands (for OpenCode)
```bash
# Run unit tests
npm test

# Run specific test file
npm test SeatMap.test.jsx

# Watch mode for development
npm test -- --watch

# Run E2E tests
npm run test:e2e

# Generate coverage report
npm test -- --coverage

# Build Docker image
docker build -t event-portal-frontend .

# Start with Docker
docker run -p 3000:80 event-portal-frontend

# Deploy to Vercel (requires Vercel CLI)
vercel deploy --prod

# Run CI locally (GitHub Actions)
act -j test

# Build for production
npm run build
# Check dist/ folder contains optimized assets
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Summary

| Phase | Focus | Key Deliverable | Complexity |
|-------|-------|-----------------|-----------|
| 1 | Foundation & Auth | Login/Register pages | ⭐ |
| 2 | Event Browsing | Search, filter, pagination | ⭐⭐ |
| 3 | **Seat Selection** | **Interactive map with real-time locking (KILL SHOT)** | ⭐⭐⭐ |
| 4 | Checkout & Payment | Stripe integration, multi-step flow | ⭐⭐⭐ |
| 5 | User Dashboard | Booking history, QR codes, downloads | ⭐⭐ |
| 6 | Organizer Features | Event creation, analytics, attendee lists | ⭐⭐⭐ |
| 7 | Optimization | Search, wishlist, theme, offline support | ⭐⭐ |
| 8 | Testing & Deploy | Full test coverage, Docker, CI/CD | ⭐⭐ |

**Estimated Frontend Development:** 5-7 weeks (depending on animation polish and payment integration complexity)

---

## Key Technical Notes

- **State Management**: Use Zustand or Context API for cart/checkout state (avoid Redux complexity)
- **Real-time Updates**: Polling every 10-30s for seat statuses (consider WebSocket upgrade later)
- **Responsive Design**: Mobile-first approach with Tailwind breakpoints (sm, md, lg, xl)
- **Accessibility**: WCAG 2.1 AA compliance (alt text on images, semantic HTML, keyboard navigation)
- **Performance**: Code splitting per route, image optimization, service worker caching
- **Error Handling**: User-friendly messages, graceful degradation if backend unavailable
- **Testing**: Jest + React Testing Library for components, Playwright for E2E
