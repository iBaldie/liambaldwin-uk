/* Now-playing widget. Included when NOW_PLAYING["live"] is True in build.py.
   Polls /api/now-playing every 30s while the page is visible.
   Expected JSON: {isPlaying, title, artist, album, albumArt, trackUrl, playedAt}.
   On error or an empty payload, the static sample already in the page is left as-is. */
(function () {
  var PROFILE = "https://open.spotify.com/user/ibaldie";
  var el = document.getElementById("now-playing");
  if (!el || el.dataset.live !== "true") return;
  var q = function (s) { return el.querySelector(s); };

  function paint(d) {
    if (!d || !d.title) return;
    var playing = !!d.isPlaying;
    el.dataset.state = playing ? "playing" : "idle";
    var sample = q("[data-sample-label]");
    if (sample) sample.hidden = true;
    var kicker = q(".kicker");
    if (kicker) kicker.textContent = playing ? "Now playing" : "Last played";
    q("[data-title]").textContent = d.title;
    q("[data-artist]").textContent = d.artist || "";
    q("[data-album]").textContent = d.album || "";
    var link = q("[data-link]");
    if (link) {
      var track = d.trackUrl || d.url;
      if (track && /^https:\/\/open\.spotify\.com\//.test(track)) {
        link.href = track;
      } else {
        link.href = PROFILE;
      }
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
  }

  function tick() {
    if (document.hidden) return;
    fetch(el.dataset.endpoint, { headers: { accept: "application/json" } })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(); })
      .then(paint)
      .catch(function () {});
  }

  tick();
  setInterval(tick, 30000);
  document.addEventListener("visibilitychange", tick);
})();
