/* Now-playing widget. Polls /api/now-playing every 30s while the page is visible.
   JSON: {isPlaying, title, artist, album, albumArt, trackUrl, playedAt, playlists?}.
   Track takes precedence. If there is no track, playlists are shown. Otherwise
   the static "Listen on Spotify" profile link already in the page stays visible. */
(function () {
  var PROFILE = "https://open.spotify.com/user/ibaldie";
  var el = document.getElementById("now-playing");
  if (!el || el.dataset.live !== "true") return;
  var q = function (s) { return el.querySelector(s); };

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
      link.rel = "noopener";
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
      a.rel = "noopener";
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
