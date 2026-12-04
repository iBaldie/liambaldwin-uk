/* Now-playing widget. Only included when NOW_PLAYING["live"] is True in build.py.
   Expects GET /.netlify/functions/now-playing -> {isPlaying, title, artist, album, albumArt, url}. Polls every 30s while visible. */
(function () {
  var el = document.getElementById("now-playing");
  if (!el || el.dataset.live !== "true") return;
  var q = function (s) { return el.querySelector(s); };
  var timer;
  function paint(d) {
    var playing = !!(d && d.isPlaying);
    el.dataset.state = d && d.title ? (playing ? "playing" : "idle") : "idle";
    q("[data-sample-label]").hidden = true;
    q("[data-title]").textContent = d && d.title ? d.title : "Nothing playing";
    q("[data-artist]").textContent = d && d.artist ? d.artist : "";
    q("[data-album]").textContent = d && d.album ? d.album : "";
    var link = q("[data-link]");
    if (d && d.url && /^https:\/\/open\.spotify\.com\//.test(d.url)) { link.href = d.url; link.target = "_blank"; link.rel = "noopener"; }
    var art = q("[data-cover]");
    if (d && d.albumArt && /^https:\/\//.test(d.albumArt)) { art.textContent = ""; var i = new Image(); i.src = d.albumArt; i.alt = ""; i.width = i.height = 80; art.appendChild(i); }
  }
  function tick() {
    if (document.hidden) return;
    fetch(el.dataset.endpoint, { headers: { accept: "application/json" } })
      .then(function (r) { return r.ok ? r.json() : null; }).then(paint).catch(function () {});
  }
  tick(); timer = setInterval(tick, 30000);
  document.addEventListener("visibilitychange", tick);
})();
