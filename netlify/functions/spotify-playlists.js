const { handler: nowPlaying } = require("./now-playing");
exports.handler = function (event, context) {
  event = event || {};
  event.path = "/.netlify/functions/spotify-playlists";
  return nowPlaying(event, context);
};
