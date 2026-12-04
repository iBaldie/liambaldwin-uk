/* Now-playing widget. Polls /api/now-playing every 30s while the page is visible.
   JSON: {isPlaying, title, artist, album, albumArt, trackUrl, playedAt, playlists?}.
   Track takes precedence. If there is no track, playlists are shown. Otherwise
   the static "Listen on Spotify" profile link already in the page stays visible. */
(function () {
  var PROFILE = "https://open.spotify.com/user/ibaldie";
  var el = document.getElementById("now-playing");
  if (!el || el.dataset.live !== "true") return;
  var q = function (s) { return el.querySelector(s); };
  var reduceEq = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var eqTimer = 0;
  function eqKick() {
    if (el.dataset.state !== "playing" || document.hidden) return;
    var bars = el.querySelectorAll(".eq i");
    for (var i = 0; i < bars.length; i++) {
      var h = 0.14 + Math.random() * 0.86;
      if (Math.random() < 0.14) h = 0.1 + Math.random() * 0.22;
      else if (Math.random() < 0.12) h = 0.84 + Math.random() * 0.16;
      bars[i].style.transform = "scaleY(" + h.toFixed(3) + ")";
    }
  }
  function startEq() {
    if (reduceEq || eqTimer) return;
    el.classList.add("eq-js");
    eqKick();
    eqTimer = setInterval(eqKick, 90);
  }
  function stopEq() {
    if (eqTimer) { clearInterval(eqTimer); eqTimer = 0; }
    el.classList.remove("eq-js");
    var bars = el.querySelectorAll(".eq i");
    for (var i = 0; i < bars.length; i++) bars[i].style.transform = "";
  }


  function show(which) {
    var body = q("[data-link]");
    var lists = q("[data-playlists]");
    var listen = q("[data-listen]");
    if (body) body.hidden = which !== "track";
    if (lists) lists.hidden = which !== "playlists";
    if (listen) listen.hidden = which === "track";
  }

  function paintTrack(d) {
    var playing = !!d.isPlaying;
    el.dataset.state = playing ? "playing" : "idle";
    if (playing) startEq(); else stopEq();
    var kicker = q(".kicker");
    if (kicker) kicker.textContent = playing ? "Now playing" : "Last played";
    q("[data-title]").textContent = d.title;
    q("[data-artist]").textContent = d.artist || "";
    q("[data-album]").textContent = d.album || "";
    var link = q("[data-link]");
    if (link) {
      var track = d.trackUrl || d.url;
      link.href = track && /^https:\/\/open\.spotify\.com\//.test(track) ? track : PROFILE;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
    }
    if (d.albumArt && /^https:\/\//.test(d.albumArt)) {
      var art = q("[data-cover]");
      if (art) {
        art.textContent = "";
        var img = new Image();
        img.src = d.albumArt;
        img.alt = "";
        img.width = 80;
        img.height = 80;
        art.appendChild(img);
      }
    }
    show("track");
  }

  function paintPlaylists(list) {
    var box = q("[data-playlists]");
    if (!box) return;
    box.textContent = "";
    list.slice(0, 4).forEach(function (p) {
      if (!p || !p.name || !p.url || !/^https:\/\/open\.spotify\.com\/playlist\//.test(p.url)) return;
      var a = document.createElement("a");
      a.className = "pl";
      a.href = p.url;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      if (p.image && /^https:\/\//.test(p.image)) {
        var img = document.createElement("img");
        img.src = p.image;
        img.alt = "";
        img.width = 40;
        img.height = 40;
        a.appendChild(img);
      } else {
        var ph = document.createElement("span");
        ph.className = "pl-ph";
        ph.setAttribute("aria-hidden", "true");
        a.appendChild(ph);
      }
      var name = document.createElement("span");
      name.textContent = p.name;
      a.appendChild(name);
      box.appendChild(a);
    });
    if (!box.childNodes.length) return false;
    stopEq();
    el.dataset.state = "playlists";
    var kicker = q(".kicker");
    if (kicker) kicker.textContent = "Playlists";
    show("playlists");
    return true;
  }

  function paint(d) {
    if (d && d.title) {
      paintTrack(d);
      return;
    }
    if (d && d.playlists && d.playlists.length && paintPlaylists(d.playlists)) return;
    stopEq();
    el.dataset.state = "listen";
    var kicker = q(".kicker");
    if (kicker) kicker.textContent = "Spotify";
    show("listen");
  }

  function tick() {
    if (document.hidden) return;
    fetch(el.dataset.endpoint, { headers: { accept: "application/json" } })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(); })
      .then(paint)
      .catch(function () { /* keep last painted state, or the static Listen link */ });
  }

  tick();
  setInterval(tick, 30000);
  document.addEventListener("visibilitychange", tick);
})();
