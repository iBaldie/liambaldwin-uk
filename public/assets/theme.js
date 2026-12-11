/* Light / dark / system theme toggle. The theme itself is set before first paint by the
   inline script in <head>; this file wires up the buttons and follows OS changes. */
(function () {
  var KEY = "theme", d = document.documentElement;
  var NEXT = { system: "light", light: "dark", dark: "system" }, NAME = { system: "System", light: "Light", dark: "Dark" };
  var mq = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  function pref() { var p; try { p = localStorage.getItem(KEY); } catch (e) {} return p === "light" || p === "dark" ? p : "system"; }
  function resolve(p) { return p === "system" ? (mq && mq.matches ? "dark" : "light") : p; }
  function apply(p) {
    var t = resolve(p);
    d.setAttribute("data-theme-pref", p);
    d.setAttribute("data-theme", t);
    d.style.colorScheme = t;
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute("content", t === "dark" ? (m.getAttribute("data-dark") || "#000000") : (m.getAttribute("data-light") || "#ffffff"));
    // single-icon button (phones): label names the current mode and what a tap does
    var nx = NEXT[p], cs = document.querySelectorAll("[data-theme-cycle]");
    for (var j = 0; j < cs.length; j++) {
      var lab = "Theme: " + NAME[p] + ". Tap to switch to " + NAME[nx] + ".";
      cs[j].setAttribute("aria-label", lab);
      cs[j].setAttribute("title", lab);
    }
    var bs = document.querySelectorAll("[data-theme-set]");
    for (var i = 0; i < bs.length; i++) bs[i].setAttribute("aria-pressed", bs[i].getAttribute("data-theme-set") === p ? "true" : "false");
  }
  function set(p) {
    try { if (p === "system") localStorage.removeItem(KEY); else localStorage.setItem(KEY, p); } catch (e) {}
    apply(p);
  }
  document.addEventListener("click", function (e) {
    var c = e.target.closest ? e.target.closest("[data-theme-cycle]") : null;
    if (c) { set(NEXT[pref()]); return; }
    var b = e.target.closest ? e.target.closest("[data-theme-set]") : null;
    if (b) set(b.getAttribute("data-theme-set"));
  });
  if (mq) {
    var onChange = function () { if (pref() === "system") apply("system"); };
    if (mq.addEventListener) mq.addEventListener("change", onChange); else if (mq.addListener) mq.addListener(onChange);
  }
  // another tab changed the choice
  window.addEventListener("storage", function (e) { if (e.key === KEY || e.key === null) apply(pref()); });
  apply(pref());
})();
