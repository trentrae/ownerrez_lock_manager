# OwnerRez Lock Manager for Home Assistant

**Version:** 2.0.17  
[![HACS][hacs-badge]][hacs-url]

Automatically manage smart lock codes for your vacation rental property by syncing booking data from OwnerRez. Lock codes are programmed a configurable number of minutes before guest check-in and automatically removed at checkout — all configured through the Home Assistant UI with no YAML editing required.

---

## Features

### 🔄 Automatic Synchronization
- Fetches booking data from OwnerRez API every hour
- Identifies the next upcoming booking automatically
- Syncs guest information, arrival/departure times, and door codes

### 🔐 Smart Lock Management
- Programs lock codes a configurable time before check-in (default: 5 minutes)
- Removes codes automatically at checkout time
- Supports multiple locks (front door, back door, garage, etc.)
- Uses door codes directly from OwnerRez (no code generation needed)
- Startup recovery: if HA restarts mid-stay, locks are re-programmed automatically

### 📱 Notifications
Notifications appear in HA notifications and, if a Mobile Notify Target is
set, on your phone. Each is sent **once per stay**, and the title names the
guest on the booking (for example **Sheri Checked In**):
- **<Guest> Checked In:** the guest's first unlock with their code
- **<Guest>'s Code Not Programmed:** the code could not be put on every lock
- **<Guest>'s Old Code Still on Lock:** after checkout, their code could not be cleared

Routine events (booking synced, code activated, reminders, checkout, automatic
repairs) are written to the Home Assistant log only, and every unlock is
recorded in the logbook (Recent Unlock Events).

### 📊 Monitoring
- Nine sensor entities expose real-time booking and lock status
- Three binary sensors for same-day check-in, guest arrival, and lock readiness
- Three button entities for manual control
- Three callable HA services

---

## Requirements

- **Home Assistant** 2024.1.0 or newer
- **HACS** (for managed installation and updates)
- **OwnerRez Account** with API access
- **Smart Locks** compatible with Home Assistant  
  - Z-Wave locks via the `zwave_js` integration (default)
  - Or any lock that supports the `lock.set_usercode` / `lock.clear_usercode` services

---

## Installation via HACS (Recommended for v2.0.1+)

### Step 1: Add the Custom Repository in HACS

1. Open **HACS** in your Home Assistant sidebar
2. Click the three-dot menu (⋮) in the top-right corner
3. Select **Custom repositories**
4. Paste `https://github.com/trentrae/Ownerrez_Lock_Manager` in the URL field
5. Select **Integration** as the category
6. Click **Add**

### Step 2: Install the Integration

1. Search for **OwnerRez Lock Manager** in HACS → Integrations
2. Open it and install the latest release (**v2.0.5**)
3. **Restart Home Assistant**

### Step 3: Add the Integration via UI

1. Go to **Settings → Devices & Services → Add Integration**
2. Search for **OwnerRez Lock Manager**
3. **Step 1 — Credentials:** Enter your OwnerRez email, API token (`pt_...`), and Property ID
   - Your token is under **OwnerRez → Settings → API**
   - Your Property ID is in the URL when viewing a property
4. **Step 2 — Locks:** Configure your lock entities and options (see below)
5. Click **Submit** — credentials are validated against the live API before saving

### Step 4: Get Future Updates

When a new version is released, HACS will show an update badge. Click **Update** in HACS and restart HA — no YAML files to touch.

> Already on v2.x? Updating to **v2.0.5** is in-place through HACS and does not require re-adding the integration.

---

## Configuration Reference

All settings are entered through the UI. No `secrets.yaml` or package YAML files are needed.

| Field | Description | Example |
|-------|-------------|---------|
| **OwnerRez Email** | Your OwnerRez login email | `you@example.com` |
| **API Token** | Token from OwnerRez → Settings → API | `pt_abc123...` |
| **Property ID** | Numeric ID from the OwnerRez property URL | `386633` |
| **Lock Entities** | Select your lock entities from Home Assistant | `lock.front_door, lock.back_door` |
| **Code Slots** | Code slot number for each lock (same order) | `5,5` |
| **Primary Lock** | Select the main lock used for arrival detection | `lock.front_door` |
| **Mobile Notify Target** | Optional phone or notify target (pick from the list or type one). Check-in and problem alerts are sent here as well as to HA notifications | `notify.mobile_app_iphone` |
| **Lock Service Type** | `zwave_js` (default) or `lock` | `zwave_js` |
| **Check-in Buffer Minutes** | Minutes before check-in to activate code | `5` |
| **Lookahead Days** | How many days ahead to fetch bookings | `90` |
| **Lookback Days** | How many days back to fetch bookings | `7` |

To change any setting after setup: **Settings → Devices & Services → OwnerRez Lock Manager → Configure**

---

## Entities Created

### Sensors

| Entity | Description |
|--------|-------------|
| `sensor.ownerrez_next_booking` | Next booking ID with full details as attributes |
| `sensor.ownerrez_next_guest_name` | Upcoming guest name |
| `sensor.ownerrez_next_checkin_date` | Upcoming check-in date |
| `sensor.ownerrez_locks_programmed` | Number of locks currently programmed |
| `sensor.ownerrez_current_guest` | Current guest name |
| `sensor.ownerrez_current_checkin` | Current check-in datetime |
| `sensor.ownerrez_current_checkout` | Current checkout datetime |
| `sensor.ownerrez_current_lock_code` | Active door code *(hidden by default)* |
| `sensor.ownerrez_booking_status` | `idle` / `booking_pending` / `code_active` / `guest_in` |

### Binary Sensors

| Entity | Description |
|--------|-------------|
| `binary_sensor.ownerrez_same_day_checkin` | `On` when today is a guest check-in day |

### Buttons

| Entity | Action |
|--------|--------|
| `button.ownerrez_activate_guest_code_early` | Program locks immediately |
| `button.ownerrez_clear_guest_code` | Clear locks and reset booking state |
| `button.ownerrez_refresh_bookings` | Force API refresh now |

### Services

| Service | Description |
|---------|-------------|
| `ownerrez_lock_manager.activate_code_early` | Same as the button |
| `ownerrez_lock_manager.clear_guest_code` | Same as the button |
| `ownerrez_lock_manager.refresh_bookings` | Same as the button |

---

## Dashboard

The integration ships a built-in **Guest Activity** dashboard (v2.0.16+). It is
generated from your live entities each time it loads, so there are no entity IDs
to copy and nothing to update after an upgrade. It shows the next booking, the
current stay, same-day check-in alerts, lock programming health with a per-lock
list, manual controls, lock control, recent unlock events and door activity.

**As its own dashboard (Home Assistant 2026.5+):** Settings → Dashboards →
**Add Dashboard** → under *Community dashboards*, pick **OwnerRez Guest
Activity**.

**On older versions, or by hand:** create an empty dashboard, open its raw
configuration editor and use:

```yaml
strategy:
  type: custom:ownerrez-lock-manager
```

**As a tab in an existing dashboard, from the UI (v2.0.17+):** open the
dashboard, click the pencil (edit), then **+** to add a view. Name it *Guest
Activity*, keep the view type **Sections**, and save. In the new tab click
**Create section** and pick **OwnerRez: Guest Stay** from the custom
section list; do the same for **OwnerRez: Door Activity**.

**As a tab in an existing dashboard, in YAML:** add a view, open its ⋮ menu →
**Edit in YAML**, and use:

```yaml
title: Guest Activity
path: guest-activity
icon: mdi:door-open
strategy:
  type: custom:ownerrez-lock-manager
```

With several properties, the dashboard has one view per property. To show a
single property in a view, add `entry_id: <config entry id>` under `strategy`.

To customize the layout, open the dashboard's ⋮ menu and choose **Take
control**. This turns it into normal cards you can edit, but it no longer
updates itself.

## Dashboard Cards

Prefer to build your own? The cards below can be pasted into a **Manual Card**
(raw YAML editor). Entity IDs may differ on your system; check them in
Settings → Entities.

### Full Property Dashboard

```yaml
type: vertical-stack
cards:
  - type: entities
    title: 📅 Next Booking
    entities:
      - entity: sensor.ownerrez_next_guest_name
        name: Guest
        icon: mdi:account-arrow-right
      - entity: sensor.ownerrez_next_checkin_date
        name: Check-in Date
        icon: mdi:calendar-check
      - entity: sensor.ownerrez_next_booking
        name: Booking ID
        icon: mdi:calendar-clock
      - type: attribute
        entity: sensor.ownerrez_next_booking
        attribute: check_in_time
        name: Check-in Time
        icon: mdi:clock-in
      - type: attribute
        entity: sensor.ownerrez_next_booking
        attribute: departure
        name: Check-out Date
        icon: mdi:calendar-remove
  - type: entities
    title: 🏠 Current Stay
    entities:
      - entity: sensor.ownerrez_booking_status
        name: Status
        icon: mdi:home-clock
      - entity: binary_sensor.ownerrez_guest_arrived
        name: Guest Arrived
        icon: mdi:account-check
      - entity: sensor.ownerrez_current_guest
        name: Guest Name
        icon: mdi:account
      - entity: sensor.ownerrez_current_checkin
        name: Check-in
        icon: mdi:calendar-arrow-right
      - entity: sensor.ownerrez_current_checkout
        name: Check-out
        icon: mdi:calendar-arrow-left
      - entity: sensor.ownerrez_locks_programmed
        name: Locks Programmed
        icon: mdi:lock-check
  - type: conditional
    conditions:
      - entity: binary_sensor.ownerrez_same_day_checkin
        state: "on"
    card:
      type: markdown
      content: >
        ## 🔔 Same-Day Check-in Today!

        **{{ states('sensor.ownerrez_next_guest_name') }}**
        is checking in today at
        {{ state_attr('sensor.ownerrez_next_checkin_date', 'check_in_time') }}.
  - type: entities
    title: 🔧 Manual Controls
    entities:
      - entity: button.ownerrez_activate_guest_code_early
      - entity: button.ownerrez_clear_guest_code
      - entity: button.ownerrez_refresh_bookings
```

### Same-Day Check-in Alert Card

Add this card anywhere on your dashboard — it only appears on check-in days:

```yaml
type: conditional
conditions:
  - entity: binary_sensor.ownerrez_same_day_checkin
    state: "on"
card:
  type: entities
  title: 🔔 Check-in Today
  entities:
    - entity: binary_sensor.ownerrez_same_day_checkin
      name: Same-Day Check-in
    - entity: sensor.ownerrez_next_guest_name
      name: Arriving Guest
    - entity: sensor.ownerrez_next_checkin_date
      name: Check-in Date
    - type: attribute
      entity: sensor.ownerrez_next_checkin_date
      attribute: check_in_time
      name: Check-in Time
```

### Booking Status Card

```yaml
type: entities
title: Current Booking
entities:
  - entity: sensor.ownerrez_booking_status
    name: Status
  - entity: sensor.ownerrez_current_guest
    name: Guest Name
  - entity: sensor.ownerrez_current_checkin
    name: Check-in
  - entity: sensor.ownerrez_current_checkout
    name: Check-out
  - entity: sensor.ownerrez_locks_programmed
    name: Locks Programmed
```

### Lock Programming Health Card (v2.0.4+)

Paste this into a manual card to see lock readiness at a glance and detailed
per-lock slot verification in one place.

```yaml
type: vertical-stack
cards:
  - type: entities
    title: 🔐 Lock Programming Health
    show_header_toggle: false
    entities:
      - entity: binary_sensor.ownerrez_all_locks_programmed
        name: All Locks Programmed
      - entity: sensor.ownerrez_locks_programmed
        name: Programmed Lock Count
      - entity: sensor.ownerrez_lock_programming_status
        name: Programming Status
      - type: attribute
        entity: sensor.ownerrez_lock_programming_status
        attribute: summary
        name: Summary
      - type: attribute
        entity: sensor.ownerrez_lock_programming_status
        attribute: programmed_locks
        name: Programmed
      - type: attribute
        entity: sensor.ownerrez_lock_programming_status
        attribute: total_locks
        name: Total Locks
      - type: attribute
        entity: sensor.ownerrez_lock_programming_status
        attribute: unknown_locks
        name: Unknown
      - type: attribute
        entity: sensor.ownerrez_lock_programming_status
        attribute: stale_locks
        name: Old / Wrong Codes

  - type: markdown
    title: Per-Lock Status
    content: >
      {% set lines = state_attr('sensor.ownerrez_lock_programming_status', 'per_lock_status') %}
      {% if lines %}
      {{ lines | join('\n') }}
      {% else %}
      No lock status data yet.
      {% endif %}
```

### Next Booking Card

```yaml
type: entities
title: Next Booking
entities:
  - entity: sensor.ownerrez_next_guest_name
    name: Guest
  - entity: sensor.ownerrez_next_checkin_date
    name: Check-in Date
  - entity: sensor.ownerrez_next_booking
    name: Booking ID
  - type: attribute
    entity: sensor.ownerrez_next_booking
    attribute: check_in_time
    name: Check-in Time
  - type: attribute
    entity: sensor.ownerrez_next_booking
    attribute: door_code
    name: Door Code
```

### Manual Controls Card

```yaml
type: entities
title: Manual Controls
entities:
  - entity: button.ownerrez_activate_guest_code_early
  - entity: button.ownerrez_clear_guest_code
  - entity: button.ownerrez_refresh_bookings
```

---

## How It Works

### 1. Data Retrieval
Every hour, the integration queries the OwnerRez API to fetch bookings in a rolling window (configurable lookback + lookahead). Data is also refreshed on HA startup.

### 2. Booking Selection
The next booking is selected by:
- Filtering for `type: booking` and `status: active`
- Filtering out bookings whose **checkout datetime** (date + `check_out` time) has already passed
- Sorting by arrival date and selecting the earliest

### 3. Lock Programming
A point-in-time callback is registered for `(check-in time − buffer)`. When it fires:
- Each configured lock has its code slot cleared then set with the OwnerRez door code
- State is persisted to HA storage (survives restarts)

### 4. Checkout
A point-in-time callback is registered for the exact checkout datetime. When it fires:
- Each configured lock has its code slot cleared
- State is reset and persisted
- A fresh API fetch runs immediately (to catch same-day incoming guests)

### 5. Startup Recovery
On every HA start and hourly refresh, the integration checks whether the current time falls within an expected active window. If locks should be programmed but aren't (e.g., after an unexpected HA restart), they are programmed automatically.

### 6. Guest Arrival Detection
All configured lock entities are watched for state changes to `unlocked` while a guest code is active:
- **Every unlock** → logbook entry + mobile door-activity notification (if configured)
- **First unlock** → HA persistent notification + mobile first-arrival notification

---

## Troubleshooting

### No Booking Data
1. Go to **Settings → Devices & Services → OwnerRez Lock Manager**
2. Check `sensor.ownerrez_next_booking` — if state is `unavailable`, check HA logs
3. Use **Developer Tools → Services → `ownerrez_lock_manager.refresh_bookings`** to force a refresh
4. Verify API credentials via **Configure** on the integration page

### Locks Not Programming
1. Confirm your lock entity IDs exist: **Developer Tools → States**, search for `lock.`
2. Test manually: **Developer Tools → Services → `zwave_js.set_lock_usercode`** with your entity + slot
3. Check HA logs for `OwnerRez:` prefixed messages
4. Verify a door code is assigned to the booking in OwnerRez (**Booking → Arrival tab**)

### Codes Not Clearing at Checkout
1. Check `sensor.ownerrez_booking_status` — if it's still `code_active` after checkout time, press **Clear Guest Code** button
2. Check HA logs for any service-call errors on the lock entities

### API Errors
- **401 Unauthorized** → Regenerate your API token in OwnerRez → Settings → API
- **Connection error** → Check HA internet access; OwnerRez API base: `https://api.ownerrez.com/v2`

---

## Migrating from the YAML Package Version

If you previously used `ownerrez_lock_manager.yaml` in your `/config/packages/` folder:

1. Install this integration via HACS and configure it through the UI
2. Remove (or comment out) the `!include_dir_named packages` line from `configuration.yaml` if this was the only package, **OR** simply delete `/config/packages/ownerrez_lock_manager.yaml`
3. Remove the OwnerRez-related lines from `secrets.yaml` (they are no longer needed)
4. Restart Home Assistant
5. Update any dashboard cards to use the new entity IDs listed above

---

## Security Notes

- API credentials are stored in HA's encrypted config entry storage — not in plain-text YAML files
- The door code sensor (`sensor.ownerrez_current_lock_code`) is hidden from the entity list by default
- Credentials never leave your network except for direct calls to `api.ownerrez.com`
- Door codes are cleared from locks at checkout and from HA state after checkout

---

## Changelog

### v2.0.17
- Notifications are now sent once per stay and only when they matter: **<Guest> Checked In** (first unlock with the guest code), **<Guest>'s Code Not Programmed**, and **<Guest>'s Old Code Still on Lock**. Titles name the guest on the booking. Routine events go to the log, and the phone no longer gets a push for every unlock
- Added the Guest Activity dashboard as two sections, **OwnerRez: Guest Stay** and **OwnerRez: Door Activity**, in the Add section picker, so it can be added as a tab to an existing dashboard from the UI

### v2.0.16
- Added a built-in **Guest Activity** dashboard: pick "OwnerRez Guest Activity" under Community dashboards in Add Dashboard (HA 2026.5+), or use `strategy: type: custom:ownerrez-lock-manager`. It is generated from live entities, so entity IDs never need editing
- Fixed guest arrival detection on Z-Wave locks: keypad unlocks with the guest code were logged as "Unknown user" because Z-Wave JS reports the lock state before the notification naming the user slot. The integration now waits up to 5 seconds for that notification
- Every integration alert (check-in, repairs, checkout, reminders, failures, guest arrived) now goes to the phone as well as Home Assistant notifications when a Mobile Notify Target is set; Guest Arrived is sent as high priority
- Mobile Notify Target now lists mobile app phones (`notify.mobile_app_*`) and other notify targets, accepts a typed value, and can be cleared

### v2.0.15
- Lock programming health now reads real slot contents from Z-Wave JS, so active codes no longer drop to "unknown" 10 minutes after programming and a slot only counts as programmed when it holds the current guest code
- Added `stale_locks` (old or wrong codes in guest slots) to the lock programming sensors and the health card example
- Added automatic slot repair on each refresh: re-programs guest slots that are empty or hold a different code while a code is active, and clears old codes from guest slots when none is active
- Fixed old guest codes staying on the locks when a new booking was picked up before checkout cleared the previous code (for example after a restart); the old code is now cleared first and the new code is programmed on schedule
- Check-in and checkout timers are now restored after a Home Assistant restart, and a passed checkout always clears the guest slots
- Programming and clearing now wait for the lock to confirm the change instead of accepting unverified results whenever slot data exists
- Canceled or removed OwnerRez bookings are now detected; their stored booking is dropped and any active code is cleared

### v2.0.14
- Fixed integration failing to load on Home Assistant 2025.5+ ("Unable to import component") by replacing the removed `async_track_state_change` helper with `async_track_state_change_event`
- Added automatic check-in recovery: if strict pre-check clear verification fails, the integration now immediately retries with direct programming fallback so check-in can complete without manual button presses
- Added clear retry/recovery notifications so blocked state appears only when both strict and fallback programming paths fail

### v2.0.13
- Added a manual Activate Now override path so strict pre-check clear verification does not block manual emergency programming
- Manual override can accept unverified Z-Wave slot telemetry when attributes stay unknown, and logs a warning plus a dashboard notification to verify lock health

### v2.0.12
- Added strict pre-check-in clear verification passes across configured lock slots; check-in programming is now blocked if old codes cannot be verified cleared on all locks
- Removed optimistic slot-state success marking so `code_active` no longer appears healthy unless programming verification actually succeeds on every lock

### v2.0.11
- Improved lock programming health fallback so idle locks without slot telemetry show as cleared instead of unknown when no guest code is active

### v2.0.10
- Fixed notification and log text encoding artifacts (mojibake) so Home Assistant popups show clean plain text

### v2.0.9
- Updated lock programming health to prefer Z-Wave JS slot state tracking (notifications + recent write cache) before generic entity attributes
- Improved idle-state display for Z-Wave locks so health does not remain unknown when no guest code is active

### v2.0.8
- Fixed `sensor.ownerrez_booking_status` to prioritize active-stay time window, preventing incorrect `booking_pending` while a guest is currently in stay
- Fixed `binary_sensor.ownerrez_same_day_checkin` to suppress same-day alert during an active stay and use next booking check-in datetime when available

### v2.0.7
- Added `binary_sensor.ownerrez_guest_arrived` so the dashboard can show a direct arrived/not-arrived state
- Updated the current-stay dashboard example to include the guest-arrived indicator

### v2.0.6
- Updated arrival detection so any configured lock can mark the guest as arrived on first valid unlock use
- Kept the Z-Wave notification path active so lock user/slot data can still be attributed when available

### v2.0.5
- Added a current time/date guard so the coordinator does not switch to or program a future guest before the current guest's checkout time
- Updated manual clear behavior during an active stay to preserve current booking context instead of advancing to the next booking

### v2.0.4
- Added retry + verification logic for lock programming at check-in to reduce partial/missed programming on multi-lock setups
- Added retry + verification logic for lock clearing at checkout, plus short post-checkout re-check passes for locks that still report programmed
- Updated `sensor.ownerrez_locks_programmed` to report verified programmed count instead of assuming all locks are programmed when active
- Added `sensor.ownerrez_lock_programming_status` with per-lock status details for dashboard troubleshooting
- Added `binary_sensor.ownerrez_all_locks_programmed` for at-a-glance dashboard readiness checks

### v2.0.3
- Split the active/current booking from the next arriving booking so dashboards can show the upcoming guest during an active stay
- Persist the next arriving booking so it can be promoted after checkout even if the OwnerRez API is temporarily unreachable
- Fixed `binary_sensor.ownerrez_same_day_checkin` to track the next actual arrival instead of the current stay
- Tightened door-activity attribution so Z-Wave unlocks prefer the reported lock user/slot instead of always crediting the current guest

### v2.0.2
- Fixed device `sw_version` to correctly reflect the installed version
- Added `sensor.ownerrez_next_guest_name` — upcoming guest name as a dedicated sensor
- Added `sensor.ownerrez_next_checkin_date` — upcoming check-in date as a dedicated sensor
- Added `binary_sensor.ownerrez_same_day_checkin` — turns On on the day of a check-in for dashboard highlights and automations
- Added full property dashboard card examples to the README (including same-day alert card)

### v2.0.1
- Installation/upgrade instructions updated for the current HACS flow

### v2.0.0
- Full rewrite as a proper Python custom component
- HACS-managed installation and one-click updates
- All configuration via Home Assistant UI (no YAML editing)
- Startup recovery: auto-programs locks if HA restarts mid-stay
- Persistent state via HA storage (survives restarts)
- Point-in-time callbacks replace minute-by-minute polling for efficiency
- Added `sensor.ownerrez_booking_status` for easy automations/dashboards
- Added options flow for reconfiguring without reinstalling
- Same-day check-in/check-out handled correctly (immediate API refresh post-checkout)

### v1.3.3
- Fixed same-day checkout/check-in booking sensor datetime filter
- Force REST sensor refresh after checkout

### v1.3.2
- Updated to modern Home Assistant automation syntax

### v1.2.0
- Fixed duplicate YAML key errors
- Removed code generation (uses OwnerRez codes only)

### v1.0.0
- Initial release

---

## Support & Contributing

- **Issues:** [GitHub Issues](https://github.com/trentrae/Ownerrez_Lock_Manager/issues)
- **OwnerRez:** https://www.ownerrez.com
- **Home Assistant:** https://www.home-assistant.io

---

## License

Provided as-is for personal use. Modify and adapt as needed for your specific setup.

[hacs-badge]: https://img.shields.io/badge/HACS-Custom-orange.svg
[hacs-url]: https://hacs.xyz
