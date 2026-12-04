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

/* Feature demos: play when on screen, pause when not, static if reduced motion. */
(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var demos = document.querySelectorAll(".demo[data-demo]");
  if (!demos.length) return;

  var sepsOrder = ["c", "cm", "cmy", "cmyk", "c"];
  var inkVals = [
    { C: 18, M: 42, Y: 55, K: 4, T: 119, x: "28.4", y: "31.2" },
    { C: 22, M: 12, Y: 8, K: 6, T: 48, x: "96.0", y: "24.8" },
    { C: 72, M: 8, Y: 18, K: 5, T: 103, x: "108.6", y: "92.4" },
    { C: 38, M: 6, Y: 78, K: 8, T: 130, x: "48.2", y: "118.0" }
  ];
  var GLASS_ZOOM = 2.55;

  function syncGlass(demo) {
    var paper = demo.querySelector(".paper");
    var glass = demo.querySelector(".glass");
    var inner = demo.querySelector(".glass-in");
    if (!paper || !glass || !inner) return;
    var pr = paper.getBoundingClientRect();
    var gr = glass.getBoundingClientRect();
    if (pr.width < 2) return;
    inner.style.width = pr.width * GLASS_ZOOM + "px";
    inner.style.height = pr.height * GLASS_ZOOM + "px";
    var cx = gr.left - pr.left + gr.width / 2;
    var cy = gr.top - pr.top + gr.height / 2;
    inner.style.left = (-cx * GLASS_ZOOM + gr.width / 2) + "px";
    inner.style.top = (-cy * GLASS_ZOOM + gr.height / 2) + "px";
  }

  function startGlass(demo) {
    stopGlass(demo);
    var tick = function () {
      syncGlass(demo);
      if (demo.classList.contains("on") && !reduce) {
        demo._gf = requestAnimationFrame(tick);
      }
    };
    tick();
  }

  function stopGlass(demo) {
    if (demo._gf) { cancelAnimationFrame(demo._gf); demo._gf = 0; }
  }

  function setPlates(page, mask) {
    ["c", "m", "y", "k"].forEach(function (ch) {
      page.classList.toggle("off-" + ch, mask.indexOf(ch) === -1);
    });
  }

  function setSeps(demo, mask) {
    var page = demo.querySelector(".seps-page");
    var items = demo.querySelectorAll(".plates li");
    var presets = demo.querySelectorAll(".presets b");
    if (page) setPlates(page, mask);
    items.forEach(function (li) {
      var on = mask.indexOf(li.getAttribute("data-plate")) !== -1;
      li.classList.toggle("on", on);
    });
    var all = mask === "cmyk";
    presets.forEach(function (b) {
      b.classList.toggle("on", (all && b.classList.contains("all")) || (!all && b.classList.contains("proc") && mask !== "c"));
    });
    if (!all) {
      presets.forEach(function (b) { if (b.classList.contains("all") || b.classList.contains("spots")) b.classList.remove("on"); });
      var proc = demo.querySelector(".presets .proc");
      if (proc) proc.classList.add("on");
    }
  }

  function setInk(demo, rec) {
    function set(key, val) {
      var n = demo.querySelector('[data-ink="' + key + '"]');
      if (n) n.textContent = String(val);
    }
    set("C", rec.C); set("M", rec.M); set("Y", rec.Y); set("K", rec.K); set("T", rec.T);
    var xy = demo.querySelector(".xy");
    if (xy) xy.textContent = "x " + rec.x + "   y " + rec.y + " mm";
  }

  function play(demo) {
    stop(demo);
    var kind = demo.dataset.demo;
    demo.classList.add("on");
    if (kind === "ink") startGlass(demo);
    if (reduce) {
      if (kind === "seps") setSeps(demo, "cmyk");
      if (kind === "callas") demo.classList.add("done");
      if (kind === "output") demo.classList.add("preview-on");
      if (kind === "toolbar") {
        var zm = demo.querySelector(".zm"); if (zm) zm.textContent = "100%";
        var pg = demo.querySelector(".pg"); if (pg) pg.textContent = "1 / 8";
      }
      return;
    }

    if (kind === "toolbar") {
      var step = 0;
      var pg = demo.querySelector(".pg");
      var zm = demo.querySelector(".zm");
      var op = demo.querySelector(".op");
      var bx = demo.querySelector(".bx");
      demo._t = setInterval(function () {
        step = (step + 1) % 6;
        if (pg) pg.textContent = (step % 2 === 0 ? "1" : "2") + " / 8";
        if (zm) zm.textContent = step < 3 ? "100%" : "125%";
        if (op) op.classList.toggle("lit", step === 2 || step === 3);
        if (bx) bx.classList.toggle("lit", step === 4 || step === 5);
      }, 1100);
    }

    if (kind === "ink") {
      var i = 0;
      setInk(demo, inkVals[0]);
      demo._t = setInterval(function () {
        i = (i + 1) % inkVals.length;
        setInk(demo, inkVals[i]);
      }, 1500);
    }

    if (kind === "seps") {
      var s = 0;
      setSeps(demo, "cmyk");
      demo._t = setInterval(function () {
        s = (s + 1) % sepsOrder.length;
        setSeps(demo, sepsOrder[s]);
      }, 1400);
    }

    if (kind === "output") {
      var on = false;
      demo._t = setInterval(function () {
        on = !on;
        demo.classList.toggle("preview-on", on);
      }, 2200);
    }

    if (kind === "callas") {
      var run = demo.querySelector(".run");
      var status = demo.querySelector(".status");
      demo.classList.remove("running", "done");
      if (status) status.textContent = "Ready";
      if (run) run.textContent = "Run";
      var t1 = setTimeout(function () {
        demo.classList.add("running");
        if (run) run.textContent = "Running…";
        if (status) status.textContent = "pdfToolbox is processing…";
      }, 400);
      var t2 = setTimeout(function () {
        demo.classList.remove("running");
        demo.classList.add("done");
        if (run) run.textContent = "Run";
        if (status) status.textContent = "";
      }, 1800);
      demo._timers = [t1, t2];
      demo._t = setInterval(function () {
        demo.classList.remove("running", "done");
        if (run) run.textContent = "Run";
        if (status) status.textContent = "Ready";
        var a = setTimeout(function () {
          demo.classList.add("running");
          if (run) run.textContent = "Running…";
          if (status) status.textContent = "pdfToolbox is processing…";
        }, 400);
        var b = setTimeout(function () {
          demo.classList.remove("running");
          demo.classList.add("done");
          if (run) run.textContent = "Run";
          if (status) status.textContent = "";
        }, 1800);
        demo._timers = [a, b];
      }, 5200);
    }
  }

  function stop(demo) {
    stopGlass(demo);
    demo.classList.remove("on", "preview-on", "running", "done");
    if (demo._t) { clearInterval(demo._t); demo._t = 0; }
    if (demo._timers) { demo._timers.forEach(clearTimeout); demo._timers = []; }
  }

  if (reduce || !("IntersectionObserver" in window)) {
    demos.forEach(play);
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) play(e.target);
      else stop(e.target);
    });
  }, { threshold: 0.35 });
  demos.forEach(function (el) { io.observe(el); });
})();
