/**
 * GET /.netlify/functions/now-playing
 * Current or last-played track (30s CDN cache), or a playlists fallback
 * (1h CDN cache) when nothing is playing or Spotify errors.
 * Playlists are loaded with a client-credentials token (no extra user scopes).
 * Never returns tokens.
 */
const TOKEN_URL = "https://accounts.spotify.com/api/token";
const NOW_URL = "https://api.spotify.com/v1/me/player/currently-playing";
const RECENT_URL = "https://api.spotify.com/v1/me/player/recently-played?limit=1";
const USER_PLAYLISTS_URL = "https://api.spotify.com/v1/users/ibaldie/playlists?limit=20";
// Public playlists owned by ibaldie, used if the list endpoint forbids
// client-credentials (Spotify currently returns 403). IDs are public.
const PLAYLIST_IDS = [
  "6OxdRhNuxje043vv4QYvWB",
  "00KKbX76oSxVVKnBG0cKxj",
  "3AVuegBwseL67oLnI1KvG7",
  "0YRCdT3eFmtdzhLIMfCHoZ",
];

let userToken = { access: null, expiresAt: 0 };
let appToken = { access: null, expiresAt: 0 };
let playlistCache = { items: null, expiresAt: 0 };

function pickArt(images) {
  if (!Array.isArray(images) || !images.length) return null;
  const sorted = images
    .filter((img) => img && typeof img.url === "string" && img.url.indexOf("https://") === 0)
    .slice()
    .sort((a, b) => (a.width || 0) - (b.width || 0));
  if (!sorted.length) return null;
  const fit = sorted.find((img) => (img.width || 0) >= 160) || sorted.find((img) => (img.width || 0) >= 64);
  return (fit || sorted[sorted.length - 1]).url;
}

function fromTrack(track, isPlaying, playedAt) {
  if (!track || !track.name) return null;
  const artists = Array.isArray(track.artists)
    ? track.artists.map((a) => a && a.name).filter(Boolean).join(", ")
    : "";
  const album = (track.album && track.album.name) || "";
  const albumArt = pickArt(track.album && track.album.images);
  const trackUrl = track.external_urls && track.external_urls.spotify;
  const out = { isPlaying: !!isPlaying, title: String(track.name) };
  if (artists) out.artist = artists;
  if (album) out.album = album;
  if (albumArt) out.albumArt = albumArt;
  if (trackUrl && /^https:\/\/open\.spotify\.com\//.test(trackUrl)) out.trackUrl = trackUrl;
  if (playedAt) out.playedAt = playedAt;
  return out;
}

function fromPlaylist(p) {
  if (!p || !p.name) return null;
  const url = p.external_urls && p.external_urls.spotify;
  if (!url || !/^https:\/\/open\.spotify\.com\/playlist\//.test(url)) return null;
  const out = { name: String(p.name), url };
  const image = pickArt(p.images);
  if (image) out.image = image;
  return out;
}

function cacheHeaders(seconds) {
  const swr = seconds >= 3600 ? 600 : 60;
  const cache = "public, s-maxage=" + seconds + ", stale-while-revalidate=" + swr;
  return {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": cache,
    "CDN-Cache-Control": cache,
    "Netlify-CDN-Cache-Control": cache,
  };
}

function ok(body, seconds) {
  return { statusCode: 200, headers: cacheHeaders(seconds), body: JSON.stringify(body) };
}

async function getToken(kind) {
  const cache = kind === "user" ? userToken : appToken;
  if (cache.access && Date.now() < cache.expiresAt - 30000) return cache.access;
  const id = process.env.SPOTIFY_CLIENT_ID;
  const secret = process.env.SPOTIFY_CLIENT_SECRET;
  const refresh = process.env.SPOTIFY_REFRESH_TOKEN;
  if (!id || !secret) {
    console.log("now-playing: missing env");
    return null;
  }
  if (kind === "user" && !refresh) {
    console.log("now-playing: missing env");
    return null;
  }
  const auth = Buffer.from(id + ":" + secret).toString("base64");
  const body =
    kind === "user"
      ? "grant_type=refresh_token&refresh_token=" + encodeURIComponent(refresh)
      : "grant_type=client_credentials";
  const r = await fetch(TOKEN_URL, {
    method: "POST",
    headers: { Authorization: "Basic " + auth, "Content-Type": "application/x-www-form-urlencoded" },
    body,
  });
  if (!r.ok) {
    console.log("now-playing: token status", r.status, kind);
    return null;
  }
  const data = await r.json();
  if (!data || !data.access_token) {
    console.log("now-playing: token status 200 missing access", kind);
    return null;
  }
  cache.access = data.access_token;
  cache.expiresAt = Date.now() + (Number(data.expires_in) || 3600) * 1000;
  return cache.access;
}

async function loadPlaylists() {
  if (playlistCache.items && Date.now() < playlistCache.expiresAt) return playlistCache.items;
  const token = await getToken("app");
  if (!token) return [];
  const auth = { Authorization: "Bearer " + token, Accept: "application/json" };
  let items = [];
  const listRes = await fetch(USER_PLAYLISTS_URL, { headers: auth });
  if (listRes.status === 200) {
    const data = await listRes.json();
    items = Array.isArray(data.items) ? data.items : [];
  } else {
    console.log("now-playing: user playlists status", listRes.status);
    const fetched = await Promise.all(
      PLAYLIST_IDS.map(async (id) => {
        const r = await fetch(
          "https://api.spotify.com/v1/playlists/" + id + "?fields=name,owner.id,public,images,external_urls",
          { headers: auth }
        );
        if (r.status !== 200) {
          console.log("now-playing: playlist status", r.status);
          return null;
        }
        return r.json();
      })
    );
    items = fetched.filter(Boolean);
  }
  const playlists = items
    .filter((p) => p && p.public !== false && (!p.owner || p.owner.id === "ibaldie"))
    .map(fromPlaylist)
    .filter(Boolean)
    .slice(0, 4);
  playlistCache = { items: playlists, expiresAt: Date.now() + 3600 * 1000 };
  return playlists;
}

async function fallback() {
  const playlists = await loadPlaylists().catch((err) => {
    console.log("now-playing: playlists error", err && err.name);
    return [];
  });
  const body = { isPlaying: false };
  if (playlists && playlists.length) body.playlists = playlists;
  return ok(body, 3600);
}

exports.handler = async function (event) {
  try {
    const path = (event && (event.path || event.rawPath)) || "";
    if (path.indexOf("spotify-playlists") !== -1) {
      return fallback();
    }
    const token = await getToken("user");
    if (!token) return fallback();
    const auth = { Authorization: "Bearer " + token, Accept: "application/json" };

    const nowRes = await fetch(NOW_URL, { headers: auth });
    if (nowRes.status === 200) {
      const data = await nowRes.json();
      if (data && data.is_playing && data.item) {
        const track = fromTrack(data.item, true, null);
        if (track) return ok(track, 30);
      }
    } else if (nowRes.status === 401) {
      console.log("now-playing: currently-playing status", nowRes.status);
      userToken = { access: null, expiresAt: 0 };
    } else if (nowRes.status !== 204) {
      console.log("now-playing: currently-playing status", nowRes.status);
    }

    const recentRes = await fetch(RECENT_URL, { headers: auth });
    if (recentRes.status === 200) {
      const recent = await recentRes.json();
      const item = recent && recent.items && recent.items[0];
      const track = item && item.track ? fromTrack(item.track, false, item.played_at || null) : null;
      if (track) return ok(track, 30);
    } else {
      console.log("now-playing: recently-played status", recentRes.status);
    }
    return fallback();
  } catch (err) {
    console.log("now-playing: error", err && err.name);
    return fallback();
  }
};
