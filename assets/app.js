/* 五百站 SiteAtlas · 交互：深浅色、搜索与筛选、地址栏状态、快捷键 */
(function () {
  "use strict";

  /* ---------- 深浅色 ---------- */

  var root = document.documentElement;
  var THEME_KEY = "siteatlas:theme";
  var toggle = document.getElementById("theme-toggle");

  function syncToggle() {
    var dark = root.getAttribute("data-theme") === "dark";
    var label = dark ? "切换为浅色模式" : "切换为深色模式";
    toggle.setAttribute("aria-label", label);
    toggle.title = label;
    toggle.querySelector("span").textContent = dark ? "浅色" : "深色";
  }

  toggle.addEventListener("click", function () {
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try {
      localStorage.setItem(THEME_KEY, next);
    } catch (error) {
      /* 隐私模式下写不进去，不影响使用 */
    }
    syncToggle();
  });
  syncToggle();

  /* ---------- 筛选 ---------- */

  var cards = Array.prototype.slice.call(document.querySelectorAll(".card"));
  var DEFAULTS = { q: "", cat: "all", tiers: "", lang: "all", type: "all" };
  var state = { q: "", cat: "all", tiers: "", lang: "all", type: "all" };
  var els = {
    q: document.getElementById("q"),
    catChips: Array.prototype.slice.call(document.querySelectorAll("[data-cat-btn]")),
    tierBtns: Array.prototype.slice.call(document.querySelectorAll(".tier-btn")),
    lang: document.getElementById("lang"),
    type: document.getElementById("type"),
    count: document.getElementById("count"),
    empty: document.getElementById("empty"),
    reset: document.getElementById("reset"),
    emptyQuery: document.getElementById("empty-query"),
  };

  function isDefault() {
    return Object.keys(DEFAULTS).every(function (key) {
      return state[key] === DEFAULTS[key];
    });
  }

  function apply() {
    var query = state.q.trim().toLowerCase();
    var tiers = state.tiers;
    var shown = 0;
    for (var index = 0; index < cards.length; index++) {
      var card = cards[index];
      var data = card.dataset;
      var visible =
        (!query || data.search.indexOf(query) !== -1) &&
        (state.cat === "all" || data.cat === state.cat) &&
        (!tiers || tiers.indexOf(data.tier) !== -1) &&
        (state.lang === "all" ||
          (state.lang === "other" ? data.lang !== "en" && data.lang !== "zh" : data.lang === state.lang)) &&
        (state.type === "all" || data.type === state.type);
      card.hidden = !visible;
      if (visible) shown++;
    }
    els.count.innerHTML = isDefault()
      ? "<strong>" + shown + "</strong> 个站点"
      : "显示 <strong>" + shown + "</strong> / " + cards.length + " 个站点";
    els.empty.hidden = shown !== 0;
    els.emptyQuery.textContent = query ? "“" + state.q.trim() + "”" : "";
    els.reset.hidden = isDefault();
    syncControls();
    syncHash();
  }

  function syncControls() {
    els.catChips.forEach(function (chip) {
      chip.setAttribute("aria-pressed", chip.dataset.catBtn === state.cat ? "true" : "false");
    });
    els.tierBtns.forEach(function (button) {
      button.setAttribute("aria-pressed", state.tiers.indexOf(button.dataset.tier) !== -1 ? "true" : "false");
    });
    els.lang.value = state.lang;
    els.type.value = state.type;
    if (els.q.value !== state.q) els.q.value = state.q;
  }

  function syncHash() {
    var parts = [];
    if (state.q) parts.push("q=" + encodeURIComponent(state.q));
    if (state.cat !== "all") parts.push("cat=" + encodeURIComponent(state.cat));
    if (state.tiers) parts.push("tiers=" + state.tiers);
    if (state.lang !== "all") parts.push("lang=" + state.lang);
    if (state.type !== "all") parts.push("type=" + encodeURIComponent(state.type));
    var hash = parts.length ? "#" + parts.join("&") : "";
    if (location.hash !== hash) {
      history.replaceState(null, "", hash || location.pathname + location.search);
    }
  }

  function readHash() {
    if (!location.hash) return;
    var params = new URLSearchParams(location.hash.slice(1));
    if (params.get("q")) state.q = params.get("q").slice(0, 80);
    if (params.get("cat")) state.cat = params.get("cat").slice(0, 40);
    if (params.get("tiers")) state.tiers = params.get("tiers").toUpperCase().replace(/[^SABC]/g, "");
    if (params.get("lang")) state.lang = params.get("lang").slice(0, 10);
    if (params.get("type")) state.type = params.get("type").slice(0, 20);
  }

  /* 输入与事件 */

  var timer = 0;
  els.q.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(function () {
      state.q = els.q.value;
      apply();
    }, 120);
  });

  els.q.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      if (els.q.value) {
        els.q.value = "";
        state.q = "";
        apply();
      } else {
        els.q.blur();
      }
    }
  });

  els.catChips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      state.cat = chip.dataset.catBtn;
      apply();
    });
  });

  els.tierBtns.forEach(function (button) {
    button.addEventListener("click", function () {
      var tier = button.dataset.tier;
      state.tiers = state.tiers.indexOf(tier) !== -1
        ? state.tiers.replace(tier, "")
        : (state.tiers + tier).split("").sort().join("");
      apply();
    });
  });

  els.lang.addEventListener("change", function () {
    state.lang = els.lang.value;
    apply();
  });

  els.type.addEventListener("change", function () {
    state.type = els.type.value;
    apply();
  });

  els.reset.addEventListener("click", function () {
    Object.keys(DEFAULTS).forEach(function (key) {
      state[key] = DEFAULTS[key];
    });
    apply();
  });

  document.addEventListener("keydown", function (event) {
    var target = event.target;
    var typing = target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.tagName === "SELECT" || target.isContentEditable);
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      els.q.focus();
      els.q.select();
    } else if (!typing && event.key === "/") {
      event.preventDefault();
      els.q.focus();
    }
  });

  readHash();
  apply();
})();
