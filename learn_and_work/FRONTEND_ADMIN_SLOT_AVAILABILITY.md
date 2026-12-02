# Learn & Work — Frontend Admin: Slot Availability

Guide for implementing **close / reopen session slots** in the frontend admin panel.

Base URL: `/api/learn-and-work/`

---

## Concept

- Every day (17–26 Dec 2026) has the **same 3 sessions**.
- By default, every zone + date + session is **Available**.
- Admin only creates/updates a `SlotAvailability` row when they need to **close** (or later **reopen**) a slot.
- Public booking UI should call `GET /sessions/` to show Available / Closed / Booked.

---

## Fixed reference data (hardcode in frontend)

### Zones (10)

```ts
export const ZONES = [
  "Career Planning",
  "CIM Member Space",
  "Health & Emergency Care",
  "Industry & Automation",
  "ICT & Smart Technology",
  "Beauty & Wellness",
  "Agriculture & Urban Farming",
  "Fashion & Textile",
  "Hospitality & Tourism",
  "Security & Surveillance",
] as const;
```

### Dates (10) — use this exact string format

```ts
export const DATES = [
  "17 December 2026",
  "18 December 2026",
  "19 December 2026",
  "20 December 2026",
  "21 December 2026",
  "22 December 2026",
  "23 December 2026",
  "24 December 2026",
  "25 December 2026",
  "26 December 2026",
] as const;
```

### Sessions (same every day)

```ts
export const SESSIONS = [
  {
    code: "A",
    session: "SESSION A",
    time: "9:30 AM – 11:30 AM",
    capacity: "1 Group (15–20 students)",
  },
  {
    code: "B",
    session: "SESSION B",
    time: "12:00 PM – 2:00 PM",
    capacity: "1 Group (15–20 students)",
  },
  {
    code: "C",
    session: "SESSION C",
    time: "3:00 PM – 5:00 PM",
    capacity: "1 Group (15–20 students)",
  },
] as const;
```

> **Important:** `zone`, `date`, and `time` strings must match the backend exactly (including the en dash `–` in times, not a hyphen `-`).

---

## Admin UI flow (recommended)

1. Admin selects a **Zone**.
2. Admin selects a **Date**.
3. Load sessions for that zone+date via `GET /sessions/`.
4. Show 3 cards (A / B / C) with status:
   - `Available` — open for booking
   - `Closed` — admin closed it
   - `Booked` — already has a booking
5. Actions:
   - If Available → **Close slot**
   - If Closed → **Reopen slot**
   - If Booked → disable close/reopen (or show read-only; booking already blocks it)

```
┌─────────────────────────────────────────────┐
│  Zone: [ Career Planning          ▾ ]       │
│  Date: [ 26 December 2026         ▾ ]       │
├─────────────────────────────────────────────┤
│  SESSION A   9:30 AM – 11:30 AM   Available │  [ Close ]
│  SESSION B   12:00 PM – 2:00 PM   Closed    │  [ Reopen ]
│  SESSION C   3:00 PM – 5:00 PM    Booked    │  (disabled)
└─────────────────────────────────────────────┘
```

---

## APIs

### 1. Get session status for zone + date (public)

Use this to render the admin grid and the public booking step.

```http
GET /api/learn-and-work/sessions/?zone=Career%20Planning&date=26%20December%202026
```

**Response**

```json
{
  "zone": "Career Planning",
  "date": "26 December 2026",
  "slots": [
    {
      "code": "A",
      "session": "SESSION A",
      "time": "9:30 AM – 11:30 AM",
      "capacity": "1 Group (15–20 students)",
      "is_available": true,
      "is_closed": false,
      "is_booked": false,
      "status": "Available"
    },
    {
      "code": "B",
      "session": "SESSION B",
      "time": "12:00 PM – 2:00 PM",
      "capacity": "1 Group (15–20 students)",
      "is_available": false,
      "is_closed": true,
      "is_booked": false,
      "status": "Closed"
    },
    {
      "code": "C",
      "session": "SESSION C",
      "time": "3:00 PM – 5:00 PM",
      "capacity": "1 Group (15–20 students)",
      "is_available": false,
      "is_closed": false,
      "is_booked": true,
      "status": "Booked"
    }
  ]
}
```

| Field | Meaning |
|-------|---------|
| `is_available` | Can be booked now (`!is_closed && !is_booked`) |
| `is_closed` | Admin closed this slot |
| `is_booked` | A booking already exists |
| `status` | `"Available"` \| `"Closed"` \| `"Booked"` |

---

### 2. List close/open overrides

```http
GET /api/learn-and-work/slot-availability/
GET /api/learn-and-work/slot-availability/?zone=Career%20Planning
GET /api/learn-and-work/slot-availability/?zone=Career%20Planning&date=26%20December%202026
GET /api/learn-and-work/slot-availability/?is_available=false
```

**Query filters:** `zone`, `date`, `time`, `is_available`

**Item shape**

```json
{
  "id": 12,
  "zone": "Career Planning",
  "date": "26 December 2026",
  "time": "9:30 AM – 11:30 AM",
  "is_available": false,
  "created_at": "2026-12-02T06:00:00Z",
  "updated_at": "2026-12-02T06:00:00Z"
}
```

---

### 3. Close a slot

If no override row exists yet → **POST** create with `is_available: false`.

```http
POST /api/learn-and-work/slot-availability/
Content-Type: application/json

{
  "zone": "Career Planning",
  "date": "26 December 2026",
  "time": "9:30 AM – 11:30 AM",
  "is_available": false
}
```

**Success:** `201` + created object (includes `id`).

**Conflict:** unique on `(zone, date, time)` — if a row already exists, use PATCH instead (see below).

---

### 4. Reopen a slot

```http
PATCH /api/learn-and-work/slot-availability/{id}/
Content-Type: application/json

{
  "is_available": true
}
```

Or close again later:

```http
PATCH /api/learn-and-work/slot-availability/{id}/
Content-Type: application/json

{
  "is_available": false
}
```

---

### 5. Delete override (optional)

Deletes the override row → slot falls back to default **Available** (unless booked).

```http
DELETE /api/learn-and-work/slot-availability/{id}/
```

---

## Suggested frontend logic

```ts
type SessionSlot = {
  code: "A" | "B" | "C";
  session: string;
  time: string;
  capacity: string;
  is_available: boolean;
  is_closed: boolean;
  is_booked: boolean;
  status: "Available" | "Closed" | "Booked";
};

async function loadSlots(zone: string, date: string) {
  const res = await fetch(
    `/api/learn-and-work/sessions/?zone=${encodeURIComponent(zone)}&date=${encodeURIComponent(date)}`
  );
  return res.json() as Promise<{ zone: string; date: string; slots: SessionSlot[] }>;
}

/** Close: create override if missing, else patch existing */
async function closeSlot(zone: string, date: string, time: string) {
  const listRes = await fetch(
    `/api/learn-and-work/slot-availability/?zone=${encodeURIComponent(zone)}&date=${encodeURIComponent(date)}&time=${encodeURIComponent(time)}`
  );
  const existing = await listRes.json();
  const row = Array.isArray(existing) ? existing[0] : existing?.results?.[0];

  if (row?.id) {
    return fetch(`/api/learn-and-work/slot-availability/${row.id}/`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ is_available: false }),
    });
  }

  return fetch(`/api/learn-and-work/slot-availability/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ zone, date, time, is_available: false }),
  });
}

async function reopenSlot(id: number) {
  return fetch(`/api/learn-and-work/slot-availability/${id}/`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ is_available: true }),
  });
}
```

### Finding the override `id` for Reopen

After `GET /sessions/`, if status is `Closed`, look up the override:

```http
GET /api/learn-and-work/slot-availability/?zone=...&date=...&time=...&is_available=false
```

Use the returned `id` for PATCH reopen.

Alternatively keep a local map after listing overrides for that zone+date.

---

## Auth notes

| Endpoint | Access |
|----------|--------|
| `GET /sessions/` | Public (`AllowAny`) |
| `GET/POST /slot-availability/` | Authenticated (default DRF permissions) |
| `PATCH/DELETE /slot-availability/{id}/` | Authenticated |
| `POST /bookings/` | Public |
| `GET /bookings/` | Authenticated (admin list) |

Send the same admin auth headers/token you use for other CIM admin APIs.

---

## Booking list (existing)

```http
GET /api/learn-and-work/bookings/?zone=Career%20Planning&date=26%20December%202026
```

Useful on the same admin page to show who booked a **Booked** slot.

---

## Edge cases

1. **Close a booked slot** — UI should prefer not allowing this; even if closed, `status` prefers Closed when both flags apply after refresh. Bookings already exist independently.
2. **Duplicate close POST** — unique constraint on `(zone, date, time)`. Prefer list → PATCH if exists, else POST.
3. **String mismatch** — wrong date/time string = slot won't match. Always use the constants above.
4. **Default open** — no row in `slot-availability` means Available (unless booked). You do **not** need to seed all combinations.

---

## Checklist

- [ ] Zone + Date selectors using exact string constants
- [ ] Load `GET /sessions/?zone=&date=` when either changes
- [ ] Render 3 session cards with status badge
- [ ] Close → POST or PATCH `is_available: false`
- [ ] Reopen → PATCH `is_available: true`
- [ ] Disable actions when `is_booked`
- [ ] Refresh sessions after close/reopen
- [ ] Handle auth errors on write endpoints
- [ ] (Optional) show linked bookings for Booked slots
