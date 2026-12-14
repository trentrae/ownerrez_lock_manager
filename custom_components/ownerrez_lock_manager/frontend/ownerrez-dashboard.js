// OwnerRez Lock Manager: Guest Activity dashboard.
// Served and loaded by the integration itself; the layout comes from the
// integration over the websocket API, so entity IDs are always current.
//
// Whole dashboard:  strategy: { type: custom:ownerrez-lock-manager }
// One view (tab):   views: [{ strategy: { type: custom:ownerrez-lock-manager } }]
// Sections:         in a Sections view, Add section → "OwnerRez: Guest Stay"
//                   and "OwnerRez: Door Activity" (custom:ownerrez-guest-stay,
//                   custom:ownerrez-door-activity)
// Optional key:     entry_id (pick one property when several are set up)

// Wrapped so it is safe to load as a module or a classic script, even twice.
(() => {
  const STRATEGY = "ownerrez-lock-manager";
  const TITLE = "Guest Activity";
  const DOCS = "https://github.com/trentrae/Ownerrez_Lock_Manager#dashboard";

  const SECTIONS = [
    {
      type: "ownerrez-guest-stay",
      part: "stay",
      name: "OwnerRez: Guest Stay",
      description: "Next booking, current stay, lock code health and manual controls.",
    },
    {
      type: "ownerrez-door-activity",
      part: "activity",
      name: "OwnerRez: Door Activity",
      description: "Lock control, recent unlock events and door history.",
    },
  ];

  async function fetchDashboard(config, hass) {
    const msg = { type: "ownerrez_lock_manager/dashboard" };
    if (config.entry_id) msg.entry_id = config.entry_id;
    return hass.callWS(msg);
  }

  function errorCard(err) {
    return {
      type: "markdown",
      content:
        "## OwnerRez Lock Manager\n\n" +
        `Could not build the Guest Activity dashboard: ${err?.message || err}`,
    };
  }

  function errorView(err) {
    return { title: TITLE, path: "guest-activity", cards: [errorCard(err)] };
  }

  class OwnerRezDashboardStrategy extends HTMLElement {
    static noEditor = true;

    static getCreateSuggestions() {
      return { title: TITLE, icon: "mdi:door-open" };
    }

    static async generate(config, hass) {
      try {
        const { views } = await fetchDashboard(config, hass);
        return { title: config.title || TITLE, views };
      } catch (err) {
        return { title: TITLE, views: [errorView(err)] };
      }
    }
  }

  class OwnerRezViewStrategy extends HTMLElement {
    static async generate(config, hass) {
      let view;
      try {
        [view] = (await fetchDashboard(config, hass)).views;
      } catch (err) {
        view = errorView(err);
      }
      // Title, path and icon belong to the view entry that uses this strategy.
      const { title, path, icon, ...rest } = view;
      return rest;
    }
  }

  function sectionStrategy({ type, part }) {
    return class extends HTMLElement {
      static getStubConfig() {
        return { type: `custom:${type}` };
      }

      static async generate(config, hass) {
        try {
          const { entries } = await fetchDashboard(config, hass);
          return entries[0].sections[part];
        } catch (err) {
          return { type: "grid", cards: [errorCard(err)] };
        }
      }
    };
  }

  function define(tag, cls) {
    if (!customElements.get(tag)) customElements.define(tag, cls);
  }

  define(`ll-strategy-dashboard-${STRATEGY}`, OwnerRezDashboardStrategy);
  define(`ll-strategy-view-${STRATEGY}`, OwnerRezViewStrategy);
  for (const section of SECTIONS) {
    define(`ll-strategy-section-${section.type}`, sectionStrategy(section));
  }

  // Pickers: "Community dashboards" in Add Dashboard (HA 2026.5+) and the custom
  // group in a Sections view's Add section dialog.
  const pickerEntries = [
    {
      type: STRATEGY,
      strategyType: "dashboard",
      name: "OwnerRez Guest Activity",
      description: "Bookings, guest arrival, lock code health and door activity.",
    },
    ...SECTIONS.map(({ type, name, description }) => ({
      type,
      strategyType: "section",
      name,
      description,
    })),
  ];
  window.customStrategies = window.customStrategies || [];
  for (const entry of pickerEntries) {
    const known = window.customStrategies.some(
      (s) => s.type === entry.type && s.strategyType === entry.strategyType
    );
    if (!known) window.customStrategies.push({ ...entry, documentationURL: DOCS });
  }
})();
