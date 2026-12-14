"""Built-in Guest Activity dashboard for OwnerRez Lock Manager.

The frontend strategy in frontend/ownerrez-dashboard.js asks for this layout
over the websocket API each time the dashboard loads. Entity IDs are looked up
by unique ID, so the dashboard keeps working when entities are renamed.
"""
from __future__ import annotations

from string import Template
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN

WS_TYPE_DASHBOARD = f"{DOMAIN}/dashboard"

# Stands in for an entity that is missing or disabled; templates show "–" for it.
_MISSING = "sensor.ownerrez_lock_manager_missing"

# (template key, entity domain, unique_id suffix)
_ENTITIES = (
    ("next_booking", "sensor", "next_booking"),
    ("booking_status", "sensor", "booking_status"),
    ("current_guest", "sensor", "current_guest"),
    ("current_checkin", "sensor", "current_checkin"),
    ("current_checkout", "sensor", "current_checkout"),
    ("locks_programmed", "sensor", "locks_programmed"),
    ("programming_status", "sensor", "lock_programming_status"),
    ("same_day", "binary_sensor", "same_day_checkin"),
    ("activate", "button", "activate_early"),
    ("clear", "button", "clear_code"),
    ("refresh", "button", "refresh"),
)

_NEXT_BOOKING = Template("""## 📅 Next Booking
{%- set nb = '$next_booking' %}
{%- set booking_id = states(nb) %}
{%- if booking_id in ['none', 'unknown', 'unavailable'] %}

No upcoming booking.
{%- else %}

**Guest:** {{ state_attr(nb, 'guest_name') or '–' }}

**Check-in:** {{ state_attr(nb, 'arrival') }} at {{ state_attr(nb, 'check_in_time') }}

**Check-out:** {{ state_attr(nb, 'departure') }} at {{ state_attr(nb, 'check_out_time') }}

**Booking ID:** {{ booking_id }}
{%- endif %}
""")

_CURRENT_STAY = Template("""## 🏠 Current Stay
{%- set st = '$booking_status' %}
{%- set status = states(st) %}
{%- set guest = states('$current_guest') %}
{%- set ci = states('$current_checkin') %}
{%- set co = states('$current_checkout') %}
{%- set lp = '$locks_programmed' %}
{%- set none_states = ['none', 'unknown', 'unavailable'] %}

**Status:** {{ status if status not in none_states else '–' }}

**Guest Arrived:** {{ '✅ Yes' if state_attr(st, 'guest_arrived') else 'No' }}

**Guest Name:** {{ guest if guest not in none_states else '–' }}

**Check-in:** {{ as_timestamp(ci) | timestamp_custom('%a %b %d at %I:%M %p') if ci not in none_states else '–' }}

**Check-out:** {{ as_timestamp(co) | timestamp_custom('%a %b %d at %I:%M %p') if co not in none_states else '–' }}

**Locks Programmed:** {{ states(lp) if states(lp) not in none_states else '–' }} / {{ state_attr(lp, 'total_locks') if state_attr(lp, 'total_locks') is not none else '–' }}
""")

_SAME_DAY = Template("""## 🔔 Same-Day Check-in Today!

**{{ state_attr('$same_day', 'guest_name') }}** is checking in today at {{ state_attr('$same_day', 'check_in_time') }}.
""")

_HEALTH = Template("""## 🔐 Lock Programming Health
{%- set s = '$locks_programmed' %}
{%- set programmed = states(s) | int(-1) %}
{%- set total = state_attr(s, 'total_locks') %}
{%- set cleared = state_attr(s, 'cleared_locks') %}
{%- set unknown = state_attr(s, 'unknown_locks') %}
{%- set stale = state_attr(s, 'stale_locks') %}
{%- set details = state_attr('$programming_status', 'details') %}

**All Locks Programmed:** {{ '–' if programmed < 0 or total is none else ('✅ Yes' if total > 0 and programmed == total else '❌ No') }}

**Programmed:** {{ programmed if programmed >= 0 else '–' }} / {{ total if total is not none else '–' }}

**Cleared:** {{ cleared if cleared is not none else '–' }} · **Unknown:** {{ unknown if unknown is not none else '–' }} · **Old / Wrong Codes:** {{ stale if stale is not none else '–' }}
{%- if details %}

**Per-Lock Status:**
{% for l in details %}
- {{ l.entity_id }} (slot {{ l.slot }}): {{ l.status }} via {{ l.source | default('?') }}
{%- endfor %}
{%- endif %}
""")


def _entity_ids(hass: HomeAssistant, entry_id: str) -> dict[str, str | None]:
    """Map template keys to this entry's current entity IDs."""
    ent_reg = er.async_get(hass)
    return {
        key: ent_reg.async_get_entity_id(domain, DOMAIN, f"{entry_id}_{suffix}")
        for key, domain, suffix in _ENTITIES
    }


def build_parts(
    hass: HomeAssistant, entry_id: str, lock_entities: list[str]
) -> dict[str, list[dict[str, Any]]]:
    """Return the dashboard cards for one config entry, in two groups.

    "stay": next booking, current stay, same-day alert, lock code health and
    manual controls. "activity": lock control, recent unlocks, door history.
    """
    ids = _entity_ids(hass, entry_id)
    values = {key: entity_id or _MISSING for key, entity_id in ids.items()}
    locks = list(dict.fromkeys(lock_entities))  # dedupe, keep order

    column: list[dict[str, Any]] = [
        {"type": "markdown", "content": _NEXT_BOOKING.substitute(values)},
        {"type": "markdown", "content": _CURRENT_STAY.substitute(values)},
    ]
    if ids["same_day"]:
        column.append(
            {
                "type": "conditional",
                "conditions": [{"entity": ids["same_day"], "state": "on"}],
                "card": {"type": "markdown", "content": _SAME_DAY.substitute(values)},
            }
        )
    column.append({"type": "markdown", "content": _HEALTH.substitute(values)})

    buttons = [
        {"entity": ids[key], "name": name}
        for key, name in (
            ("activate", "Activate Guest Code Now"),
            ("clear", "Clear Guest Code"),
            ("refresh", "Refresh Bookings"),
        )
        if ids[key]
    ]
    if buttons:
        column.append({"type": "entities", "title": "🔧 Manual Controls", "entities": buttons})

    activity: list[dict[str, Any]] = []
    if locks:
        activity = [
            {
                "type": "entities",
                "title": "🔒 Lock Control",
                "show_header_toggle": False,
                "entities": locks,
            },
            {
                "type": "logbook",
                "title": "🚪 Recent Unlock Events",
                "entities": locks,
                "hours_to_show": 168,
            },
            {
                "type": "history-graph",
                "title": "📊 Door Activity",
                "entities": [{"entity": lock} for lock in locks],
                "hours_to_show": 24,
            },
        ]
    else:
        activity = [
            {"type": "markdown", "content": "## 🔒 Locks\n\nNo locks are configured for this property."}
        ]

    return {"stay": column, "activity": activity}


def build_view(
    parts: dict[str, list[dict[str, Any]]], *, title: str, path: str
) -> dict[str, Any]:
    """Return the Guest Activity view: the stay column, then the activity cards."""
    cards = [{"type": "vertical-stack", "cards": parts["stay"]}, *parts["activity"]]
    return {"title": title, "path": path, "icon": "mdi:door-open", "cards": cards}


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_TYPE_DASHBOARD,
        vol.Optional("entry_id"): str,
    }
)
@callback
def ws_dashboard(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Return the dashboard for each property, or just the requested one.

    "views" feeds the dashboard and view strategies; "entries" carries each
    property's two sections for the section strategies.
    """
    coordinators: dict[str, Any] = hass.data.get(DOMAIN, {})
    entry_ids = list(coordinators)
    if wanted := msg.get("entry_id"):
        entry_ids = [entry_id for entry_id in entry_ids if entry_id == wanted]
    if not entry_ids:
        connection.send_error(msg["id"], "not_found", "OwnerRez Lock Manager is not set up")
        return

    multiple = len(entry_ids) > 1
    views = []
    entries = []
    for index, entry_id in enumerate(entry_ids, start=1):
        entry = hass.config_entries.async_get_entry(entry_id)
        parts = build_parts(hass, entry_id, coordinators[entry_id].lock_entities)
        views.append(
            build_view(
                parts,
                title=entry.title if multiple and entry else "Guest Activity",
                path=f"guest-activity-{index}" if multiple else "guest-activity",
            )
        )
        entries.append(
            {
                "entry_id": entry_id,
                "title": entry.title if entry else "",
                "sections": {
                    name: {"type": "grid", "cards": cards} for name, cards in parts.items()
                },
            }
        )
    connection.send_result(msg["id"], {"views": views, "entries": entries})
