/* 五百站 SiteAtlas · 交互：外观切换、筛选搜索、快速预览、快捷键 */
(function () {
  "use strict";

  var root = document.documentElement;
  var THEME_KEY = "siteatlas:theme";
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  var peek = document.getElementById("peek");

  /* ---------- 外观 ---------- */

  var themeBtn = document.getElementById("theme-toggle");
  var themeMeta = document.querySelector('meta[name="theme-color"]');

  function theme() {
    return root.getAttribute("data-theme") === "light" ? "light" : "dark";
  }

  function paintChrome(value) {
    if (themeMeta) themeMeta.setAttribute("content", value === "dark" ? "#0a0a0a" : "#f5f5f7");
    if (themeBtn) {
      var label = value === "dark" ? "切换到浅色外观" : "切换到深色外观";
      themeBtn.setAttribute("aria-label", label);
      themeBtn.title = label;
    }
  }

  function setTheme(next) {
    root.setAttribute("data-theme", next);
    paintChrome(next);
    try {
      localStorage.setItem(THEME_KEY, next);
    } catch (error) {
      /* 隐私模式下写不进去，不影响使用 */
    }
  }

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = theme() === "dark" ? "light" : "dark";
      if (document.startViewTransition && !reduceMotion.matches) {
        document.startViewTransition(function () {
          setTheme(next);
        });
      } else {
        setTheme(next);
      }
    });
  }
  paintChrome(theme());

  /* ---------- 筛选 ---------- */

  var cards = Array.prototype.slice.call(document.querySelectorAll(".card"));
  var DEFAULTS = { q: "", cat: "all", tiers: "", lang: "all", type: "all" };
  var state = { q: "", cat: "all", tiers: "", lang: "all", type: "all" };
  var $ = function (id) {
    return document.getElementById(id);
  };
  var els = { q: $("q"), count: $("count"), empty: $("empty"), emptyQuery: $("empty-query"), reset: $("reset") };
  var catBtns = Array.prototype.slice.call(document.querySelectorAll("[data-cat-btn]"));
  var tierBtns = Array.prototype.slice.call(document.querySelectorAll("[data-tier-btn]"));
  var langSelects = Array.prototype.slice.call(document.querySelectorAll('[data-select="lang"]'));
  var typeSelects = Array.prototype.slice.call(document.querySelectorAll('[data-select="type"]'));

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
    if (els.count) {
      els.count.innerHTML = isDefault()
        ? "<strong>" + shown + "</strong> 个站点"
        : "显示 <strong>" + shown + "</strong> / " + cards.length + " 个站点";
    }
    if (els.empty) els.empty.hidden = shown !== 0;
    if (els.emptyQuery) els.emptyQuery.textContent = query ? "“" + state.q.trim() + "”" : "";
    if (els.reset) els.reset.hidden = isDefault();
    syncControls();
    syncHash();
  }

  function syncControls() {
    catBtns.forEach(function (button) {
      button.setAttribute("aria-pressed", button.dataset.catBtn === state.cat ? "true" : "false");
    });
    tierBtns.forEach(function (button) {
      button.setAttribute("aria-pressed", state.tiers.indexOf(button.dataset.tierBtn) !== -1 ? "true" : "false");
    });
    langSelects.forEach(function (select) {
      select.value = state.lang;
    });
    typeSelects.forEach(function (select) {
      select.value = state.type;
    });
    if (els.q && els.q.value !== state.q) els.q.value = state.q;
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

  var timer = 0;
  if (els.q) {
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
  }

  catBtns.forEach(function (button) {
    button.addEventListener("click", function () {
      state.cat = button.dataset.catBtn;
      apply();
    });
  });

  tierBtns.forEach(function (button) {
    button.addEventListener("click", function () {
      var tier = button.dataset.tierBtn;
      state.tiers = state.tiers.indexOf(tier) !== -1
        ? state.tiers.replace(tier, "")
        : (state.tiers + tier).split("").sort().join("");
      apply();
    });
  });

  langSelects.forEach(function (select) {
    select.addEventListener("change", function () {
      state.lang = select.value;
      apply();
    });
  });

  typeSelects.forEach(function (select) {
    select.addEventListener("change", function () {
      state.type = select.value;
      apply();
    });
  });

  if (els.reset) {
    els.reset.addEventListener("click", function () {
      Object.keys(DEFAULTS).forEach(function (key) {
        state[key] = DEFAULTS[key];
      });
      apply();
    });
  }

  var seeTier = document.querySelector("[data-see-tier]");
  if (seeTier) {
    seeTier.addEventListener("click", function () {
      Object.keys(DEFAULTS).forEach(function (key) {
        state[key] = DEFAULTS[key];
      });
      state.tiers = seeTier.dataset.seeTier;
      apply();
      var target = document.getElementById("browse");
      if (target) target.scrollIntoView({ behavior: reduceMotion.matches ? "auto" : "smooth", block: "start" });
    });
  }

  document.addEventListener("keydown", function (event) {
    var target = event.target;
    var typing = target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.tagName === "SELECT" || target.isContentEditable);
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      if (peek && peek.open) return;
      if (els.q) {
        els.q.focus();
        els.q.select();
      }
    } else if (!typing && event.key === "/" && !(peek && peek.open)) {
      event.preventDefault();
      if (els.q) els.q.focus();
    }
  });

  /* ---------- 快速预览 ---------- */

  var peekEls = peek
    ? {
        shot: $("peek-shot"), name: $("peek-name"), host: $("peek-host"), eyebrow: $("peek-eyebrow"),
        dot: $("peek-dot"), tier: $("peek-tier"), desc: $("peek-desc"), whyWrap: $("peek-why-wrap"),
        why: $("peek-why"), tags: $("peek-tags"), visit: $("peek-visit"), pos: $("peek-pos"),
        prev: $("peek-prev"), next: $("peek-next"), close: $("peek-close"),
      }
    : null;
  var peekCard = null;
  var peekTrigger = null;

  function visibleCards() {
    return cards.filter(function (card) {
      return !card.hidden;
    });
  }

  function fillPeek(card) {
    peekCard = card;
    var link = card.querySelector(".card__link");
    var shot = card.querySelector(".shot");
    var meta = card.querySelector(".card__meta");
    var metaSpans = meta ? meta.querySelectorAll("span") : [];
    peekEls.name.textContent = card.querySelector(".card__name").textContent;
    peekEls.host.textContent = card.querySelector(".card__host").textContent;
    peekEls.desc.textContent = card.querySelector(".card__desc").textContent;
    peekEls.tier.textContent = card.dataset.tier;
    peekEls.tier.setAttribute("data-tier", card.dataset.tier);
    var cardDot = card.querySelector(".card__meta .dot");
    if (cardDot) peekEls.dot.setAttribute("style", cardDot.getAttribute("style") || "");
    if (metaSpans.length >= 3) {
      peekEls.eyebrow.textContent = metaSpans[0].textContent + " · " + metaSpans[1].textContent + " · " + metaSpans[2].textContent;
    }
    var why = card.querySelector(".card__why-text");
    if (why) {
      peekEls.why.textContent = why.textContent;
      peekEls.whyWrap.hidden = false;
    } else {
      peekEls.whyWrap.hidden = true;
    }
    peekEls.tags.textContent = "";
    (card.dataset.tags || "").split("、").filter(Boolean).forEach(function (text) {
      var tag = document.createElement("span");
      tag.className = "tag";
      tag.textContent = text;
      peekEls.tags.appendChild(tag);
    });
    peekEls.shot.className = shot.className;
    peekEls.shot.innerHTML = shot.innerHTML;
    peekEls.shot.setAttribute("style", shot.getAttribute("style") || "");
    var badge = peekEls.shot.querySelector(".tier");
    if (badge) badge.remove();
    var image = peekEls.shot.querySelector("img");
    if (image) {
      image.removeAttribute("srcset");
      image.removeAttribute("sizes");
      image.removeAttribute("loading");
      image.setAttribute("src", image.getAttribute("src"));
    }
    peekEls.visit.href = link.href;
    var list = visibleCards();
    var index = list.indexOf(card);
    peekEls.pos.textContent = index + 1 + " / " + list.length;
    var nav = peekEls.prev.parentElement;
    if (nav) nav.hidden = list.length < 2;
  }

  function stepPeek(delta) {
    var list = visibleCards();
    if (list.length < 2 || !peekCard) return;
    var index = list.indexOf(peekCard);
    if (index === -1) index = 0;
    var next = list[(index + delta + list.length) % list.length];
    fillPeek(next);
  }

  function openPeek(card, trigger) {
    peekTrigger = trigger || null;
    fillPeek(card);
    if (!peek.open) peek.showModal();
    root.classList.add("peek-open");
  }

  if (peek && peekEls) {
    cards.forEach(function (card) {
      var button = card.querySelector(".card__peek");
      if (!button) return;
      button.addEventListener("click", function (event) {
        event.preventDefault();
        event.stopPropagation();
        openPeek(card, button);
      });
    });

    peekEls.close.addEventListener("click", function () {
      peek.close();
    });
    peekEls.prev.addEventListener("click", function () {
      stepPeek(-1);
    });
    peekEls.next.addEventListener("click", function () {
      stepPeek(1);
    });
    peek.addEventListener("click", function (event) {
      if (event.target === peek) peek.close();
    });
    peek.addEventListener("keydown", function (event) {
      if (event.key === "ArrowLeft") {
        event.preventDefault();
        stepPeek(-1);
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        stepPeek(1);
      }
    });
    peek.addEventListener("close", function () {
      root.classList.remove("peek-open");
      if (peekTrigger) {
        peekTrigger.focus();
        peekTrigger = null;
      }
    });
  }

  readHash();
  apply();
})();
