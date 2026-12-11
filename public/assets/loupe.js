/* Scroll reveals for Loupe pages. Disabled when the user prefers reduced motion. */
(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var nodes = document.querySelectorAll(".reveal");
  if (!nodes.length) return;
  if (reduce || !("IntersectionObserver" in window)) {
    nodes.forEach(function (el) { el.classList.add("in"); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -8% 0px" });
  nodes.forEach(function (el) { io.observe(el); });
})();

/* Copy button for the first-launch Terminal command. Without JS the command stays selectable (one click selects it all). */
(function () {
  var btn = document.querySelector(".cmd .copy");
  var code = document.getElementById("quarantine-cmd");
  if (!btn || !code) return;
  btn.hidden = false;
  var live = document.querySelector(".cmd .copied");
  var timer;
  function text() { return code.textContent.trim(); }
  function legacy() {
    var r = document.createRange(); r.selectNodeContents(code);
    var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) {}
    return ok;
  }
  function done(ok) {
    btn.textContent = ok ? "Copied" : "Press \u2318C";
    btn.classList.toggle("done", ok);
    if (live) live.textContent = ok ? "Command copied to the clipboard" : "Select the command and press Command C";
    clearTimeout(timer);
    timer = setTimeout(function () { btn.textContent = "Copy"; btn.classList.remove("done"); if (live) live.textContent = ""; }, 2200);
  }
  btn.addEventListener("click", function () {
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text()).then(function () { done(true); }, function () { done(legacy()); });
    } else done(legacy());
  });
})();

/* Demo cards: cropped sections of Loupe's real UI, animated with real interactions.
   Play only while on screen; reduced motion gets the finished state with no movement. */
(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var cards = document.querySelectorAll(".dcard[data-demo]");
  if (!cards.length) return;

  function $(r, s) { return r.querySelector(s); }
  function $$(r, s) { return Array.prototype.slice.call(r.querySelectorAll(s)); }
  function ic(n, c) { return '<svg class="' + (c || "ic") + '" viewBox="0 0 16 16" aria-hidden="true"><use href="#i-' + n + '"/></svg>'; }
  function swOn(el, on) { el.classList.toggle("off", !on); }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
  var PN = { c: "Cyan", m: "Magenta", y: "Yellow", k: "Black", orange: "Orange", violet: "Violet" };
  var PC = { c: "#12a6ee", m: "#f20c8c", y: "#f8e800", k: "#7a7476", orange: "#fb9a22", violet: "#a98ab0" };
  var ORDER = ["c", "m", "y", "k", "orange", "violet"];

  /* ---- player: a cancellable async timeline per card ---- */
  function Player(card, kind) {
    var token = 0, ptr = $(card, ".ptr"), app = $(card, ".app");
    function helpers(my) {
      var h = {
        sleep: function (ms) {
          return new Promise(function (res) {
            if (reduce) return res();
            setTimeout(function () { if (token === my) res(); }, ms);
          });
        },
        point: function (el, dx, dy) {
          if (reduce || !el || !ptr) return h.sleep(0);
          var a = app.getBoundingClientRect(), r = el.getBoundingClientRect();
          var x = r.left - a.left + r.width * (dx == null ? 0.5 : dx), y = r.top - a.top + r.height * (dy == null ? 0.55 : dy);
          ptr.classList.add("on");
          ptr.style.transform = "translate(" + Math.round(x) + "px," + Math.round(y) + "px)";
          return h.sleep(780);
        },
        press: function (el) {
          if (reduce || !el) return h.sleep(0);
          el.classList.add("press");
          return h.sleep(180).then(function () { el.classList.remove("press"); });
        },
        hidePtr: function () { if (ptr) ptr.classList.remove("on"); }
      };
      return h;
    }
    var K = KINDS[kind];
    this.card = card;
    this.start = function () {
      if (reduce) return;
      var my = ++token;
      (async function () {
        while (token === my) {
          K.reset(card);
          if (ptr) { ptr.style.transition = "none"; ptr.style.transform = "translate(40px,40px)"; void ptr.offsetWidth; ptr.style.transition = ""; }
          await K.run(card, helpers(my));
          if (token !== my) return;
          await helpers(my).sleep(2600);
          helpers(my).hidePtr();
          await helpers(my).sleep(500);
        }
      })();
    };
    this.stop = function () { token++; };
    this.finish = function () { K.reset(card); K.run(card, helpers(++token)); };
  }

  /* ---- shared actions ---- */
  function setPlate(card, k, on) {
    var row = $(card, '.plate[data-plate="' + k + '"]'), img = $(card, 'img[data-pl="' + k + '"]');
    swOn($(row, ".sw"), on); row.classList.toggle("off", !on);
    if (img) img.classList.toggle("off", !on);
  }
  function typeInto(h, el, s) {
    el.classList.add("focus"); el.textContent = "";
    var i = 0;
    return (async function () { while (i < s.length) { el.textContent += s.charAt(i++); await h.sleep(55); } })();
  }

  var KINDS = {};

  KINDS.toolbar = {
    reset: function (c) {
      $(c, '[data-tb="pg"]').textContent = "1 / 12"; $(c, '[data-tb="pg2"]').textContent = "1"; $(c, '[data-tb="zm"]').textContent = "153 %";
      var w = $(c, '[data-tb="page"]'); w.classList.remove("sim", "boxes"); w.style.transform = "";
      $$(c, ".th").forEach(function (t, i) { t.classList.toggle("on", i === 0); });
      ["op", "bx"].forEach(function (k) { $(c, '[data-tb="' + k + '"]').classList.remove("lit"); });
    },
    run: async function (c, h) {
      var nav = $$(c, ".tb-group.nav span"), th = $$(c, ".th"), w = $(c, '[data-tb="page"]');
      await h.sleep(500);
      await h.point(nav[1]); await h.press(nav[1]);
      $(c, '[data-tb="pg"]').textContent = "2 / 12"; $(c, '[data-tb="pg2"]').textContent = "2";
      th.forEach(function (t, i) { t.classList.toggle("on", i === 1); });
      await h.sleep(500);
      await h.point($(c, ".tb-pill.zoom svg:last-child"), .5, .5); await h.press($(c, ".tb-pill.zoom"));
      $(c, '[data-tb="zm"]').textContent = "200 %"; w.style.transform = "scale(1.18)";
      await h.sleep(700);
      var op = $(c, '[data-tb="op"]'); await h.point(op); op.classList.add("lit"); w.classList.add("sim");
      await h.sleep(900);
      var bx = $(c, '[data-tb="bx"]'); await h.point(bx); bx.classList.add("lit"); w.classList.add("boxes");
      await h.sleep(900);
    }
  };

  KINDS.seps = {
    reset: function (c) {
      ORDER.forEach(function (k) { setPlate(c, k, true); });
      swOn($(c, '[data-sw="sim"]'), true); $(c, "[data-stack]").classList.remove("hide");
      $$(c, "[data-preset]").forEach(function (b) { b.classList.toggle("on", b.dataset.preset === "all"); });
    },
    run: async function (c, h) {
      async function flip(k) {
        var sw = $(c, '.plate[data-plate="' + k + '"] .sw');
        await h.point(sw); setPlate(c, k, false); await h.sleep(1050);
        await h.point(sw, .5, .5); setPlate(c, k, true); await h.sleep(750);
      }
      await h.sleep(500);
      for (var i = 0; i < 4; i++) await flip(["c", "m", "y", "k"][i]);
      async function preset(name, on) {
        var b = $(c, '[data-preset="' + name + '"]'); await h.point(b);
        $$(c, "[data-preset]").forEach(function (x) { x.classList.toggle("on", x === b); });
        ORDER.forEach(function (k) { setPlate(c, k, on(k)); });
        await h.sleep(1300);
      }
      await preset("spots", function (k) { return k === "orange" || k === "violet"; });
      await preset("proc", function (k) { return k !== "orange" && k !== "violet"; });
      await preset("all", function () { return true; });
      var s = $(c, '[data-sw="sim"]'); await h.point(s); swOn(s, false); $(c, "[data-stack]").classList.add("hide");
      await h.sleep(1100); swOn(s, true); $(c, "[data-stack]").classList.remove("hide");
      await h.sleep(600);
    }
  };

  KINDS.ink = {
    init: function (c) {
      if (c._ink) return;
      c._ink = JSON.parse(c.dataset.inkData);
      var bars = $(c, '[data-ink="bars"]');
      bars.innerHTML = ORDER.map(function (k) {
        return '<div class="brow" data-b="' + k + '"><i class="sq" style="background:' + PC[k] + '"></i><span>' + PN[k] + '</span><span class="bar"><i style="width:0;background:' + PC[k] + '"></i></span><span>0 %</span></div>';
      }).join("");
    },
    show: function (c, i, lim) {
      var d = c._ink, p = d.points[i], xh = $(c, ".xh");
      xh.style.left = (p.fx * 100) + "%"; xh.style.top = (p.fy * 100) + "%";
      $(c, '[data-ink="where"]').textContent = "x " + p.x.toFixed(1) + " mm \u00b7 y " + p.y.toFixed(1) + " mm \u00b7 page 1";
      $(c, '[data-ink="pill"]').textContent = "x " + p.x.toFixed(1) + " mm   y " + p.y.toFixed(1) + " mm   TAC " + Math.round(p.tac) + " %";
      var zeros = [];
      ORDER.forEach(function (k) {
        var row = $(c, '.brow[data-b="' + k + '"]'), v = p.v[k];
        if (v > 0) { row.style.display = ""; $(row, ".bar i").style.width = Math.min(100, v) + "%"; row.lastChild.textContent = v.toFixed(1) + "%"; }
        else { row.style.display = "none"; zeros.push(PN[k]); }
      });
      $(c, '[data-ink="zeros"]').textContent = zeros.length ? "0 %: " + zeros.join(", ") : "";
      var t = $(c, '[data-ink="tac"]'); t.textContent = p.tac.toFixed(1) + "%";
      t.style.color = p.tac > lim ? "var(--warn,#ff9f0a)" : "";
    },
    reset: function (c) {
      KINDS.ink.init(c); var d = c._ink;
      $(c, '[data-ink="limit"]').textContent = "300"; $(c, '[data-ink="limit"]').classList.remove("edit");
      var st = $(c, '[data-ink="status"]'); st.className = "lim ok"; st.innerHTML = ic("check") + "Within limit";
      $(c, '[data-ink="exceeds"]').textContent = "";
      swOn($(c, '[data-sw="hl"]'), false); $(c, ".over").classList.remove("on");
      KINDS.ink.show(c, 0, 300);
    },
    run: async function (c, h) {
      var d = c._ink, I = KINDS.ink;
      await h.sleep(900);
      for (var i = 1; i <= 3; i++) { await h.sleep(1300); I.show(c, i, 300); }
      await h.sleep(1300);
      var lf = $(c, '[data-ink="limit"]'); await h.point(lf, 1, .5);
      lf.classList.add("edit"); lf.textContent = "160"; await h.sleep(500); lf.classList.remove("edit");
      var st = $(c, '[data-ink="status"]'); st.className = "lim bad"; st.innerHTML = ic("warn") + "Over limit";
      $(c, '[data-ink="exceeds"]').textContent = (d.over * 100).toFixed(1) + " % of the page area exceeds " + d.limit + " % (tinted green).";
      I.show(c, 3, 160);
      await h.sleep(1100);
      var hl = $(c, '[data-sw="hl"]'); await h.point(hl); swOn(hl, true); $(c, ".over").classList.add("on");
      await h.sleep(900); I.show(c, 4, 160);
      await h.sleep(1500);
    }
  };

  var BOXES = ["Art", "Crop", "Media"];
  KINDS.boxes = {
    reset: function (c) {
      $$(c, ".bxs i, .blabels span").forEach(function (e) { e.classList.remove("hide"); });
      $$(c, ".ck").forEach(function (e) { e.classList.add("on"); });
      KINDS.boxes.bleed(c, false);
      $$(c, '[data-bv]').forEach(function (e) { e.classList.remove("edit"); });
    },
    bleed: function (c, big) {
      var v = big ? ["0.00", "0.00", "96.00", "60.00"] : ["1.00", "1.00", "95.00", "59.00"], s = big ? "96.00 \u00d7 60.00 mm" : "94.00 \u00d7 58.00 mm";
      v.forEach(function (x, i) { $(c, '[data-bv="BleedBox' + i + '"]').textContent = x; });
      $(c, '[data-bsize="BleedBox"]').textContent = s;
      $(c, ".b-bleed").style.inset = big ? "0" : ""; $(c, ".l-bleed").textContent = "Bleed  " + s;
    },
    run: async function (c, h) {
      function box(n, on) {
        var g = $(c, '[data-box="' + n + 'Box"]'); $(g, ".ck").classList.toggle("on", on);
        var key = n.toLowerCase();
        $(c, ".b-" + key).classList.toggle("hide", !on); $(c, ".l-" + key).classList.toggle("hide", !on);
      }
      await h.sleep(700);
      for (var i = 0; i < BOXES.length; i++) {
        var g = $(c, '[data-box="' + BOXES[i] + 'Box"] .ck'); await h.point(g); box(BOXES[i], false); await h.sleep(800);
      }
      for (var j = 0; j < BOXES.length; j++) {
        var g2 = $(c, '[data-box="' + BOXES[j] + 'Box"] .ck'); await h.point(g2); box(BOXES[j], true); await h.sleep(500);
      }
      var fl = $(c, '[data-bv="BleedBox0"]'); await h.point(fl);
      $$(c, '[data-box="BleedBox"] em').forEach(function (e) { e.classList.add("edit"); });
      await h.sleep(500); KINDS.boxes.bleed(c, true);
      await h.sleep(800);
      $$(c, '[data-box="BleedBox"] em').forEach(function (e) { e.classList.remove("edit"); });
      await h.sleep(900);
    }
  };

  KINDS.fonts = {
    set: function (c, doc) {
      $$(c, "[data-fscope]").forEach(function (b) { b.classList.toggle("on", (b.dataset.fscope === "doc") === doc); });
      $$(c, '.frow[data-fs="2"]').forEach(function (r) { r.classList.toggle("gone", !doc); });
      var n = doc ? [6, 5, 5, 1] : [4, 4, 4, 0];
      $(c, '[data-fc="n"]').textContent = n[0] + " fonts"; $(c, '[data-fc="e"]').textContent = n[1] + " embedded";
      $(c, '[data-fc="s"]').textContent = n[2] + " subset"; $(c, '[data-fc="m"]').textContent = n[3] + " missing";
      $(c, '[data-fc="m"]').classList.toggle("ms", !!n[3]);
      var pn = $(c, ".pg .poster .pdate"); if (pn) pn.classList.toggle("hl", doc);
    },
    reset: function (c) { KINDS.fonts.set(c, false); },
    run: async function (c, h) {
      await h.sleep(1500);
      var b = $(c, '[data-fscope="doc"]'); await h.point(b); KINDS.fonts.set(c, true);
      await h.sleep(2600);
      var p = $(c, '[data-fscope="page"]'); await h.point(p); KINDS.fonts.set(c, false);
      await h.sleep(1200);
    }
  };

  KINDS.preflight = {
    reset: function (c) {
      $$(c, ".fnd").forEach(function (f) { f.classList.add("pre"); });
      ["e", "w", "i"].forEach(function (k) { $(c, '[data-pf="' + k + '"]').textContent = "0"; });
      $(c, ".pfbox").classList.remove("on");
    },
    run: async function (c, h) {
      var f = $$(c, ".fnd"), w = 0, i = 0;
      await h.sleep(900);
      for (var n = 0; n < f.length; n++) {
        f[n].classList.remove("pre");
        if (f[n].classList.contains("warn")) $(c, '[data-pf="w"]').textContent = ++w;
        if (f[n].classList.contains("info")) $(c, '[data-pf="i"]').textContent = ++i;
        if (n === 1) $(c, ".pfbox").classList.add("on");
        await h.sleep(750);
      }
    }
  };

  KINDS.reports = {
    reset: function (c) {
      $$(c, ".fr.new").forEach(function (r) { r.classList.add("pre"); r.classList.remove("flash"); });
      $(c, '[data-rp="stat"]').classList.add("pre"); $(c, '[data-rp="exp"]').classList.remove("on");
    },
    run: async function (c, h) {
      await h.sleep(800);
      var e = $(c, '[data-rp="exp"]'); await h.point(e); e.classList.add("on"); await h.sleep(500); e.classList.remove("on");
      var rows = $$(c, ".fr.new");
      for (var i = 0; i < rows.length; i++) {
        rows[i].classList.remove("pre"); rows[i].classList.add("flash");
        (function (r) { setTimeout(function () { r.classList.remove("flash"); }, 900); })(rows[i]);
        await h.sleep(520);
      }
      $(c, '[data-rp="stat"]').classList.remove("pre");
    }
  };

  KINDS.arrange = {
    stat: function (c, d, i, t) { $(c, '[data-ap="stat"]').textContent = d + " deleted, " + i + " inserted, " + t + " turned"; },
    reset: function (c) {
      $$(c, ".ath").forEach(function (a) { a.classList.remove("sel", "rot", "gone", "in"); });
      $$(c, ".atools span").forEach(function (s) { s.classList.remove("lit"); });
      KINDS.arrange.stat(c, 0, 0, 0); $(c, '[data-ap="save"]').classList.remove("press");
    },
    run: async function (c, h) {
      var A = KINDS.arrange, ath = function (n) { return $(c, '.ath[data-ap="' + n + '"]'); }, tools = $$(c, ".atools span");
      await h.sleep(700);
      await h.point($(ath(2), ".pic")); ath(2).classList.add("sel"); await h.sleep(300);
      await h.point(tools[0]); tools[0].classList.add("lit"); ath(2).classList.add("rot"); A.stat(c, 0, 0, 1);
      await h.sleep(700); tools[0].classList.remove("lit");
      await h.point($(ath(3), ".pic")); ath(2).classList.remove("sel"); ath(3).classList.add("sel"); await h.sleep(300);
      await h.point(tools[1]); tools[1].classList.add("lit"); ath(3).classList.add("gone"); A.stat(c, 1, 0, 1);
      await h.sleep(700); tools[1].classList.remove("lit");
      await h.point(tools[2]); tools[2].classList.add("lit"); $(c, '.ath[data-ap="n"]').classList.add("in"); A.stat(c, 1, 1, 1);
      await h.sleep(700); tools[2].classList.remove("lit");
      var s = $(c, '[data-ap="save"]'); await h.point(s); await h.press(s);
      await h.sleep(500);
    }
  };

  KINDS.find = {
    reset: function (c) {
      $(c, '[data-fr="find"]').textContent = ""; $(c, '[data-fr="repl"]').textContent = "";
      $$(c, ".inp").forEach(function (i) { i.classList.remove("focus"); });
      $(c, '[data-fr="sess"]').innerHTML = '<small class="empty">No edits yet. Add one below; each is replayed from the original when you preview or save.</small>';
      $(c, '[data-fr="stat"]').textContent = "";
      var p = $(c, ".poster .pdate"); p.textContent = "12 May 2026"; p.classList.remove("hl");
    },
    run: async function (c, h) {
      var f = $(c, '[data-fr="find"]'), r = $(c, '[data-fr="repl"]');
      await h.sleep(600);
      await h.point(f); await typeInto(h, f, "12 May 2026"); f.classList.remove("focus");
      await h.sleep(250);
      await h.point(r); await typeInto(h, r, "21 May 2026"); r.classList.remove("focus");
      await h.sleep(300);
      var a = $(c, '[data-fr="add"]'); await h.point(a); await h.press(a);
      $(c, '[data-fr="sess"]').innerHTML = '<div class="ent">' + ic("swap") + '<span>Replace \u201c12 May 2026\u201d with \u201c21 May 2026\u201d on all pages</span></div>';
      var p = $(c, ".poster .pdate"); p.textContent = "21 May 2026"; p.classList.add("hl");
      $(c, '[data-fr="stat"]').textContent = "Edit added. 1 replacement found on 1 page.";
      await h.sleep(500);
    }
  };

  KINDS.recolour = {
    reset: function (c) {
      $$(c, ".blk").forEach(function (b) { b.classList.remove("sel", "red", "mag"); b.style.background = ""; });
      $(c, '[data-rc="sel"]').textContent = "No object selected.";
      $(c, '[data-rc="name"]').textContent = "PANTONE 485 C";
      ["0", "95", "100", "0"].forEach(function (v, i) { var e = $(c, '[data-rc="a' + i + '"]'); e.textContent = v; e.classList.remove("edit"); });
      $(c, '[data-rc="from"]').textContent = "Orange"; $(c, '[data-rc="to"]').textContent = "New Spot";
    },
    run: async function (c, h) {
      var o = $(c, '[data-sq="o"]'), b = $(c, '[data-sq="b"]');
      await h.sleep(700);
      var sw = $(c, '[data-rc="swap"]'); await h.point(sw); await h.press(sw);
      o.classList.add("mag"); await h.sleep(1100);
      await h.point(b, .5, .5); b.classList.add("sel");
      $(c, '[data-rc="sel"]').textContent = "Fill selected: process blue.";
      $(c, '[data-rc="name"]').textContent = "Process blue";
      ["85", "48", "0", "0"].forEach(function (v, i) { $(c, '[data-rc="a' + i + '"]').textContent = v; });
      await h.sleep(900);
      var a1 = $(c, '[data-rc="a1"]'); await h.point(a1); a1.classList.add("edit"); await h.sleep(300);
      a1.textContent = "10"; b.style.background = "#1a9fe0"; await h.sleep(900);
      a1.classList.remove("edit");
    }
  };

  KINDS.compare = {
    reset: function (c) {
      var d = $$(c, ".pdate"); d[1].textContent = "12 May 2026"; d[1].classList.remove("hl");
      $$(c, ".outl").forEach(function (o) { o.classList.remove("on"); });
      $$(c, ".sum li").forEach(function (l) { l.classList.add("pre"); });
    },
    run: async function (c, h) {
      await h.sleep(900);
      var d = $$(c, ".pdate")[1]; d.textContent = "21 May 2026"; d.classList.add("hl");
      $$(c, ".outl").forEach(function (o) { o.classList.add("on"); });
      await h.sleep(700);
      var l = $$(c, ".sum li");
      for (var i = 0; i < l.length; i++) { l[i].classList.remove("pre"); await h.sleep(420); }
      var s = $(c, '[data-cm="save"]'); await h.point(s); await h.press(s);
    }
  };

  KINDS.callas = {
    sel: function (c, key, name) {
      $$(c, ".cli").forEach(function (x) { x.classList.toggle("on", x.dataset.cl === key); var k = $(x, ".ck"); if (k) k.remove(); });
      var it = $(c, '.cli[data-cl="' + key + '"]'); it.insertAdjacentHTML("beforeend", ic("check", "ic ck"));
      $(c, '[data-cl="runname"]').textContent = name;
    },
    reset: function (c) {
      KINDS.callas.sel(c, "a", "PPP_Digitalprintingcolor");
      $(c, ".cbar").classList.remove("on"); $(c, ".cbar i").style.width = "0"; $(c, ".cbar i").style.transition = "none";
      $(c, ".cres").classList.remove("on"); $(c, ".cal-b").classList.remove("on");
    },
    result: function (c, w, fx) {
      var t = $$(c, ".cres .tiles .tile b"); t[0].textContent = "0"; t[1].textContent = w; t[2].textContent = "0";
      var f = $(c, ".cres>.tile.fx"); f.style.display = fx ? "" : "none"; if (fx) $(f, "b").textContent = fx;
    },
    go: async function (c, h, w, fx, fixPage) {
      var run = $(c, '[data-cl="run"]'), bar = $(c, ".cbar"), fill = $(bar, "i");
      $(c, ".cres").classList.remove("on");
      await h.point(run); await h.press(run);
      fill.style.transition = "none"; fill.style.width = "0"; void fill.offsetWidth;
      bar.classList.add("on"); fill.style.transition = "width 1.8s cubic-bezier(.3,.1,.3,1)"; fill.style.width = "100%";
      await h.sleep(2000);
      bar.classList.remove("on");
      KINDS.callas.result(c, w, fx); $(c, ".cres").classList.add("on");
      if (fixPage) $(c, ".cal-b").classList.add("on");
      await h.sleep(1500);
    },
    run: async function (c, h) {
      var C = KINDS.callas;
      await h.sleep(700);
      await C.go(c, h, "1", 0, false);
      await h.point($(c, '.cli[data-cl="e"]')); C.sel(c, "e", "Sample Process Plan");
      await h.sleep(500);
      await C.go(c, h, "0", "12", true);
    }
  };

  /* ---- wire up ---- */
  var io = ("IntersectionObserver" in window) && !reduce ? new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      var p = e.target._player;
      if (e.isIntersecting) p.start(); else p.stop();
    });
  }, { threshold: 0.3 }) : null;

  cards.forEach(function (c) {
    var k = KINDS[c.dataset.demo]; if (!k) return;
    c._player = new Player(c, c.dataset.demo);
    if (k.init) k.init(c);
    k.reset(c);
    if (io) io.observe(c); else c._player.finish();
  });
  if (!io) return;
  /* until a card first scrolls into view show its finished state (no flash of empty UI) */
})();
