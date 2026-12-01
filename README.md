# ReachInbox — Full-stack Email Job Scheduler

A production-style take-home implementation of a persistent email scheduler using **TypeScript + Express + BullMQ + Redis + PostgreSQL + Elasticsearch + Ethereal SMTP + React + Tailwind**.

## Features

- Real Google OAuth login/session.
- Compose UI with CSV/TXT lead parsing and unique-email count.
- Multiple sender identities stored per user; sender selection during scheduling.
- BullMQ delayed jobs backed by persistent Redis — **no cron jobs**.
- Configurable worker concurrency.
- Redis-atomic sender/hour rate limiting.
- Excess jobs are moved to the next hour rather than dropped.
- Redis-atomic minimum delay between sends across workers/instances.
- DB idempotency claim (`SCHEDULED -> PROCESSING`) prevents two workers from sending the same email record.
- Ethereal SMTP sending with test preview URLs available from the Ethereal message.
- Elasticsearch indexing and search API for email/subject/body.
- Bull Board at `/admin/queues` for live queue visibility.
- Real Slack OAuth + incoming webhook persistence.
- Slack notification exactly once per sender/hour when an hourly limit is first reached.
- Restart-safe Docker Redis/PostgreSQL/Elasticsearch volumes.
- Scheduled and sent/failed dashboard tables with loading/empty states.

## Architecture

```text
React/Tailwind
    |
    | HTTP + session cookie
    v
Express API ---------------------------> Google OAuth
    |                                     Slack OAuth
    |
    +--> PostgreSQL (source of truth)
    |
    +--> Redis/BullMQ
    |       |
    |       +--> delayed email jobs
    |       +--> atomic hourly counters
    |       +--> atomic sender delay lock
    |
    +--> Elasticsearch (search index)
    |
    +--> Worker(s) ---> Ethereal SMTP
    |
    +--> Bull Board (/admin/queues)
```

### Scheduling

When a schedule is submitted, the API:

1. Parses unique email addresses from CSV/TXT.
2. Creates one relational `Email` row per recipient.
3. Computes an initial schedule using `startTime`, `delayBetweenEmailsMs`, and `hourlyLimit`.
4. Adds a BullMQ delayed job for each DB row using a deterministic `jobId` (`email:<emailId>`).
5. Indexes the row in Elasticsearch.

There is **no cron process**. Redis/BullMQ owns the delayed-job timing.

### Restart persistence

PostgreSQL stores email state and Redis is configured with AOF persistence in Docker. A delayed BullMQ job remains in Redis when the API process restarts. On startup the worker reconnects to the same queue and resumes processing existing jobs.

The DB is the source of truth for idempotency. A worker atomically changes an email from `SCHEDULED` to `PROCESSING`; another worker cannot claim that same record. This protects against duplicate sends when multiple workers execute in parallel.

For an ambiguous SMTP failure after the `PROCESSING` claim, the implementation deliberately does **not** automatically retry that email because retrying an unknown SMTP outcome could duplicate a message. The row is marked `FAILED` only when the SMTP call returns an error; the `PROCESSING` state is a conservative at-most-once guard for crash boundaries.

### Rate limiting

Each email stores the requested `hourlyLimit` and `minDelayMs`.

The worker uses Redis Lua scripts for atomic operations:

- `rate:<senderId>:<hour>`: increments only if the sender's hourly quota is still available.
- `delay:<senderId>`: atomically reserves the next allowed send timestamp.

This means the limit is safe across multiple worker processes/containers. If the hourly counter is full, the active BullMQ job is moved into the next hour with `moveToDelayed()` instead of failing or disappearing.

A `rate-notified:<senderId>:<hour>` Redis key provides an atomic `SET NX` gate, so only the first limit hit for that sender/hour sends the Slack alert.

### Load behavior

For 1000+ emails scheduled at the same time:

- PostgreSQL contains an individual durable record per recipient.
- BullMQ contains one delayed job per recipient.
- Worker concurrency is configurable (`WORKER_CONCURRENCY`).
- The sender delay lock serializes actual sends to the configured minimum spacing.
- The hourly counter pushes excess work into future hour windows.
- Workers can run on multiple API/worker instances without relying on local memory for rate state.

## Project structure

```text
.
├── apps/
│   ├── api/
│   │   ├── prisma/schema.prisma
│   │   └── src/
│   │       ├── config/       # validated environment config
│   │       ├── db/           # Prisma
│   │       ├── lib/          # Redis + Elasticsearch clients
│   │       ├── middleware/   # auth guard
│   │       ├── queue/        # BullMQ + worker + Redis rate limiting
│   │       ├── routes/       # auth, Slack, scheduling APIs
│   │       ├── services/     # SMTP, Slack, search
│   │       └── server.ts
│   └── web/
│       └── src/
│           ├── components/   # reusable UI
│           ├── pages/        # login/dashboard
│           ├── lib/          # Axios API client
│           └── types/
├── docker-compose.yml
└── README.md
```

## Requirements

- Node.js 22+
- Docker Desktop / Docker Engine
- Google Cloud OAuth credentials
- Slack app credentials
- Ethereal account credentials (or use the demo-sender endpoint to create an Ethereal test account)

## 1. Start infrastructure

```bash
docker compose up -d postgres redis elasticsearch kibana
```

Services:

- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`
- Elasticsearch: `localhost:9200`
- Kibana: `localhost:5601`

Redis uses an AOF volume, so BullMQ delayed jobs survive API restarts.

## 2. Configure API

```bash
cd apps/api
cp .env.example .env
```

Set at minimum:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/reachinbox
REDIS_URL=redis://localhost:6379
ELASTICSEARCH_URL=http://localhost:9200
SESSION_SECRET=use-a-long-random-secret
ETHEREAL_USER=your-ethereal-user
ETHEREAL_PASS=your-ethereal-password
DEFAULT_SENDER_EMAIL=your-ethereal-from-address
```

### Google OAuth

Create a Web OAuth client in Google Cloud Console and configure:

```text
Authorized redirect URI:
http://localhost:4000/auth/google/callback
```

Set:

```env
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GOOGLE_CALLBACK_URL=http://localhost:4000/auth/google/callback
```

### Slack OAuth

Create a Slack app and enable OAuth. Add the redirect URI:

```text
http://localhost:4000/auth/slack/callback
```

Request the scopes:

```text
chat:write
incoming-webhook
```

Set:

```env
SLACK_CLIENT_ID=...
SLACK_CLIENT_SECRET=...
SLACK_REDIRECT_URI=http://localhost:4000/auth/slack/callback
```

The dashboard's **Connect Slack** button starts the real OAuth flow. The resulting incoming webhook is stored against the logged-in user/tenant. If Slack is disconnected, rate-limit notifications are skipped safely.

## 3. Install and migrate

From the repository root:

```bash
npm install
cd apps/api
npx prisma generate
npx prisma migrate dev --name init
```

## 4. Run

Terminal 1:

```bash
npm run dev:api
```

Terminal 2:

```bash
npm run dev:web
```

Open `http://localhost:5173`.

Bull Board:

```text
http://localhost:4000/admin/queues
```

Default queue credentials are controlled by `BULL_BOARD_USER` / `BULL_BOARD_PASS`.

## API summary

### Auth

- `GET /auth/google`
- `GET /auth/google/callback`
- `GET /auth/me`
- `POST /auth/logout`

### Email scheduling

`POST /api/emails/schedule` as `multipart/form-data`:

```text
subject
body
leads       # CSV/TXT file
startTime   # ISO datetime
senderId
hourlyLimit
delayBetweenEmailsMs
```

Other endpoints:

- `GET /api/emails/scheduled`
- `GET /api/emails/sent`
- `GET /api/emails/search?q=alice`
- `GET /api/emails/senders`
- `POST /api/emails/senders/ethereal-demo`

### Slack

- `GET /auth/slack/connect`
- `GET /auth/slack/callback`
- `POST /auth/slack/disconnect`

## Configurable throughput

Example:

```env
WORKER_CONCURRENCY=10
MAX_EMAILS_PER_HOUR=200
MIN_SEND_DELAY_MS=2000
```

The UI also stores a per-schedule hourly limit and minimum delay on every email. This lets different campaigns have different throttling policies while the environment values provide safe defaults.

## Demo / restart test

1. Start Docker infrastructure.
2. Start API and frontend.
3. Login with Google.
4. Optionally connect Slack.
5. Open **Compose new email**.
6. Enter subject/body and upload a CSV containing 10–20 email addresses.
7. Pick a start time 30–60 seconds in the future.
8. Set `Delay = 2000ms` and `Hourly limit = 3` for an obvious demo.
9. Open the Scheduled tab and Bull Board.
10. Stop the API process while jobs are still delayed.
11. Start the API again.
12. BullMQ reconnects to Redis and the delayed jobs continue without re-creating the schedule.
13. Open Sent to show completed jobs.
14. With a limit of 3, the fourth job is moved to the next hour and Slack receives the rate-limit notification if connected.

## Elasticsearch verification

Search is available from the backend:

```bash
curl -b cookie.txt 'http://localhost:4000/api/emails/search?q=example'
```

Kibana is also available at `http://localhost:5601` for inspecting the `emails` index.

## Assumptions / trade-offs

- Ethereal is a fake SMTP service, so this implementation optimizes for deterministic demonstration rather than real-world deliverability.
- The database is authoritative for email state; Elasticsearch is a search projection. Search indexing failures do not corrupt send state.
- Redis is authoritative for distributed rate-limit/delay coordination.
- The implementation favors **at-most-once sending** at the SMTP crash boundary. A process crash after SMTP accepts a message but before PostgreSQL records `SENT` is intentionally not retried automatically because doing so can duplicate the email.
- A production system would add a provider-level idempotency key or provider message API supporting idempotency, plus an operational reconciliation workflow for ambiguous `PROCESSING` records.
- The frontend intentionally keeps the UI small and focused on the assignment flows; Bull Board provides the deeper queue operations view.
