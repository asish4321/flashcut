/**
 * config.js — API base URL for FlashCut
 *
 * HOW TO SET YOUR RENDER BACKEND URL:
 * After deploying Flask to Render, replace the RENDER_URL value below
 * with your actual URL e.g. https://flashcut-xxxxxx.onrender.com
 *
 * LOCAL:      runs on same origin → empty string → /api/...
 * PRODUCTION: points to Render backend → https://your-render-url.onrender.com/api/...
 */
(function () {
  var isLocal =
    window.location.hostname === 'localhost' ||
    window.location.hostname === '127.0.0.1' ||
    window.location.hostname === '';

  // ── REPLACE THIS WITH YOUR RENDER URL ────────────────
  var RENDER_URL = 'https://flashcut-backend.onrender.com';
  // ─────────────────────────────────────────────────────

  window.FLASHCUT_API = isLocal ? '' : RENDER_URL;

  window.apiUrl = function (path) {
    return (window.FLASHCUT_API || '') + path;
  };
})();
