/**
 * GET /.netlify/functions/now-playing
 * Refresh a Spotify access token (cached in memory), then return the
 * current track or the most recently played one. Never returns tokens.
 */
const TOKEN_URL = "https://accounts.spotify.com/api/token";
const NOW_URL = "https://api.spotify.com/v1/me/player/currently-playing";
const RECENT_URL = "https://api.spotify.com/v1/me/player/recently-played?limit=1";

let tokenCache = { access: null, expiresAt: 0 };

function empty() {
  return { isPlaying: false };
}

function cacheHeaders() {
  const cache = "public, s-maxage=30, stale-while-revalidate=60";
  return {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": cache,
    "CDN-Cache-Control": cache,
    "Netlify-CDN-Cache-Control": cache,
  };
}

function ok(body) {
  return { statusCode: 200, headers: cacheHeaders(), body: JSON.stringify(body) };
}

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
  if (!track || !track.name) return empty();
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

async function accessToken() {
  const now = Date.now();
  if (tokenCache.access && now < tokenCache.expiresAt - 30000) return tokenCache.access;
  const id = process.env.SPOTIFY_CLIENT_ID;
  const secret = process.env.SPOTIFY_CLIENT_SECRET;
  const refresh = process.env.SPOTIFY_REFRESH_TOKEN;
  if (!id || !secret || !refresh) {
    console.log("now-playing: missing env");
    return null;
  }
  const auth = Buffer.from(id + ":" + secret).toString("base64");
  const r = await fetch(TOKEN_URL, {
    method: "POST",
    headers: {
      Authorization: "Basic " + auth,
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body: "grant_type=refresh_token&refresh_token=" + encodeURIComponent(refresh),
  });
  if (!r.ok) {
    console.log("now-playing: token status", r.status);
    return null;
  }
  const data = await r.json();
  if (!data || !data.access_token) {
    console.log("now-playing: token status 200 missing access");
    return null;
  }
  tokenCache.access = data.access_token;
  tokenCache.expiresAt = Date.now() + (Number(data.expires_in) || 3600) * 1000;
  return tokenCache.access;
}

exports.handler = async function () {
  try {
    const token = await accessToken();
    if (!token) return ok(empty());
    const auth = { Authorization: "Bearer " + token, Accept: "application/json" };

    const nowRes = await fetch(NOW_URL, { headers: auth });
    if (nowRes.status === 200) {
      const data = await nowRes.json();
      if (data && data.is_playing && data.item) {
        return ok(fromTrack(data.item, true, null));
      }
    } else if (nowRes.status === 401) {
      console.log("now-playing: currently-playing status", nowRes.status);
      tokenCache = { access: null, expiresAt: 0 };
    } else if (nowRes.status !== 204) {
      console.log("now-playing: currently-playing status", nowRes.status);
    }

    const recentRes = await fetch(RECENT_URL, { headers: auth });
    if (recentRes.status !== 200) {
      console.log("now-playing: recently-played status", recentRes.status);
      return ok(empty());
    }
    const recent = await recentRes.json();
    const item = recent && recent.items && recent.items[0];
    if (!item || !item.track) return ok(empty());
    return ok(fromTrack(item.track, false, item.played_at || null));
  } catch (err) {
    console.log("now-playing: error", err && err.name);
    return ok(empty());
  }
};
