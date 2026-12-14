// OwnerRez Lock Manager: Guest Activity dashboard.
// Served and loaded by the integration itself; the layout comes from the
// integration over the websocket API, so entity IDs are always current.
//
// Whole dashboard:   strategy: { type: custom:ownerrez-lock-manager }
// One view:          views: [{ strategy: { type: custom:ownerrez-lock-manager } }]
// Optional key:      entry_id (pick one property when several are set up)

const STRATEGY = "ownerrez-lock-manager";
const TITLE = "Guest Activity";

async function fetchViews(config, hass) {
  const msg = { type: "ownerrez_lock_manager/dashboard" };
  if (config.entry_id) msg.entry_id = config.entry_id;
  const result = await hass.callWS(msg);
  return result.views;
}

function errorView(err) {
  return {
    title: TITLE,
    path: "guest-activity",
    cards: [
      {
        type: "markdown",
        content:
          "## OwnerRez Lock Manager\n\n" +
          `Could not build the Guest Activity dashboard: ${err?.message || err}`,
      },
    ],
  };
}

class OwnerRezDashboardStrategy extends HTMLElement {
  static noEditor = true;

  static getCreateSuggestions() {
    return { title: TITLE, icon: "mdi:door-open" };
  }

  static async generate(config, hass) {
    try {
      return { title: config.title || TITLE, views: await fetchViews(config, hass) };
    } catch (err) {
      return { title: TITLE, views: [errorView(err)] };
    }
  }
}

class OwnerRezViewStrategy extends HTMLElement {
  static async generate(config, hass) {
    let view;
    try {
      [view] = await fetchViews(config, hass);
    } catch (err) {
      view = errorView(err);
    }
    // Title, path and icon belong to the view entry that uses this strategy.
    const { title, path, icon, ...rest } = view;
    return rest;
  }
}

if (!customElements.get(`ll-strategy-dashboard-${STRATEGY}`)) {
  customElements.define(`ll-strategy-dashboard-${STRATEGY}`, OwnerRezDashboardStrategy);
}
if (!customElements.get(`ll-strategy-view-${STRATEGY}`)) {
  customElements.define(`ll-strategy-view-${STRATEGY}`, OwnerRezViewStrategy);
}

// Lists the dashboard under "Community dashboards" in Add Dashboard (HA 2026.5+).
window.customStrategies = window.customStrategies || [];
if (!window.customStrategies.some((s) => s.type === STRATEGY)) {
  window.customStrategies.push({
    type: STRATEGY,
    strategyType: "dashboard",
    name: "OwnerRez Guest Activity",
    description: "Bookings, guest arrival, lock code health and door activity.",
    documentationURL: "https://github.com/trentrae/Ownerrez_Lock_Manager#dashboard",
  });
}
