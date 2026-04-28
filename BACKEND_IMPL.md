# Event Ticketing Portal — Backend Implementation Plan

## Overview
Spring Boot REST API backend with PostgreSQL, JWT authentication, real-time seat locking (concurrency control), and scheduled seat release jobs.

---

## Phase 1: Project Foundation & Core Authentication

### Objectives
- Initialize Spring Boot project with complete dependency management
- Set up PostgreSQL database connection and configuration
- Implement JWT-based authentication system
- Create base entity structure with audit fields (createdAt, updatedAt, createdBy)

### Deliverables
```
src/main/
├── java/com/eventportal/ticketing/
│   ├── config/
│   │   ├── SecurityConfig.java
│   │   ├── CorsConfig.java
│   │   ├── JwtConfig.java
│   │   └── AppConfig.java
│   ├── security/
│   │   ├── JwtUtils.java
│   │   ├── JwtAuthFilter.java
│   │   └── UserDetailsServiceImpl.java
│   ├── entity/
│   │   └── BaseEntity.java (id, createdAt, updatedAt, createdBy)
│   ├── controller/
│   │   └── AuthController.java
│   ├── service/
│   │   └── AuthService.java
│   ├── repository/
│   │   └── UserRepository.java
│   └── TicketingApplication.java
└── resources/
    ├── application.properties
    └── application-dev.properties
```

### Acceptance Criteria
- Spring Boot application starts successfully on port 8080
- PostgreSQL connection established and verified
- JWT token generation endpoint `POST /api/auth/register` returns valid JWT with role
- JWT login endpoint `POST /api/auth/login` returns JWT and userId
- SecurityConfig allows public access to `/api/auth/**` endpoints
- CORS configured for frontend origin (localhost:5173)
- BaseEntity successfully used in User entity with auto-populated audit fields
- `application.properties` contains correct database URL, port, JWT secret, and Spring profiles

### Testing Commands (for OpenCode)
```bash
# Build test
./mvnw clean package -DskipTests

# Start app
./mvnw spring-boot:run

# Health check
curl http://localhost:8080/actuator/health

# Register user
curl -X POST http://localhost:8080/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@example.com","password":"Password@123","role":"CUSTOMER"}'

# Login
curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"Password@123"}'

# Test protected endpoint with JWT
curl -X GET http://localhost:8080/api/users/me \
  -H "Authorization: Bearer <JWT_TOKEN>"
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 2: Event & Venue Management APIs

### Objectives
- Build entity models for Event, Venue, SeatMap, and Pricing Tier
- Create REST endpoints for event browsing, filtering, and details retrieval
- Set up repository and service layer for data persistence
- Implement event search with category, date, and location filtering

### Deliverables
```
src/main/java/com/eventportal/ticketing/
├── entity/
│   ├── Event.java (id, title, description, category, eventDate, location, venueId, status, capacity)
│   ├── Venue.java (id, name, location, totalSeats, createdAt)
│   ├── SeatMap.java (id, venueId, layout - stored as JSON or rows/sections)
│   └── PricingTier.java (id, eventId, tierName, price, seatRange/section)
├── controller/
│   ├── EventController.java
│   └── VenueController.java
├── service/
│   ├── EventService.java
│   └── VenueService.java
├── repository/
│   ├── EventRepository.java (custom query: findByCategory, findByDate, findByLocation)
│   ├── VenueRepository.java
│   ├── SeatMapRepository.java
│   └── PricingTierRepository.java
└── dto/
    ├── EventRequest.java
    ├── EventResponse.java
    ├── VenueResponse.java
    └── SeatMapResponse.java
```

### Acceptance Criteria
- Event entity created with fields: title, description, category, eventDate, location, venueId, status, capacity
- Venue entity created with: name, location, totalSeats
- SeatMap entity created with venueId and seat layout structure
- PricingTier entity created with eventId, tierName, price, and seat mapping
- `POST /api/events` endpoint allows authenticated event organizers to create events
- `GET /api/events` returns paginated list of events with filtering by category, date, location
- `GET /api/events/{id}` returns full event details including venue and pricing tiers
- `GET /api/events/{id}/venue` returns venue layout and seat availability
- All endpoints return proper HTTP status codes (201 for creation, 404 for not found, etc.)
- Database schema correctly reflects all entity relationships

### Testing Commands (for OpenCode)
```bash
# Create event (organizer auth required)
curl -X POST http://localhost:8080/api/events \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <ORGANIZER_JWT>" \
  -d '{
    "title":"Tech Summit 2024",
    "description":"Annual tech conference",
    "category":"Tech",
    "eventDate":"2024-06-15T10:00:00",
    "location":"Convention Center",
    "venueId":1,
    "capacity":500
  }'

# Get all events with pagination
curl "http://localhost:8080/api/events?page=0&size=10"

# Filter by category
curl "http://localhost:8080/api/events?category=Tech"

# Get event details
curl http://localhost:8080/api/events/1

# Get venue and seat layout
curl http://localhost:8080/api/events/1/venue
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 3: Seat Locking & Concurrency Control (THE KILL SHOT)

### Objectives
- Implement seat status model (AVAILABLE, HELD, BOOKED)
- Create seat selection endpoint that applies database-level locking
- Implement 5-minute seat hold mechanism with timestamp tracking
- Create scheduled task to release expired seat holds

### Deliverables
```
src/main/java/com/eventportal/ticketing/
├── entity/
│   ├── Seat.java (id, eventId, seatNumber, section, status[AVAILABLE|HELD|BOOKED], heldBy, heldUntil)
│   └── SeatLock.java (id, seatId, userId, lockTimestamp, expiresAt)
├── controller/
│   └── SeatController.java
├── service/
│   ├── SeatService.java (with @Transactional and database locking)
│   └── SeatReleaseScheduler.java (@Scheduled task)
├── repository/
│   ├── SeatRepository.java (custom query: lockSeatForUpdate, findExpiredHolds)
│   └── SeatLockRepository.java
├── dto/
│   └── SeatLockResponse.java (seatId, status, heldUntil)
└── exception/
    └── SeatAlreadyHeldException.java
```

### Acceptance Criteria
- Seat entity created with: seatNumber, section, status (AVAILABLE|HELD|BOOKED), heldBy, heldUntil
- `POST /api/events/{eventId}/seats/{seatId}/hold` endpoint locks seat for current user for 5 minutes
- Endpoint returns HTTP 409 Conflict if seat is already held by another user
- Endpoint returns HTTP 200 with seat lock timestamp if successful
- `GET /api/events/{eventId}/seats` returns live seat availability (respects HELD status)
- Scheduled task `@Scheduled(fixedDelay=30000)` runs every 30 seconds to release expired holds
- Database-level pessimistic locking used (SELECT FOR UPDATE) in seat holding query
- Multiple concurrent requests to same seat result in only one lock, others get 409
- Lock expiration correctly tracked with timestamp

### Testing Commands (for OpenCode)
```bash
# Hold a seat (5 min lock)
curl -X POST http://localhost:8080/api/events/1/seats/42/hold \
  -H "Authorization: Bearer <CUSTOMER_JWT>"

# Get available seats (see held status)
curl "http://localhost:8080/api/events/1/seats"

# Try to hold same seat from another user (should fail)
curl -X POST http://localhost:8080/api/events/1/seats/42/hold \
  -H "Authorization: Bearer <OTHER_CUSTOMER_JWT>"

# Release hold manually (if not yet booked)
curl -X POST http://localhost:8080/api/events/1/seats/42/release \
  -H "Authorization: Bearer <CUSTOMER_JWT>"
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 4: Booking Engine & Payment Processing

### Objectives
- Create booking entity model with status tracking
- Implement booking creation endpoint that reserves held seats
- Integrate payment processing (Stripe or mock payment gateway)
- Create booking confirmation with ticket generation

### Deliverables
```
src/main/java/com/eventportal/ticketing/
├── entity/
│   ├── Booking.java (id, userId, eventId, seatIds[], totalAmount, status[PENDING|CONFIRMED|CANCELLED], createdAt)
│   └── Ticket.java (id, bookingId, seatId, qrCode, bookingReference, isUsed, createdAt)
├── controller/
│   └── BookingController.java
├── service/
│   ├── BookingService.java (handles booking creation and seat transition to BOOKED)
│   └── PaymentService.java (mock or Stripe integration)
├── repository/
│   ├── BookingRepository.java
│   └── TicketRepository.java
├── dto/
│   ├── BookingRequest.java (seatIds, paymentDetails)
│   ├── BookingResponse.java (bookingId, status, totalAmount, tickets[])
│   └── TicketResponse.java (ticketId, qrCode, bookingReference)
└── util/
    └── QRCodeGenerator.java
```

### Acceptance Criteria
- Booking entity created with: userId, eventId, seatIds, totalAmount, status, createdAt
- Ticket entity created with: bookingId, seatId, qrCode, bookingReference
- `POST /api/bookings` endpoint accepts booking request with held seat IDs
- Endpoint verifies all seats are held by current user and still valid
- Total price calculated based on seat pricing tiers
- Payment processed (mock or real integration)
- On successful payment: seats transition from HELD to BOOKED, booking status set to CONFIRMED
- Tickets generated with unique QR code and booking reference
- `GET /api/bookings/{id}` returns booking details with all tickets
- `GET /api/bookings/user/{userId}` returns user's booking history
- HTTP 400 if booking request contains expired holds or already booked seats
- HTTP 402 if payment fails

### Testing Commands (for OpenCode)
```bash
# Create booking with held seats
curl -X POST http://localhost:8080/api/bookings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <CUSTOMER_JWT>" \
  -d '{
    "eventId": 1,
    "seatIds": [42, 43],
    "paymentMethod": "STRIPE",
    "paymentToken": "tok_visa"
  }'

# Get booking details
curl http://localhost:8080/api/bookings/1 \
  -H "Authorization: Bearer <CUSTOMER_JWT>"

# Get user booking history
curl http://localhost:8080/api/bookings/user/me \
  -H "Authorization: Bearer <CUSTOMER_JWT>"

# Download ticket with QR code
curl http://localhost:8080/api/tickets/1/download \
  -H "Authorization: Bearer <CUSTOMER_JWT>"
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 5: Real-time Analytics & Capacity Dashboard

### Objectives
- Build analytics endpoints for event organizers
- Track real-time seat availability, revenue, and booking trends
- Implement organizer dashboard data endpoints
- Add caching for expensive queries

### Deliverables
```
src/main/java/com/eventportal/ticketing/
├── entity/
│   ├── BookingAnalytics.java (cache: eventId, totalRevenue, bookingsCount, seatsSold, seatsHeld)
│   └── EventMetrics.java (calculated view)
├── controller/
│   └── AnalyticsController.java
├── service/
│   ├── AnalyticsService.java
│   └── CacheService.java (@Cacheable for analytics queries)
└── repository/
    └── AnalyticsRepository.java (custom native queries for aggregations)
```

### Acceptance Criteria
- `GET /api/analytics/events/{eventId}/capacity` returns available/held/booked seat counts
- `GET /api/analytics/events/{eventId}/revenue` returns total revenue, average ticket price, booking count
- `GET /api/analytics/events/{eventId}/trends` returns hourly booking trends
- Endpoints require ORGANIZER role authorization
- Results cached for 5 minutes to reduce database load
- HTTP 403 if user is not the event organizer

### Testing Commands (for OpenCode)
```bash
# Get event capacity status
curl http://localhost:8080/api/analytics/events/1/capacity \
  -H "Authorization: Bearer <ORGANIZER_JWT>"

# Get revenue analytics
curl http://localhost:8080/api/analytics/events/1/revenue \
  -H "Authorization: Bearer <ORGANIZER_JWT>"

# Get booking trends
curl http://localhost:8080/api/analytics/events/1/trends \
  -H "Authorization: Bearer <ORGANIZER_JWT>"
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 6: Email Notifications & QR Code Distribution

### Objectives
- Integrate email service (SendGrid or mock)
- Send confirmation emails with QR codes and booking references
- Create email templates for different event types
- Implement async email sending to avoid blocking requests

### Deliverables
```
src/main/java/com/eventportal/ticketing/
├── service/
│   ├── EmailService.java (async @Service using @Async or message queue)
│   └── QRCodeService.java (generate and attach to emails)
├── config/
│   └── EmailConfig.java
├── dto/
│   └── EmailPayload.java (bookingId, recipientEmail, etc.)
└── resources/templates/
    ├── booking-confirmation.html
    ├── event-reminder.html
    └── ticket-download.html
```

### Acceptance Criteria
- Booking confirmation email sent automatically after successful payment
- Email contains: event details, seat numbers, booking reference, QR code as attachment
- QR code encodes unique ticket ID for venue entry verification
- Emails sent asynchronously (non-blocking)
- Fallback mechanism if email service fails (log error, allow booking to proceed)
- Email template dynamically populated with booking/event data
- Emails respect user timezone for event reminders (24 hours before)

### Testing Commands (for OpenCode)
```bash
# Trigger test email (admin endpoint)
curl -X POST http://localhost:8080/api/admin/test-email \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <ADMIN_JWT>" \
  -d '{"bookingId":1}'

# Verify email in logs (async execution)
# tail -f logs/application.log | grep "Email sent"
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 7: Security Hardening & Rate Limiting

### Objectives
- Implement rate limiting on sensitive endpoints
- Add API key authentication for organizer integrations
- Implement request validation and sanitization
- Add security headers and HTTPS enforcement

### Deliverables
```
src/main/java/com/eventportal/ticketing/
├── config/
│   └── RateLimitConfig.java
├── security/
│   ├── RateLimitInterceptor.java
│   └── ApiKeyAuthFilter.java
└── util/
    └── InputValidator.java
```

### Acceptance Criteria
- Rate limiting: max 10 requests/minute on `/api/auth/login`, max 100 requests/minute on other endpoints
- Rate limit headers returned in HTTP response (X-RateLimit-Remaining, X-RateLimit-Reset)
- API key authentication available for server-to-server integrations
- All user inputs validated (email format, password strength, seat numbers valid range)
- CORS headers properly set (no overly permissive wildcard)
- Security headers added: X-Frame-Options, X-Content-Type-Options, Strict-Transport-Security
- CSRF tokens enforced on state-changing requests

### Testing Commands (for OpenCode)
```bash
# Test rate limiting (should fail after 10 requests in 60s)
for i in {1..15}; do
  curl -X POST http://localhost:8080/api/auth/login \
    -H "Content-Type: application/json" \
    -d '{"username":"test","password":"test"}' \
    -w "Response: %{http_code}\n"
done

# Test with API key
curl -X GET http://localhost:8080/api/events \
  -H "X-API-Key: test-api-key-12345"

# Test input validation
curl -X POST http://localhost:8080/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"user","email":"invalid-email","password":"weak"}'
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Phase 8: Testing, Deployment & Documentation

### Objectives
- Write integration tests for all critical APIs
- Create Swagger/OpenAPI documentation
- Prepare deployment configuration (Docker, environment files)
- Final smoke testing before production

### Deliverables
```
src/test/java/com/eventportal/ticketing/
├── controller/
│   ├── AuthControllerTest.java
│   ├── EventControllerTest.java
│   ├── SeatControllerTest.java
│   └── BookingControllerTest.java
└── service/
    └── SeatServiceTest.java (focus: concurrency testing)

src/main/resources/
├── swagger-config.yml
└── openapi.yaml

root/
├── docker-compose.yml (PostgreSQL + Spring Boot)
├── Dockerfile
└── .env.example
```

### Acceptance Criteria
- All CRUD operations have integration tests
- Seat locking concurrency tested with multiple threads
- Auth and authorization tested for all endpoints
- Swagger documentation generated and accessible at `/swagger-ui.html`
- API endpoints documented with request/response examples
- Docker setup allows running full stack locally with one command
- Postman collection exported with all endpoints pre-configured
- Health check endpoint returns 200 with all dependencies

### Testing Commands (for OpenCode)
```bash
# Run all tests
./mvnw test

# Run specific test class
./mvnw test -Dtest=SeatServiceTest

# Generate Swagger docs
./mvnw springdoc-openapi:generate-docs

# Start with Docker
docker-compose up

# Verify Swagger UI
curl http://localhost:8080/swagger-ui.html

# Run smoke tests
./mvnw verify -Psmoke-tests
```

**Phase Status:** ⏳ PENDING  
**Cursor Validation Notes:** (Will be updated after phase completion)

---

## Summary

| Phase | Focus | Key Deliverable | Complexity |
|-------|-------|-----------------|-----------|
| 1 | Foundation & Auth | JWT authentication | ⭐ |
| 2 | Events & Venues | Event browsing APIs | ⭐⭐ |
| 3 | **Seat Locking** | **Concurrency Control (KILL SHOT)** | ⭐⭐⭐ |
| 4 | Booking & Payment | Complete checkout flow | ⭐⭐ |
| 5 | Analytics | Real-time capacity dashboard | ⭐⭐ |
| 6 | Email & QR | Async email with tickets | ⭐ |
| 7 | Security | Rate limiting & validation | ⭐⭐ |
| 8 | Testing & Deploy | Full test coverage & docs | ⭐⭐ |

**Estimated Backend Development:** 6-8 weeks (depending on team size and complexity of payment integration)
