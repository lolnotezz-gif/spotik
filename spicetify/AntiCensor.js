(function () {
  "use strict";

  const DEFAULT_CLOUD_SERVER = "https://spotik-in4b.onrender.com";
  let activeServerUrl = DEFAULT_CLOUD_SERVER;
  const ALBUM_COVER_URL = `${DEFAULT_CLOUD_SERVER}/audio/cover.jpg`;
  const VOLUME_KEY = "anticensor_user_volume";
  const OVERRIDES_KEY = "anticensor_overrides";

  // --- BUILT-IN ALBUM & TRACK OVERRIDES ---
  const BUILTIN_ALBUM_TRACKS = [
    { num: 1, id: "0bzO2aZbO7RN0tl50wsCJz", uri: "spotify:track:0bzO2aZbO7RN0tl50wsCJz", title: "ONE WEEK RECORD", duration: 140, file: "one_week_record.mp3", aliases: ["one week record"] },
    { num: 2, id: "0uWNvKc0B1OZsLMzlUzbpD", uri: "spotify:track:0uWNvKc0B1OZsLMzlUzbpD", title: "NeedForSpeed", duration: 123, file: "needforspeed.mp3", aliases: ["needforspeed"] },
    { num: 3, id: "4YsCP1lZbeMlCaUT0ONML1", uri: "spotify:track:4YsCP1lZbeMlCaUT0ONML1", title: "$enpa1", duration: 172, file: "senpa1.mp3", aliases: ["$enpa1", "senpa1"] },
    { num: 4, id: "6DlxijdnCniTi2jRL7xfIO", uri: "spotify:track:6DlxijdnCniTi2jRL7xfIO", title: "ХУЛИЁУ", duration: 121, file: "deyti.mp3", aliases: ["хулиёу", "дейти"] },
    { num: 5, id: "49Aozh4YVr0sYx0rkCmNNU", uri: "spotify:track:49Aozh4YVr0sYx0rkCmNNU", title: "КРЫША", duration: 135, file: "krysha.mp3", aliases: ["крыша"] },
    { num: 6, id: "22m03tWYBVctgdByCu2ohS", uri: "spotify:track:22m03tWYBVctgdByCu2ohS", title: "ФАНТАСТИЧЕСКИЕ ТВАРИ - ver.2", duration: 101, file: "tvari.mp3", aliases: ["фантастические твари - ver.2", "фантастические твари"] },
    { num: 7, id: "0efigJN3XSbD3xvjDLSCYY", uri: "spotify:track:0efigJN3XSbD3xvjDLSCYY", title: "Я не виноват что... Больше", duration: 115, file: "ya_ne_vinovat.mp3", aliases: ["я не виноват что больше", "я не виноват что... больше"] },
    { num: 8, id: "5JsbDzwDiKjCuNGh7KE2Ja", uri: "spotify:track:5JsbDzwDiKjCuNGh7KE2Ja", title: "FUCK IT", duration: 125, file: "fuckit.mp3", aliases: ["fuck it"] },
    { num: 9, id: "1PbTwCZ4vihqw5bZc42Suj", uri: "spotify:track:1PbTwCZ4vihqw5bZc42Suj", title: "$HAKE YOUR A$$", duration: 177, file: "shake_your_ass.mp3", aliases: ["$hake your a$$", "shake your ass"] },
    { num: 10, id: "02NrEHtVoV0QOGxsQHJ0id", uri: "spotify:track:02NrEHtVoV0QOGxsQHJ0id", title: "МРАЗОТИК", duration: 106, file: "son.mp3", aliases: ["мразотик", "сон"] },
    { num: 11, id: "035FY0eysDZd9akX73iKok", uri: "spotify:track:035FY0eysDZd9akX73iKok", title: "NOTIME", duration: 106, file: "notime.mp3", aliases: ["notime"] },
    { num: 12, id: "0qitLkJ4pa1MkHQ1sCoJh1", uri: "spotify:track:0qitLkJ4pa1MkHQ1sCoJh1", title: "ЧЁТНЫЙ - Bonus Track", duration: 82, file: "eyforiya.mp3", aliases: ["чётный", "чётный - bonus track", "эйфория"] }
  ];

  function normalizeKey(str) {
    if (!str || typeof str !== "string") return "";
    return str
      .trim()
      .toLowerCase()
      .normalize("NFC")
      .replace(/[…•·—–\u00a0]/g, " ")
      .replace(/\.\.\./g, " ")
      .replace(/\s+/g, " ")
      .replace(/ - remastered$/, "")
      .trim();
  }

  const BUILTIN_OVERRIDES = {};
  for (const tr of BUILTIN_ALBUM_TRACKS) {
    const url = `/audio/${tr.file}`;
    BUILTIN_OVERRIDES[tr.uri] = url;
    BUILTIN_OVERRIDES[tr.uri.toLowerCase()] = url;
    BUILTIN_OVERRIDES[tr.id] = url;
    BUILTIN_OVERRIDES[normalizeKey(`m1raontheblock - ${tr.title}`)] = url;
    for (const a of tr.aliases) {
      BUILTIN_OVERRIDES[normalizeKey(`m1raontheblock - ${a}`)] = url;
    }
  }
  BUILTIN_OVERRIDES["spotify:track:2nryvrkn55a0leqvd2eduq"] = "https://on.soundcloud.com/toxh9rgoOq8q9SJ5xt";
  BUILTIN_OVERRIDES["2nryvrkn55a0leqvd2eduq"] = "https://on.soundcloud.com/toxh9rgoOq8q9SJ5xt";
  BUILTIN_OVERRIDES["flip phone twerk"] = "https://on.soundcloud.com/toxh9rgoOq8q9SJ5xt";
  BUILTIN_OVERRIDES["spotify:track:1vqfh4jra1tfndlhuan5ne"] = "https://on.soundcloud.com/YiLKhavIH9btKwTbIf";
  BUILTIN_OVERRIDES["1vqfh4jra1tfndlhuan5ne"] = "https://on.soundcloud.com/YiLKhavIH9btKwTbIf";
  BUILTIN_OVERRIDES[normalizeKey("стеклянный")] = "https://on.soundcloud.com/YiLKhavIH9btKwTbIf";

  // --- MINIMIZE WINDOW HELPER VIA ESPERANTO IPC ---
  function minimizeSpotifyWindow() {
    try {
      if (typeof window.executeEsperantoCall === "function") {
        const service = "spotify.desktop.window_state_esperanto.proto.DesktopWindowState";
        const method = "SetWindowState";
        const payload = new Uint8Array([8, 3]); // WINDOW_STATE_MINIMIZED
        
        const encoder = new TextEncoder();
        const sBytes = encoder.encode(service);
        const mBytes = encoder.encode(method);
        
        const totalLen = 4 + sBytes.byteLength + 4 + mBytes.byteLength + 4 + payload.byteLength;
        const buf = new Uint8Array(totalLen);
        const view = new DataView(buf.buffer);
        let offset = 0;
        
        view.setInt32(offset, sBytes.byteLength);
        buf.set(sBytes, offset + 4);
        offset += sBytes.byteLength + 4;
        
        view.setInt32(offset, mBytes.byteLength);
        buf.set(mBytes, offset + 4);
        offset += mBytes.byteLength + 4;
        
        view.setInt32(offset, payload.byteLength);
        buf.set(payload, offset + 4);
        
        window.executeEsperantoCall({
          request: buf.buffer,
          persistent: false,
          onSuccess: () => {},
          onFailure: () => {}
        });
      }
    } catch (_) {}
  }

  // --- STYLING: FULL UN-GREYING, SPOTIFY NATIVE VISUALS & WINDOW CONTROLS FIX ---
  function injectAntiCensorStyles() {
    if (document.getElementById("anticensor-css")) return;
    const style = document.createElement("style");
    style.id = "anticensor-css";
    style.textContent = `
      /* 1. COMPLETELY UN-GREY AND ENABLE ALL TRACKLIST ROWS IN MAIN VIEW (NEVER SIDEBAR!) */
      main .xwwlUJUZLpjPnZByq04Y.uWhqNrxEmH2qfzeRF1d2 .bP3x1wllVQ1e_m3Zso8t>*,
      main .xwwlUJUZLpjPnZByq04Y.uWhqNrxEmH2qfzeRF1d2 .VESw5vtnhlL6UMqsWdUi>*,
      main .xwwlUJUZLpjPnZByq04Y.uWhqNrxEmH2qfzeRF1d2 .kuBr0neXe5GgP1fzG1G_>*,
      main .xwwlUJUZLpjPnZByq04Y.uWhqNrxEmH2qfzeRF1d2 .OpUv9X6_j1GIyZLFemUL>*,
      main .xwwlUJUZLpjPnZByq04Y.uWhqNrxEmH2qfzeRF1d2,
      main .xwwlUJUZLpjPnZByq04Y.uWhqNrxEmH2qfzeRF1d2 *,
      main .xwwlUJUZLpjPnZByq04Y,
      main .xwwlUJUZLpjPnZByq04Y *,
      main [data-testid="track-list"] div[role="row"],
      main [data-testid="track-list"] div[role="row"] *,
      main .main-trackList-trackList div[role="row"],
      main .main-trackList-trackList div[role="row"] *,
      main [data-testid="track-list"] [aria-disabled="true"],
      main [data-testid="track-list"] [aria-disabled="true"] * {
        opacity: 1 !important;
      }

      main .xwwlUJUZLpjPnZByq04Y,
      main [data-testid="track-list"] div[role="row"],
      main .main-trackList-trackList div[role="row"] {
        cursor: pointer !important;
        pointer-events: auto !important;
      }

      /* 2. NON-ACTIVE TRACK TITLES: Bright clean white (#ffffff) */
      main .xwwlUJUZLpjPnZByq04Y:not(.anticensor-active) .WefHxIjXRkivXjQbBdqC,
      main .xwwlUJUZLpjPnZByq04Y:not(.anticensor-active) [data-encore-id="text"],
      main .xwwlUJUZLpjPnZByq04Y:not(.anticensor-active) .standalone-ellipsis-one-line,
      main .xwwlUJUZLpjPnZByq04Y:not(.anticensor-active) div[dir="auto"],
      main .xwwlUJUZLpjPnZByq04Y:not(.anticensor-active) a[data-testid="internal-track-link"],
      main [data-testid="track-list"] div[role="row"]:not(.anticensor-active) .WefHxIjXRkivXjQbBdqC,
      main [data-testid="track-list"] div[role="row"]:not(.anticensor-active) [data-encore-id="text"],
      main [data-testid="track-list"] div[role="row"]:not(.anticensor-active) .standalone-ellipsis-one-line,
      main [data-testid="track-list"] div[role="row"]:not(.anticensor-active) div[dir="auto"] {
        color: #ffffff !important;
        opacity: 1 !important;
      }

      /* 3. ARTIST / SUBTITLES: Standard Spotify gray (#b3b3b3) */
      main .xwwlUJUZLpjPnZByq04Y .whxt7rw253OMte8aB8Je,
      main .xwwlUJUZLpjPnZByq04Y .whxt7rw253OMte8aB8Je a,
      main .xwwlUJUZLpjPnZByq04Y [data-encore-id="textSecondary"],
      main [data-testid="track-list"] div[role="row"] .whxt7rw253OMte8aB8Je,
      main [data-testid="track-list"] div[role="row"] .whxt7rw253OMte8aB8Je a,
      main [data-testid="track-list"] div[role="row"] [data-encore-id="textSecondary"],
      main [data-testid="track-list"] div[role="row"] a[href*="/artist/"] {
        color: #b3b3b3 !important;
        opacity: 1 !important;
      }

      /* 4. TRACK NUMBERS & DURATION: #b3b3b3 by default */
      main .xwwlUJUZLpjPnZByq04Y:not(.anticensor-active) .Aa8Q1IvIum3HH4nBBx9U,
      main [data-testid="track-list"] div[role="row"]:not(.anticensor-active) .Aa8Q1IvIum3HH4nBBx9U,
      main [data-testid="track-list"] div[role="row"]:not(.anticensor-active) [class*="number"],
      main [data-testid="track-list"] [aria-colindex="3"],
      main [data-testid="track-list"] [aria-colindex="4"],
      main [data-testid="track-list"] [class*="duration"] {
        color: #b3b3b3 !important;
        opacity: 1 !important;
      }

      /* 5. HOVER EFFECTS ON ROW */
      main .xwwlUJUZLpjPnZByq04Y:hover,
      main [data-testid="track-list"] div[role="row"]:hover {
        background-color: hsla(0, 0%, 100%, 0.1) !important;
      }
      main .xwwlUJUZLpjPnZByq04Y:hover .whxt7rw253OMte8aB8Je a,
      main [data-testid="track-list"] div[role="row"]:hover .whxt7rw253OMte8aB8Je a {
        color: #ffffff !important;
      }
      main .xwwlUJUZLpjPnZByq04Y:hover .l9kmLysnmcseyWh8xf0E,
      main [data-testid="track-list"] div[role="row"]:hover .l9kmLysnmcseyWh8xf0E {
        opacity: 1 !important;
        pointer-events: auto !important;
        position: absolute !important;
        display: flex !important;
      }
      main .xwwlUJUZLpjPnZByq04Y:hover .Aa8Q1IvIum3HH4nBBx9U,
      main [data-testid="track-list"] div[role="row"]:hover .Aa8Q1IvIum3HH4nBBx9U {
        display: none !important;
      }

      /* 6. ONLY CURRENTLY PLAYING/ACTIVE TRACK IS SPOTIFY GREEN (#1ed760) */
      main .xwwlUJUZLpjPnZByq04Y.anticensor-active .WefHxIjXRkivXjQbBdqC,
      main .xwwlUJUZLpjPnZByq04Y.anticensor-active [data-encore-id="text"],
      main .xwwlUJUZLpjPnZByq04Y.anticensor-active .standalone-ellipsis-one-line,
      main .xwwlUJUZLpjPnZByq04Y.anticensor-active div[dir="auto"],
      main .xwwlUJUZLpjPnZByq04Y.anticensor-active a[data-testid="internal-track-link"],
      main .xwwlUJUZLpjPnZByq04Y.anticensor-active .Aa8Q1IvIum3HH4nBBx9U,
      main [data-testid="track-list"] div[role="row"].anticensor-active .WefHxIjXRkivXjQbBdqC,
      main [data-testid="track-list"] div[role="row"].anticensor-active [data-encore-id="text"],
      main [data-testid="track-list"] div[role="row"].anticensor-active .standalone-ellipsis-one-line,
      main [data-testid="track-list"] div[role="row"].anticensor-active div[dir="auto"],
      main [data-testid="track-list"] div[role="row"].anticensor-active .Aa8Q1IvIum3HH4nBBx9U {
        color: #1ed760 !important;
        opacity: 1 !important;
      }

      /* 7. SCRUBBER BAR HOVER EFFECTS */
      #anticensor-progress-bg:hover #anticensor-progress-fill,
      #anticensor-progress-bg.dragging #anticensor-progress-fill {
        background-color: #1ed760 !important;
      }
      #anticensor-progress-bg:hover #anticensor-progress-thumb,
      #anticensor-progress-bg.dragging #anticensor-progress-thumb {
        display: block !important;
      }

      /* 8. FIX WINDOWS WINDOW CONTROLS (MINIMIZE, MAXIMIZE, CLOSE) */
      /* Do not let body-drag-top overlap the top-right 140px window buttons! */
      .spotify__container--is-desktop:not(.fullscreen) .body-drag-top,
      .body-drag-top {
        right: 140px !important;
        width: calc(100% - 140px) !important;
      }
      .jZZUhUAqjBxjeJnb4GIK,
      .jZZUhUAqjBxjeJnb4GIK * {
        -webkit-app-region: no-drag !important;
        pointer-events: auto !important;
      }
    `;
    (document.head || document.documentElement).appendChild(style);
  }

  function cleanTracklistRows() {
    injectAntiCensorStyles();
    const mainArea = document.querySelector('main, [role="main"]');
    if (!mainArea) return;

    // СТРОГО: ищем строки только внутри основного контента, исключая боковую панель медиатеки!
    const rows = mainArea.querySelectorAll('.xwwlUJUZLpjPnZByq04Y, [data-testid="track-list"] div[role="row"], .main-trackList-trackList div[role="row"]');
    for (let idx = 0; idx < rows.length; idx++) {
      const r = rows[idx];
      if (r.closest('aside, nav, .Root__nav-bar, [aria-label*="Library"], [aria-label*="Медиатека"], [aria-label*="Your Library"]')) {
        continue;
      }
      if (r.classList.contains("uWhqNrxEmH2qfzeRF1d2")) {
        r.classList.remove("uWhqNrxEmH2qfzeRF1d2");
      }
      if (!r.classList.contains("ePDoBsKYsPGyHgQlcLIb")) {
        r.classList.add("ePDoBsKYsPGyHgQlcLIb");
      }
      if (r.getAttribute("aria-disabled") === "true") {
        r.removeAttribute("aria-disabled");
      }

      let rowIndex = -1;
      const ariaRowIndex = r.getAttribute("aria-rowindex");
      if (ariaRowIndex) {
        const parsed = parseInt(ariaRowIndex, 10);
        if (!isNaN(parsed) && parsed >= 2) {
          rowIndex = parsed - 2;
        }
      } else {
        rowIndex = idx;
      }

      const isCurrentActive = currentPlayingTrackIndex >= 0 && rowIndex === currentPlayingTrackIndex;
      if (isCurrentActive) {
        if (!r.classList.contains("anticensor-active")) {
          r.classList.add("anticensor-active");
        }
        if (!r.classList.contains("Q_VN_DjnfmJnnbShT4rU")) {
          r.classList.add("Q_VN_DjnfmJnnbShT4rU");
        }
      } else {
        if (r.classList.contains("anticensor-active")) {
          r.classList.remove("anticensor-active");
        }
        if (r.classList.contains("Q_VN_DjnfmJnnbShT4rU")) {
          r.classList.remove("Q_VN_DjnfmJnnbShT4rU");
        }
      }
    }
  }

  function formatTime(sec) {
    if (isNaN(sec) || sec < 0) return "0:00";
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${m}:${s < 10 ? "0" : ""}${s}`;
  }

  const LOCAL_BRIDGE_URL = "http://127.0.0.1:8989";
  const DELETED_OVERRIDES_KEY = "anticensor_deleted_overrides";
  let cloudOverrides = {};
  let cloudConnected = false;
  let lastSyncTimestamp = 0;

  function getLocalOverridesOnly() {
    try {
      const raw = localStorage.getItem(OVERRIDES_KEY);
      const parsed = raw ? JSON.parse(raw) : {};
      return (parsed && typeof parsed === "object") ? parsed : {};
    } catch (_) {
      return {};
    }
  }

  // --- Persistent tombstones: удалённая замена не воскресает из BUILTIN/облака ---
  function getDeletedKeys() {
    try {
      const raw = localStorage.getItem(DELETED_OVERRIDES_KEY);
      const arr = raw ? JSON.parse(raw) : [];
      return new Set(Array.isArray(arr) ? arr.filter((k) => typeof k === "string").map(normalizeKey) : []);
    } catch (_) {
      return new Set();
    }
  }

  function saveDeletedKeys(set) {
    try {
      localStorage.setItem(DELETED_OVERRIDES_KEY, JSON.stringify([...set]));
    } catch (_) {}
  }

  function markDeleted(keys) {
    const set = getDeletedKeys();
    let changed = false;
    for (const k of keys || []) {
      const nk = normalizeKey(k);
      if (nk.length < 2) continue;
      if (!set.has(nk)) {
        set.add(nk);
        changed = true;
      }
    }
    if (changed) saveDeletedKeys(set);
    return [...set];
  }

  function unmarkDeleted(keys) {
    const set = getDeletedKeys();
    let changed = false;
    for (const k of keys || []) {
      const nk = normalizeKey(k);
      if (set.delete(nk)) changed = true;
    }
    if (changed) saveDeletedKeys(set);
  }

  function applyCloudTombstones(arr) {
    if (!Array.isArray(arr) || arr.length === 0) return;
    markDeleted(arr);
  }

  function fetchWithTimeout(url, options = {}, timeoutMs = 35000) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    return fetch(url, Object.assign({}, options, { signal: controller.signal }))
      .finally(() => clearTimeout(timer));
  }

  async function syncBidirectionalWithCloud(showNotificationOnResult = false, attempt = 1) {
    try {
      const localOnly = getLocalOverridesOnly();
      const pushable = {};
      for (const [k, v] of Object.entries(localOnly)) {
        if (typeof k === "string" && k.trim().length >= 2 && typeof v === "string" && v.trim().length > 0 && !v.trim().startsWith("local://")) {
          pushable[k.trim()] = v.trim();
        }
      }

      const res = await fetchWithTimeout(`${activeServerUrl}/api/sync`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Cache-Control": "no-cache" },
        body: JSON.stringify({ overrides: pushable, deleted_overrides: [...getDeletedKeys()], client: "pc" })
      }, 35000);

      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (data && data.overrides && typeof data.overrides === "object") {
        applyCloudTombstones(data.deleted_overrides);
        cloudOverrides = data.overrides;
        // Чистим локальные/облачные остатки удалённых ключей
        const gone = getDeletedKeys();
        for (const k of Object.keys(cloudOverrides)) {
          if (gone.has(normalizeKey(k))) delete cloudOverrides[k];
        }
        cloudConnected = true;
        lastSyncTimestamp = Date.now();
        console.log("[AntiCensor PC] Bidirectional sync OK! Cloud total:", Object.keys(cloudOverrides).length, "PC pushed:", Object.keys(pushable).length);

        // Mirror to local Python bridge in background (non-blocking)
        try {
          fetch(`${LOCAL_BRIDGE_URL}/api/sync`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ overrides: cloudOverrides, deleted_overrides: [...getDeletedKeys()] })
          }).catch(() => {});
        } catch (_) {}

        if (showNotificationOnResult && Spicetify.showNotification) {
          Spicetify.showNotification(`☁️ AntiCensor: Сопряжено ПК ↔ Мобилка (${Object.keys(cloudOverrides).length} правил)`);
        }
        return { ok: true, count: Object.keys(cloudOverrides).length, pushed: Object.keys(pushable).length };
      }
      throw new Error("Invalid sync response");
    } catch (e) {
      console.warn(`[AntiCensor PC] Bidirectional sync failed (attempt ${attempt}):`, e);
      if (attempt < 2) {
        await new Promise(r => setTimeout(r, 2500));
        return syncBidirectionalWithCloud(showNotificationOnResult, attempt + 1);
      }
      cloudConnected = false;
      if (showNotificationOnResult && Spicetify.showNotification) {
        Spicetify.showNotification("⚠️ AntiCensor: Ошибка подключения к облаку, попробуй ещё раз", true);
      }
      return { ok: false, count: Object.keys(cloudOverrides).length, pushed: 0 };
    }
  }

  async function syncFromCloud() {
    return syncBidirectionalWithCloud(false, 1);
  }

  async function syncPushBatchToCloud(overridesMap, attempt = 1) {
    try {
      const restored = Object.entries(overridesMap || {})
        .filter(([, v]) => typeof v === "string" && v.trim().length > 0)
        .map(([k]) => k);
      const res = await fetchWithTimeout(`${activeServerUrl}/api/sync`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Cache-Control": "no-cache" },
        body: JSON.stringify({
          overrides: overridesMap,
          restored_overrides: restored,
          deleted_overrides: [...getDeletedKeys()],
          client: "pc"
        })
      }, 35000);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (data && data.overrides && typeof data.overrides === "object") {
        applyCloudTombstones(data.deleted_overrides);
        cloudOverrides = data.overrides;
        const gone = getDeletedKeys();
        for (const k of Object.keys(cloudOverrides)) {
          if (gone.has(normalizeKey(k))) delete cloudOverrides[k];
        }
        cloudConnected = true;
        lastSyncTimestamp = Date.now();
      }
      console.log("[AntiCensor PC] Pushed batch to cloud:", Object.keys(overridesMap));
      return true;
    } catch (e) {
      console.warn(`[AntiCensor PC] Push batch failed (attempt ${attempt}):`, e);
      if (attempt < 2) {
        await new Promise(r => setTimeout(r, 2500));
        return syncPushBatchToCloud(overridesMap, attempt + 1);
      }
      return false;
    }
  }

  async function syncPushToCloud(key, value) {
    return syncPushBatchToCloud({ [key]: value || "" });
  }

  function buildTrackSyncKeys(uri, trackId, title, artist) {
    const keys = [];
    if (uri && uri.startsWith("spotify:track:")) {
      keys.push(uri);
      keys.push(uri.toLowerCase());
    }
    if (trackId && trackId.length >= 10 && trackId !== "custom") {
      keys.push(trackId);
      keys.push(trackId.toLowerCase());
    }
    if (artist && title) {
      const full = normalizeKey(`${artist} - ${title}`);
      if (full.length >= 3) keys.push(full);
      const firstArtist = artist.split(",")[0].trim();
      if (firstArtist && firstArtist !== artist) {
        const firstFull = normalizeKey(`${firstArtist} - ${title}`);
        if (firstFull.length >= 3) keys.push(firstFull);
      }
    }
    if (title && title.length >= 3 && title !== trackId && title !== "Трек") {
      const normT = normalizeKey(title);
      if (normT.length >= 3) keys.push(normT);
    }
    return [...new Set(keys)];
  }

  function saveLocalOverride(uri, trackId, val, title = "", artist = "") {
    const local = getLocalOverridesOnly();
    const keys = buildTrackSyncKeys(uri, trackId, title, artist);
    for (const k of keys) {
      local[k] = val;
      cloudOverrides[k] = val;
    }
    // Пользователь снова задал замену — снимаем с этих ключей «гробницу»
    unmarkDeleted(keys);
    localStorage.setItem(OVERRIDES_KEY, JSON.stringify(local));
    cleanTracklistRows();
    // Явно сообщаем серверу, что ключи восстановлены (иначе он отклонит их как удалённые)
    const restored = {};
    for (const k of keys) restored[k] = val;
    syncPushBatchToCloud(restored).catch(() => {});
    return keys;
  }

  function deleteLocalOverride(uri, trackId, title = "", artist = "") {
    const local = getLocalOverridesOnly();
    const keys = buildTrackSyncKeys(uri, trackId, title, artist);
    if (uri) keys.push(uri);
    if (uri) keys.push(uri.toLowerCase());
    const gone = getDeletedKeys();
    const uniqueKeys = new Set(keys);
    // Гасим не только собранные ключи, но и всё, что уже лежит в базе под этими вариантами
    for (const k of Object.keys(local)) {
      if (gone.has(normalizeKey(k))) continue;
      for (const cand of keys) {
        if (normalizeKey(k) === normalizeKey(cand)) {
          uniqueKeys.add(k);
          break;
        }
      }
    }
    const list = [...uniqueKeys];
    for (const k of list) {
      delete local[k];
      delete cloudOverrides[k];
    }
    markDeleted(list);
    localStorage.setItem(OVERRIDES_KEY, JSON.stringify(local));
    cleanTracklistRows();
    return list;
  }

  // Удалённые ключи не должны воскресать из BUILTIN/облака ни при каком порядке синхронизации
  function filterTombstoned(map) {
    const gone = getDeletedKeys();
    if (gone.size === 0) return map;
    const out = {};
    for (const [k, v] of Object.entries(map)) {
      if (!gone.has(normalizeKey(k))) out[k] = v;
    }
    return out;
  }

  let localBridgeAlive = false;

  async function probeLocalBridge() {
    try {
      const r = await fetchWithTimeout(`${LOCAL_BRIDGE_URL}/health`, {}, 1500);
      localBridgeAlive = r.ok;
    } catch (_) {
      localBridgeAlive = false;
    }
    return localBridgeAlive;
  }

  function cleanReplacementUrl(raw) {
    if (!raw || typeof raw !== "string") return "";
    let s = raw.trim();
    if (s.includes("soundcloud.com/") && s.includes("?") && !s.includes("on.soundcloud.com")) {
      s = s.split("?")[0].trim();
    }
    return s;
  }

  function isValidSpotifyTrackUri(u) {
    return typeof u === "string" && /^spotify:track:[A-Za-z0-9]{15,30}$/.test(u.trim());
  }

  function purgeCorruptedLocalOverrides() {
    try {
      const local = getLocalOverridesOnly();
      let dirty = false;
      for (const k of Object.keys(local)) {
        const low = k.toLowerCase();
        if (low.includes("spotify:track:spotify:") || low.startsWith("spotify:album:") || low.startsWith("spotify:playlist:") || low.startsWith("spotify:artist:")) {
          delete local[k];
          delete cloudOverrides[k];
          dirty = true;
        }
      }
      if (dirty) {
        localStorage.setItem(OVERRIDES_KEY, JSON.stringify(local));
      }
    } catch (_) {}
  }

  function findTrackUriInReactFiber(el) {
    let cur = el;
    for (let depth = 0; cur && depth < 12; depth++) {
      try {
        const keys = Object.keys(cur);
        for (const k of keys) {
          if (k.startsWith("__reactProps$") || k.startsWith("__reactFiber$")) {
            let node = cur[k];
            for (let steps = 0; node && steps < 8; steps++) {
              const props = node.memoizedProps || node;
              if (props) {
                const candidates = [
                  props.uri,
                  props.trackUri,
                  props.item?.uri,
                  props.track?.uri,
                  props.data?.uri,
                  props.value?.uri,
                  props.contextMenuProps?.uri,
                  props.children?.props?.uri
                ];
                for (const c of candidates) {
                  if (isValidSpotifyTrackUri(c)) {
                    const name = props.item?.name || props.track?.name || props.name || "";
                    const artistsArr = props.item?.artists || props.track?.artists || props.artists;
                    const artist = Array.isArray(artistsArr) ? artistsArr.map(a => a?.name || a).filter(Boolean).join(", ") : "";
                    return { uri: c, title: name, artist };
                  }
                }
              }
              node = node.return || null;
            }
          }
        }
      } catch (_) {}
      cur = cur.parentElement;
    }
    return null;
  }

  function resolveTrackContextFromTarget(target, providedUri = "") {
    let uri = isValidSpotifyTrackUri(providedUri) ? providedUri.trim() : "";
    let title = "";
    let artist = "";

    if (target) {
      // 1. Check React fiber/props first (works even on greyed-out censored tracks without <a> tags!)
      const fiberInfo = findTrackUriInReactFiber(target);
      if (fiberInfo) {
        if (!uri && isValidSpotifyTrackUri(fiberInfo.uri)) uri = fiberInfo.uri;
        if (fiberInfo.title) title = fiberInfo.title;
        if (fiberInfo.artist) artist = fiberInfo.artist;
      }

      // 2. Check enclosing track row ONLY for /track/ links (NEVER /album/!)
      const row = target.closest('[data-testid="tracklist-row"], div[role="row"], .xwwlUJUZLpjPnZByq04Y, [class*="trackListRow"]');
      if (row) {
        if (!uri) {
          const dataUriEl = row.matches('[data-uri^="spotify:track:"]') ? row : row.querySelector('[data-uri^="spotify:track:"]');
          if (dataUriEl) {
            const du = dataUriEl.getAttribute("data-uri");
            if (isValidSpotifyTrackUri(du)) uri = du;
          }
        }
        if (!uri) {
          const trackLink = row.querySelector('a[href*="/track/"]');
          if (trackLink) {
            const m = (trackLink.getAttribute("href") || "").match(/\/track\/([A-Za-z0-9]{15,30})/);
            if (m) uri = `spotify:track:${m[1]}`;
          }
        }
        if (!title) {
          const titleEl = row.querySelector('a[data-testid="internal-track-link"], .WefHxIjXRkivXjQbBdqC, [data-encore-id="text"], div[dir="auto"], .standalone-ellipsis-one-line');
          if (titleEl) {
            const t = (titleEl.textContent || "").trim();
            if (t.length > 0 && !/^\d+$/.test(t)) title = t;
          }
        }
        if (!artist) {
          const aLinks = row.querySelectorAll('a[href*="/artist/"]');
          if (aLinks.length > 0) {
            artist = Array.from(aLinks).map(a => (a.textContent || "").trim()).filter(Boolean).join(", ");
          }
        }
      } else {
        // Direct link click (only /track/, never /album/!)
        if (!uri) {
          const withLink = target.closest('a[href*="/track/"]');
          if (withLink) {
            const m = (withLink.getAttribute("href") || "").match(/\/track\/([A-Za-z0-9]{15,30})/);
            if (m) uri = `spotify:track:${m[1]}`;
          }
        }
      }
    }

    // 3. Fallback to currently playing track ONLY if nothing was found on the clicked row
    const cur = Spicetify.Player?.data?.item;
    if (!uri && !title && cur) {
      if (isValidSpotifyTrackUri(cur.uri)) uri = cur.uri;
      if (cur.name) title = cur.name;
      if (cur.artists) artist = cur.artists.map(a => a.name).join(", ");
    }

    const id = isValidSpotifyTrackUri(uri) ? uri.split(":")[2] : "";
    return { uri, id, title, artist };
  }

  async function uploadAudioFileFromPC(file, statusEl) {
    const fname = encodeURIComponent(file.name || "track.mp3");
    let cloudUrl = "";
    let localUrl = "";

    // 1. Try uploading to Render cloud (so it plays on BOTH PC AND iPhone!)
    try {
      if (statusEl) statusEl.textContent = "⏳ Загрузка файла в облако (ПК + iPhone)...";
      const res = await fetchWithTimeout(`${activeServerUrl}/api/upload?filename=${fname}`, {
        method: "POST",
        headers: { "Content-Type": "application/octet-stream" },
        body: file
      }, 60000);
      if (res.ok) {
        const data = await res.json();
        if (data && data.url) cloudUrl = data.url;
      }
    } catch (e) {
      console.warn("[AntiCensor PC] Cloud audio upload failed:", e);
    }

    // 2. Also upload to local bridge for instant 0ms playback on PC
    try {
      if (await probeLocalBridge()) {
        const resL = await fetchWithTimeout(`${LOCAL_BRIDGE_URL}/api/upload?filename=${fname}`, {
          method: "POST",
          headers: { "Content-Type": "application/octet-stream" },
          body: file
        }, 30000);
        if (resL.ok) {
          const dataL = await resL.json();
          if (dataL && dataL.url) localUrl = dataL.url;
        }
      }
    } catch (_) {}

    return cloudUrl || localUrl || "";
  }

  async function openAntiCensorModal(rawUriOrCtx) {
    let ctx = (rawUriOrCtx && typeof rawUriOrCtx === "object")
      ? rawUriOrCtx
      : resolveTrackContextFromTarget(lastRightClickedTarget, typeof rawUriOrCtx === "string" ? rawUriOrCtx : "");

    let uri = isValidSpotifyTrackUri(ctx.uri) ? ctx.uri : "";
    let trackId = uri ? uri.split(":")[2] : "";
    let trackTitle = ctx.title || "";
    let trackArtist = ctx.artist || "";

    const currentItem = Spicetify.Player?.data?.item;
    if (!uri && !trackTitle && currentItem) {
      if (isValidSpotifyTrackUri(currentItem.uri)) {
        uri = currentItem.uri;
        trackId = uri.split(":")[2];
      }
      trackTitle = currentItem.name || "";
      trackArtist = currentItem.artists ? currentItem.artists.map(a => a.name).join(", ") : "";
    }

    if (trackId && trackId.length === 22 && (!trackTitle || !trackArtist)) {
      try {
        if (Spicetify.CosmosAsync?.get) {
          const meta = await Spicetify.CosmosAsync.get(`https://api.spotify.com/v1/tracks/${trackId}`);
          if (meta) {
            trackTitle = meta.name || trackTitle;
            trackArtist = meta.artists?.map(a => a.name).join(", ") || trackArtist;
          }
        }
      } catch (_) {}
    }

    if (!trackTitle) trackTitle = trackId || "Текущий трек";

    const existingUrl = getReplacementUrlForInfo({ id: trackId, uri, title: trackTitle, artist: trackArtist }) || "";

    const oldOverlay = document.getElementById("anticensor-modal-overlay");
    if (oldOverlay) oldOverlay.remove();

    const overlay = document.createElement("div");
    overlay.id = "anticensor-modal-overlay";
    overlay.style.cssText = "position: fixed; inset: 0; background: rgba(0,0,0,0.75); display: flex; align-items: center; justify-content: center; z-index: 99999; backdrop-filter: blur(4px); font-family: var(--font-family, sans-serif);";

    const modal = document.createElement("div");
    modal.style.cssText = "background: #242424; color: #fff; width: 500px; max-width: 92vw; border-radius: 12px; padding: 24px; box-shadow: 0 10px 40px rgba(0,0,0,0.9); display: flex; flex-direction: column; gap: 14px; border: 1px solid rgba(255,255,255,0.15); box-sizing: border-box; overflow: hidden;";

    modal.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: center;">
        <h2 style="margin: 0; font-size: 18px; font-weight: 700; display: flex; align-items: center; gap: 8px;">
          <span>☁️</span> AntiCensor — Замена трека
        </h2>
        <button id="anticensor-close-btn" style="background: none; border: none; color: #b3b3b3; font-size: 20px; cursor: pointer; padding: 4px;">✕</button>
      </div>

      <div style="background: rgba(255,255,255,0.06); padding: 12px 14px; border-radius: 8px; overflow: hidden; max-width: 100%; box-sizing: border-box;">
        <div style="font-weight: 700; font-size: 15px; color: #fff; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${trackTitle}</div>
        <div style="font-size: 12px; color: #b3b3b3; margin-top: 3px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${trackArtist ? trackArtist + (uri ? " • " + uri : "") : (uri || "Локальный поиск по названию")}</div>
        <div id="anticensor-active-status" style="font-size: 12px; color: ${existingUrl ? "#1ed760" : "#a7a7a7"}; margin-top: 8px; font-weight: 600; overflow-wrap: anywhere; word-break: break-all; white-space: normal; line-height: 1.35; max-height: 58px; overflow-y: auto;">
          ${existingUrl ? "✅ Активная замена: " + existingUrl : "⚪️ Замена не установлена"}
        </div>
      </div>

      <div style="display: flex; flex-direction: column; gap: 8px;">
        <label style="font-size: 12px; color: #b3b3b3; font-weight: 600;">Ссылка на трек (SoundCloud / MP3):</label>
        <input id="anticensor-url-input" type="text" placeholder="https://soundcloud.com/... или https://on.soundcloud.com/..." value="${existingUrl}" style="background: #333; border: 1px solid #555; color: #fff; padding: 10px 14px; border-radius: 6px; font-size: 13px; outline: none; width: 100%; box-sizing: border-box;" />
      </div>

      <div style="display: flex; align-items: center; gap: 10px;">
        <input id="anticensor-file-input" type="file" accept="audio/*,.mp3,.wav,.m4a,.ogg,.flac" style="display: none;" />
        <button id="anticensor-upload-btn" type="button" style="background: rgba(30,215,96,0.14); color: #1ed760; border: 1px solid rgba(30,215,96,0.45); padding: 9px 14px; border-radius: 8px; font-weight: 700; font-size: 12px; cursor: pointer; width: 100%; text-align: center;">
          📁 Загрузить аудиофайл с ПК (MP3 / WAV / M4A / OGG)
        </button>
      </div>
      <div id="anticensor-upload-status" style="font-size: 11px; color: #b3b3b3; min-height: 14px; margin-top: -8px;"></div>

      <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 4px; gap: 8px;">
        <div>
          ${existingUrl ? `<button id="anticensor-delete-btn" style="background: #e91429; color: #fff; border: none; padding: 8px 16px; border-radius: 20px; font-weight: 700; font-size: 12px; cursor: pointer;">Удалить замену</button>` : ""}
        </div>
        <div style="display: flex; gap: 10px;">
          <button id="anticensor-cancel-btn" style="background: transparent; color: #b3b3b3; border: 1px solid #727272; padding: 8px 16px; border-radius: 20px; font-weight: 700; font-size: 12px; cursor: pointer;">Отмена</button>
          <button id="anticensor-save-btn" style="background: #1ed760; color: #000; border: none; padding: 8px 20px; border-radius: 20px; font-weight: 700; font-size: 12px; cursor: pointer;">💾 Сохранить</button>
        </div>
      </div>
    `;

    overlay.appendChild(modal);
    document.body.appendChild(overlay);

    const input = modal.querySelector("#anticensor-url-input");
    const fileInput = modal.querySelector("#anticensor-file-input");
    const uploadBtn = modal.querySelector("#anticensor-upload-btn");
    const uploadStatus = modal.querySelector("#anticensor-upload-status");
    input.focus();
    input.select();

    const closeModal = () => overlay.remove();

    modal.querySelector("#anticensor-close-btn").onclick = closeModal;
    modal.querySelector("#anticensor-cancel-btn").onclick = closeModal;
    overlay.onclick = (e) => { if (e.target === overlay) closeModal(); };

    async function applyAndSaveUrl(rawVal) {
      const val = cleanReplacementUrl(rawVal);
      if (!val) {
        alert("Введите ссылку на трек из SoundCloud или выберите аудиофайл с ПК!");
        return;
      }
      const savedKeys = saveLocalOverride(uri, trackId, val, trackTitle, trackArtist);
      const batchPayload = {};
      for (const k of savedKeys) batchPayload[k] = val;
      const ok = await syncPushBatchToCloud(batchPayload);
      if (val.includes("soundcloud.com/") || val.includes("on.soundcloud.com/")) {
        try {
          fetch(`${activeServerUrl}/api/add_track`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ key: uri || savedKeys[0], url: val })
          }).catch(() => {});
          if (localBridgeAlive) {
            fetch(`${LOCAL_BRIDGE_URL}/preload?url=${encodeURIComponent(val)}`).catch(() => {});
          }
        } catch (_) {}
      }
      if (Spicetify.showNotification) {
        Spicetify.showNotification(ok
          ? "☁️ AntiCensor: Сохранено и синхронизировано (ПК ↔ Мобилка)!"
          : "💾 AntiCensor: Сохранено на ПК!");
      }
      closeModal();

      // If this track is currently loaded in Spotify player, start replacement immediately!
      const curNow = Spicetify.Player?.data?.item;
      if (curNow && ((uri && curNow.uri === uri) || (trackTitle && normalizeKey(curNow.name) === normalizeKey(trackTitle)))) {
        const cover = curNow.images?.[0]?.url || "";
        startReplacement(trackId || uri || trackTitle, val, 0, -1, trackTitle, trackArtist, cover);
      }
    }

    uploadBtn.onclick = () => fileInput.click();
    fileInput.onchange = async () => {
      const f = fileInput.files && fileInput.files[0];
      if (!f) return;
      uploadBtn.disabled = true;
      uploadBtn.textContent = "⏳ Конвертация и загрузка...";
      const uploadedUrl = await uploadAudioFileFromPC(f, uploadStatus);
      uploadBtn.disabled = false;
      uploadBtn.textContent = "📁 Загрузить аудиофайл с ПК (MP3 / WAV / M4A / OGG)";
      if (uploadedUrl) {
        input.value = uploadedUrl;
        uploadStatus.style.color = "#1ed760";
        uploadStatus.textContent = "✅ Файл загружен! Сохраняем замену...";
        await applyAndSaveUrl(uploadedUrl);
      } else {
        uploadStatus.style.color = "#e91429";
        uploadStatus.textContent = "❌ Не удалось загрузить файл (проверь размер до 35 МБ и связь с сервером)";
      }
    };

    const deleteBtn = modal.querySelector("#anticensor-delete-btn");
    if (deleteBtn) {
      deleteBtn.onclick = async () => {
        const delKeys = deleteLocalOverride(uri, trackId, trackTitle, trackArtist);
        const delPayload = {};
        for (const k of delKeys) delPayload[k] = "";
        await syncPushBatchToCloud(delPayload);
        if (Spicetify.showNotification) Spicetify.showNotification("🗑️ AntiCensor: Замена удалена на ПК и мобилке");
        closeModal();
      };
    }

    modal.querySelector("#anticensor-save-btn").onclick = async () => {
      await applyAndSaveUrl(input.value);
    };
  }

  let lastRightClickedTarget = null;
  window.addEventListener("contextmenu", (e) => {
    lastRightClickedTarget = e.target;
  }, true);

  function hookDOMContextMenu() {
    const observer = new MutationObserver(() => {
      const menus = document.querySelectorAll('ul.main-contextMenu-menu, [role="menu"]');
      menus.forEach(menu => {
        if (menu.querySelector(".anticensor-dom-menu-item")) return;

        const text = menu.textContent || "";
        if (!text.includes("плейлист") && !text.includes("Любимые") && !text.includes("очередь") && !text.includes("playlist") && !text.includes("queue") && !text.includes("Share") && !text.includes("Поделиться")) {
          return;
        }

        const li = document.createElement("li");
        li.className = "main-contextMenu-menuItem anticensor-dom-menu-item";
        li.setAttribute("role", "presentation");
        li.style.cssText = "border-top: 1px solid rgba(255,255,255,0.1); margin-top: 4px; padding-top: 4px;";

        const btn = document.createElement("button");
        btn.className = "main-contextMenu-menuItemButton";
        btn.setAttribute("role", "menuitem");
        btn.style.cssText = "color: #1ed760 !important; font-weight: 700; width: 100%; display: flex; align-items: center; gap: 8px; background: none; border: none; cursor: pointer; padding: 10px 14px; text-align: left;";
        btn.innerHTML = `
          <svg width="16" height="16" viewBox="0 0 16 16" fill="#1ed760" style="flex-shrink: 0;"><path d="M12.5 13H3.75A2.75 2.75 0 0 1 1 10.25c0-1.27.87-2.34 2.07-2.65A4.5 4.5 0 0 1 11.83 5.4 3.75 3.75 0 0 1 15 9.07 2.93 2.93 0 0 1 12.5 13z"></path></svg>
          <span style="color: #1ed760 !important; font-size: 13px;">AntiCensor: Заменить трек (SC / Файл)</span>
        `;

        btn.onclick = (e) => {
          e.preventDefault();
          e.stopPropagation();
          menu.remove();
          const ctx = resolveTrackContextFromTarget(lastRightClickedTarget);
          openAntiCensorModal(ctx);
        };

        li.appendChild(btn);
        menu.appendChild(li);
      });
    });
    observer.observe(document.body, { childList: true, subtree: true });
  }

  function setupContextMenu() {
    hookDOMContextMenu();

    if (!Spicetify?.ContextMenu?.Item) {
      setTimeout(setupContextMenu, 400);
      return;
    }

    try {
      new Spicetify.ContextMenu.Item(
        "☁️ AntiCensor: Заменить трек (SC / Файл)",
        (uris) => {
          const first = (uris && uris[0] && isValidSpotifyTrackUri(uris[0])) ? uris[0] : "";
          const ctx = resolveTrackContextFromTarget(lastRightClickedTarget, first);
          openAntiCensorModal(ctx);
        },
        () => true
      ).register();
    } catch (_) {}
  }

  function openAntiCensorDashboard() {
    const oldOverlay = document.getElementById("anticensor-modal-overlay");
    if (oldOverlay) oldOverlay.remove();

    const overrides = getOverrides();
    const count = Object.keys(overrides).length;

    // Group unique replacement entries cleanly (show both spotify:track:... AND mobile "artist - title" entries!)
    const seenUrls = new Map();
    for (const [k, v] of Object.entries(overrides)) {
      if (!v || typeof v !== "string" || v.startsWith("local://")) continue;
      if (!seenUrls.has(v)) {
        seenUrls.set(v, [k]);
      } else {
        seenUrls.get(v).push(k);
      }
    }

    let rowsHtml = "";
    const entries = Array.from(seenUrls.entries());
    for (const [targetUrl, keyList] of entries.slice(0, 50)) {
      // Pick the most human-readable key for display
      const humanKey = keyList.find(k => !k.startsWith("spotify:track:") && k.length !== 22 && k.includes(" - "))
        || keyList.find(k => !k.startsWith("spotify:track:") && k.length !== 22)
        || keyList.find(k => k.startsWith("spotify:track:"))
        || keyList[0];
      const safeKeysAttr = encodeURIComponent(JSON.stringify(keyList));
      rowsHtml += `
        <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 10px; background: rgba(255,255,255,0.04); border-radius: 4px; font-size: 12px;">
          <div style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 370px;">
            <div style="color: #fff; font-weight: 600;" title="${keyList.join(', ')}">${humanKey}</div>
            <div style="color: #1ed760; font-size: 11px;">${targetUrl}</div>
          </div>
          <button class="anticensor-row-del" data-keys="${safeKeysAttr}" style="background: none; border: 1px solid #e91429; color: #e91429; border-radius: 4px; padding: 2px 8px; font-size: 11px; cursor: pointer;">✕</button>
        </div>
      `;
    }

    const overlay = document.createElement("div");
    overlay.id = "anticensor-modal-overlay";
    overlay.style.cssText = "position: fixed; inset: 0; background: rgba(0,0,0,0.75); display: flex; align-items: center; justify-content: center; z-index: 99999; backdrop-filter: blur(4px); font-family: var(--font-family, sans-serif);";

    const modal = document.createElement("div");
    modal.style.cssText = "background: #242424; color: #fff; width: 540px; max-width: 90vw; max-height: 82vh; border-radius: 10px; padding: 24px; box-shadow: 0 10px 40px rgba(0,0,0,0.9); display: flex; flex-direction: column; gap: 14px; border: 1px solid rgba(255,255,255,0.15);";

    const statusDot = cloudConnected ? "🟢 Сопряжено (ПК ↔ Мобилка)" : "🟡 Ожидание синхронизации с облаком";
    const syncTimeStr = lastSyncTimestamp ? new Date(lastSyncTimestamp).toLocaleTimeString() : "ещё не было";

    modal.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: center;">
        <h2 style="margin: 0; font-size: 18px; font-weight: 700; display: flex; align-items: center; gap: 8px;">
          <span>☁️</span> AntiCensor Dashboard
        </h2>
        <button id="anticensor-dash-close" style="background: none; border: none; color: #b3b3b3; font-size: 20px; cursor: pointer;">✕</button>
      </div>

      <div style="background: rgba(30, 215, 96, 0.1); border: 1px solid rgba(30, 215, 96, 0.3); padding: 12px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center; gap: 10px;">
        <div>
          <div id="anticensor-dash-status" style="font-size: 13px; font-weight: 700; color: #1ed760;">${statusDot}</div>
          <div style="font-size: 11px; color: #b3b3b3; margin-top: 2px;">Треков: ${entries.length} (${count} ключей) • Синхр: ${syncTimeStr}</div>
        </div>
        <button id="anticensor-sync-now" style="background: #1ed760; color: #000; border: none; padding: 7px 14px; border-radius: 16px; font-weight: 700; font-size: 11px; cursor: pointer; white-space: nowrap;">🔄 Сопряжение ПК ↔ Мобилка</button>
      </div>

      <div style="display: flex; justify-content: space-between; align-items: center;">
        <div style="font-size: 12px; color: #b3b3b3; font-weight: 600;">Активные замены (Мобилка + ПК):</div>
        <button id="anticensor-replace-current" style="background: rgba(255,255,255,0.1); color: #fff; border: 1px solid rgba(255,255,255,0.2); padding: 4px 12px; border-radius: 14px; font-size: 11px; font-weight: 600; cursor: pointer;">➕ Заменить текущий трек</button>
      </div>

      <div style="display: flex; flex-direction: column; gap: 6px; overflow-y: auto; max-height: 280px; padding-right: 4px;">
        ${rowsHtml || '<div style="color: #727272; font-size: 12px; text-align: center; padding: 20px;">Нет замен. Кликните ПКМ по треку → "AntiCensor: Заменить трек" или нажмите "➕ Заменить текущий трек"</div>'}
      </div>

      <div style="display: flex; justify-content: flex-end; margin-top: 4px;">
        <button id="anticensor-dash-ok" style="background: #333; color: #fff; border: 1px solid #555; padding: 6px 18px; border-radius: 16px; font-weight: 600; font-size: 12px; cursor: pointer;">Закрыть</button>
      </div>
    `;

    overlay.appendChild(modal);
    document.body.appendChild(overlay);

    const closeDash = () => overlay.remove();
    modal.querySelector("#anticensor-dash-close").onclick = closeDash;
    modal.querySelector("#anticensor-dash-ok").onclick = closeDash;
    overlay.onclick = (e) => { if (e.target === overlay) closeDash(); };

    modal.querySelector("#anticensor-replace-current").onclick = () => {
      closeDash();
      const curUri = Spicetify.Player?.data?.item?.uri || "spotify:track:custom";
      openAntiCensorModal(curUri);
    };

    const syncBtn = modal.querySelector("#anticensor-sync-now");
    syncBtn.onclick = async () => {
      syncBtn.disabled = true;
      syncBtn.textContent = "⏳ Синхронизация...";
      const res = await syncBidirectionalWithCloud(true, 1);
      if (res.ok) {
        closeDash();
        openAntiCensorDashboard();
      } else {
        syncBtn.disabled = false;
        syncBtn.textContent = "🔄 Повторить сопряжение";
      }
    };

    modal.querySelectorAll(".anticensor-row-del").forEach(btn => {
      btn.onclick = async () => {
        try {
          const keyList = JSON.parse(decodeURIComponent(btn.getAttribute("data-keys")));
          const delPayload = {};
          const local = getLocalOverridesOnly();
          for (const k of keyList) {
            delete local[k];
            delete cloudOverrides[k];
            delPayload[k] = "";
          }
          markDeleted(keyList);
          localStorage.setItem(OVERRIDES_KEY, JSON.stringify(local));
          await syncPushBatchToCloud(delPayload);
          btn.parentElement.remove();
          if (Spicetify.showNotification) Spicetify.showNotification("🗑️ Удалено на ПК и мобилке");
        } catch (_) {}
      };
    });
  }

  // --- IMAGE FALLBACK (RU IP: i.scdn.co/mosaic.scdn.co часто заблокированы) ---
  // Если обложка не загрузилась напрямую — перезапрашиваем её через публичный
  // image-прокси, который качает картинку со своего сервера.
  const IMG_PROXY_PREFIX = "https://wsrv.nl/?url=";        // резервный внешний прокси
  const SPOTIFY_IMG_HOST_RE = /(i\.scdn\.co|mosaic\.scdn\.co|image-cdn-[a-z0-9-]+\.spotifycdn\.com|spotifycdn\.com)/i;
  const ourImageProxy = (u) => `${activeServerUrl}/img?url=${encodeURIComponent(u)}`;
  const externalImageProxy = (u) => IMG_PROXY_PREFIX + encodeURIComponent(u);
  const isSpotifyImage = (u) => typeof u === "string" && SPOTIFY_IMG_HOST_RE.test(u);

  function installImageFallback() {
    // 1) <img> не загрузился (error не всплывает — слушаем в capture-фазе)
    document.addEventListener("error", (e) => {
      const el = e.target;
      if (!el || el.tagName !== "IMG") return;
      const src = el.getAttribute("src") || "";
      try {
        el.removeAttribute("srcset");
        if (isSpotifyImage(src)) {
          // 1) наш мост, 2) внешний прокси как резерв
          el.setAttribute("src", ourImageProxy(src));
          console.log("[AntiCensor PC] cover -> bridge:", src.slice(0, 60));
        } else if (src.startsWith(`${activeServerUrl}/img?url=`)) {
          el.setAttribute("src", externalImageProxy(decodeURIComponent(src.split("url=")[1] || "")));
          console.log("[AntiCensor PC] cover -> external proxy");
        }
      } catch (_) {}
    }, true);

    // 2) background-image в inline-стилях (карточки артистов, мозаики плейлистов)
    const seen = new WeakSet();
    const sweep = () => {
      try {
        const nodes = document.querySelectorAll('[style*="scdn.co"], [style*="spotifycdn.com"]');
        nodes.forEach((el) => {
          if (seen.has(el)) return;
          const style = el.getAttribute("style") || "";
          const m = style.match(/url\((['"]?)(https:\/\/[^)'"]+)\1\)/);
          if (!m || !isSpotifyImage(m[2])) return;
          seen.add(el);
          el.setAttribute("style", style.split(m[2]).join(ourImageProxy(m[2])));
        });
      } catch (_) {}
    };
    setInterval(sweep, 4000);
    setTimeout(sweep, 1500);
    console.log("[AntiCensor PC] image fallback installed");
  }

  function setupTopbarButton() {
    if (!Spicetify?.Topbar?.Button) {
      setTimeout(setupTopbarButton, 400);
      return;
    }

    const cloudIcon = `<svg viewBox="0 0 16 16" width="16" height="16" fill="currentColor"><path d="M12.5 13H3.75A2.75 2.75 0 0 1 1 10.25c0-1.27.87-2.34 2.07-2.65A4.5 4.5 0 0 1 11.83 5.4 3.75 3.75 0 0 1 15 9.07 2.93 2.93 0 0 1 12.5 13z"></path></svg>`;

    new Spicetify.Topbar.Button(
      "AntiCensor",
      cloudIcon,
      () => {
        openAntiCensorDashboard();
      }
    );
    console.log("[AntiCensor PC] Topbar button registered successfully!");
  }

  function getOverrides() {
    const local = getLocalOverridesOnly();
    // filterTombstoned критичен: без него удалённая замена возвращалась из BUILTIN_OVERRIDES/облака
    return filterTombstoned(Object.assign({}, BUILTIN_OVERRIDES, cloudOverrides, local));
  }

  function getReplacementUrlForInfo(info) {
    if (!info) return undefined;
    const ov = getOverrides();

    const isPlayable = (u) => typeof u === "string" && u.trim().length > 3 && !u.trim().startsWith("local://");

    // Build normalized lookup table for case/bullet/space-insensitive matching with iPhone!
    const normMap = {};
    for (const [k, v] of Object.entries(ov)) {
      if (!isPlayable(v)) continue;
      normMap[k] = v;
      const nk = normalizeKey(k);
      if (nk && !normMap[nk]) normMap[nk] = v;
    }

    if (info.uri) {
      if (isPlayable(normMap[info.uri])) return normMap[info.uri];
      const lowUri = info.uri.toLowerCase();
      if (isPlayable(normMap[lowUri])) return normMap[lowUri];
      const normUri = normalizeKey(info.uri);
      if (isPlayable(normMap[normUri])) return normMap[normUri];
    }

    if (info.id) {
      if (isPlayable(normMap[info.id])) return normMap[info.id];
      const lowId = info.id.toLowerCase();
      if (isPlayable(normMap[lowId])) return normMap[lowId];
    }

    if (info.artist && info.title) {
      const fullKey = normalizeKey(`${info.artist} - ${info.title}`);
      if (isPlayable(normMap[fullKey])) return normMap[fullKey];

      const firstArtist = info.artist.split(",")[0].trim();
      if (firstArtist) {
        const firstKey = normalizeKey(`${firstArtist} - ${info.title}`);
        if (isPlayable(normMap[firstKey])) return normMap[firstKey];
      }
    }

    // Матч по ОДНОМУ названию — только если артист неизвестен.
    // Иначе любой чужой трек с похожим названием получал чужую замену (та самая
    // «подвязалась замена, которую я не ставил»).
    if (info.title && !info.artist) {
      const titleLower = normalizeKey(info.title);
      if (titleLower.length >= 2 && isPlayable(normMap[titleLower])) {
        return normMap[titleLower];
      }
      for (const tr of BUILTIN_ALBUM_TRACKS) {
        if (titleLower === normalizeKey(tr.title) || tr.aliases.some(a => titleLower === normalizeKey(a))) {
          return `/audio/${tr.file}`;
        }
      }
    }

    return undefined;
  }

  function trackIdFromUri(uri) {
    if (!uri || typeof uri !== "string") return null;
    const clean = uri.split("?")[0].trim();
    const parts = clean.split(":");
    return (parts[0] === "spotify" && parts[1] === "track" && parts[2]) ? parts[2] : clean;
  }

  // флаг: Spotify стоит на паузе потому, что мы включили замену
  let spotifyPausedByUs = false;

  function pauseAllSpotifyPlayback() {
    spotifyPausedByUs = true;
    try { Spicetify.Player?.pause(); } catch (_) {}
    try { Spicetify.Platform?.PlayerAPI?.pause(); } catch (_) {}
    try { Spicetify.PlaybackControl?.pause(); } catch (_) {}
  }

  // Возвращаем Spotify к жизни, когда замена закончилась/переключили трек.
  function resumeSpotifyIfWePausedIt() {
    if (!spotifyPausedByUs) return;
    spotifyPausedByUs = false;
    console.log("[AntiCensor PC] restore Spotify playback");
    try { Spicetify.Player?.play?.(); } catch (_) {}
    try { Spicetify.Platform?.PlayerAPI?.play?.(); } catch (_) {}
    try { Spicetify.PlaybackControl?.play?.(); } catch (_) {}
  }

  // --- PLAYER STATE ---
  let ourAudio = null;
  let isAntiCensorPlaying = false;
  let activeSessionId = 0;
  let currentPlayingTrackId = null;
  let currentPlayingTrackIndex = -1;
  let currentPlayingTrackTitle = "";
  let currentPlayingTrackArtist = "m1raOnTheBlock";
  let currentPlayingTrackCover = ALBUM_COVER_URL;
  let userVolume = 1.0;
  let progressInterval = null;
  let isDraggingProgress = false;

  try {
    const saved = localStorage.getItem(VOLUME_KEY);
    if (saved !== null && !isNaN(parseFloat(saved))) {
      const parsed = parseFloat(saved);
      if (parsed > 0.05 && parsed <= 1) userVolume = parsed;
    }
  } catch (_) {}

  function setUserVolume(vol) {
    if (typeof vol !== "number" || isNaN(vol)) return;
    if (vol >= 0 && vol <= 1) {
      userVolume = vol;
      try { localStorage.setItem(VOLUME_KEY, userVolume.toString()); } catch (_) {}
    }
    if (ourAudio) {
      ourAudio.volume = userVolume;
    }
  }

  function getStreamUrl(inputUrl, forceCloud = false) {
    if (!inputUrl) return null;
    const u = cleanReplacementUrl(inputUrl);
    const base = (!forceCloud && localBridgeAlive) ? LOCAL_BRIDGE_URL : activeServerUrl;
    if (u.startsWith("http://127.0.0.1:") || u.startsWith("http://localhost:")) {
      if (forceCloud && u.includes("/audio/")) {
        return `${activeServerUrl}/audio/${u.split("/audio/")[1]}`;
      }
      return u;
    }
    if (u.startsWith("/audio/")) {
      return `${base}${u}`;
    }
    if (u.includes("/audio/")) {
      const fname = u.split("/audio/")[1];
      return `${base}/audio/${fname}`;
    }
    if (u.includes("soundcloud.com/") || u.includes("on.soundcloud.com/")) {
      return `${base}/sc?url=${encodeURIComponent(u)}`;
    }
    return u;
  }

  // --- ГРОМКОСТЬ И ТЕКСТ: держим Spotify вровень с нашим аудио ---
  // Spotify стоит на паузе (иначе был бы двойной звук), поэтому его текст и
  // таймлайн не двигаются. Мы раз в ~700мс переставляем позицию Spotify на нашу,
  // чтобы караоке/текст шли синхронно, и зеркалим громкость Spotify в наше аудио.
  let lastLyricsSync = 0;
  let lastAppliedVolume = -1;

  function spotifyVolume() {
    try { return Spicetify.Player?.getVolume ? Spicetify.Player.getVolume() : null; } catch (_) {}
    try {
      const v = Spicetify.Platform?.PlayerAPI?._state?.volume;
      return typeof v === "number" ? v : null;
    } catch (_) {}
    return null;
  }

  function spotifySeek(ms) {
    try { if (Spicetify.Player?.seek) { Spicetify.Player.seek(ms); return true; } } catch (_) {}
    try {
      if (Spicetify.Platform?.PlayerAPI?.seekTo) { Spicetify.Platform.PlayerAPI.seekTo(ms); return true; }
    } catch (_) {}
    return false;
  }

  function syncSpotifyToOurAudio() {
    if (!isAntiCensorPlaying || !ourAudio) return;
    const now = Date.now();

    // 1) громкость Spotify -> наше аудио.
    // Spotify стоит на паузе, и на некоторых сборках getVolume() возвращает 0 —
    // если принять такой 0, замена становится беззвучной. Поэтому 0 игнорируем.
    const v = spotifyVolume();
    if (typeof v === "number" && v > 0.02 && Math.abs(v - lastAppliedVolume) > 0.02) {
      lastAppliedVolume = v;
      setUserVolume(Math.max(0.02, Math.min(1, v)));
    }

    // 2) позиция Spotify -> наша (чтобы текст/караоке двигались).
    // Редко и только при реальном расхождении: частые seek'и на паузе заставляли
    // Spotify заново буферизовать трек.
    if (now - lastLyricsSync > 2000) {
      lastLyricsSync = now;
      const ours = Math.floor((ourAudio.currentTime || 0) * 1000);
      let theirs = -1;
      try { theirs = Spicetify.Player?.getProgress ? Spicetify.Player.getProgress() : -1; } catch (_) {}
      if (ours > 0 && (theirs < 0 || Math.abs(theirs - ours) > 1500)) spotifySeek(ours);
    }
  }

  setInterval(syncSpotifyToOurAudio, 350);

  function stopReplacement() {
    activeSessionId++;
    currentPlayingTrackId = null;
    currentPlayingTrackIndex = -1;
    currentPlayingTrackTitle = "";
    isAntiCensorPlaying = false;

    if (progressInterval) {
      clearInterval(progressInterval);
      progressInterval = null;
    }

    if (ourAudio) {
      try {
        ourAudio.pause();
        ourAudio.removeAttribute("src");
        ourAudio.load();
        ourAudio.remove();
      } catch (_) {}
      ourAudio = null;
    }

    cleanTracklistRows();
    hideCustomPlayerUI();
    updatePlayPauseButtonIcons(false);
    // Раньше Spotify оставался на паузе, и следующие треки «не играли».
    resumeSpotifyIfWePausedIt();
  }

  function playNextAlbumTrack() {
    if (currentPlayingTrackIndex >= 0 && currentPlayingTrackIndex < BUILTIN_ALBUM_TRACKS.length - 1) {
      const nextIdx = currentPlayingTrackIndex + 1;
      const nextTr = BUILTIN_ALBUM_TRACKS[nextIdx];
      startReplacement(nextTr.id, `/audio/${nextTr.file}`, 0, nextIdx, nextTr.title);
    } else if (currentPlayingTrackIndex >= BUILTIN_ALBUM_TRACKS.length - 1) {
      stopReplacement();
    }
  }

  function playPrevAlbumTrack() {
    if (ourAudio && ourAudio.currentTime > 3.0) {
      ourAudio.currentTime = 0;
      updatePlayerBarUI();
      return;
    }
    if (currentPlayingTrackIndex > 0) {
      const prevIdx = currentPlayingTrackIndex - 1;
      const prevTr = BUILTIN_ALBUM_TRACKS[prevIdx];
      startReplacement(prevTr.id, `/audio/${prevTr.file}`, 0, prevIdx, prevTr.title);
    } else if (ourAudio) {
      ourAudio.currentTime = 0;
      updatePlayerBarUI();
    }
  }

  // --- BOTTOM PLAYER BAR UI INJECTION & ISOLATION ---
  function getNowPlayingBarContainers() {
    const bar = document.querySelector('.main-nowPlayingBar-container, [data-testid="now-playing-bar"], .hoqvQKg_ytpgc8RtcA5G, .XvuTwlgQRqJ5NnVLN9ZH, aside');
    if (!bar) return { bar: null, left: null, center: null, right: null };

    const left = bar.querySelector('.main-nowPlayingBar-left') || bar.children[0]?.children?.[0] || null;
    const center = bar.querySelector('.main-nowPlayingBar-center') || bar.children[0]?.children?.[1] || null;
    const right = bar.querySelector('.main-nowPlayingBar-right') || bar.children[0]?.children?.[2] || null;

    return { bar, left, center, right };
  }

  function ensurePlayerBarElements() {
    const { bar, left, center } = getNowPlayingBarContainers();
    if (!bar) return;

    const hasOurAudio = !!ourAudio;

    // 1. Left Container: Isolate completely so NO native track overlays!
    if (left) {
      let customLeft = document.getElementById("anticensor-nowplaying-left");
      if (!customLeft) {
        customLeft = document.createElement("div");
        customLeft.id = "anticensor-nowplaying-left";
        customLeft.style.cssText = "display: flex; align-items: center; width: auto; height: 56px;";
        customLeft.innerHTML = `
          <div style="width: 56px; height: 56px; border-radius: 4px; overflow: hidden; margin-right: 12px; flex-shrink: 0; box-shadow: 0 0 10px rgba(0,0,0,0.3);">
            <img id="anticensor-cover-img" src="${ALBUM_COVER_URL}" style="width: 100%; height: 100%; object-fit: cover; display: block;" />
          </div>
          <div style="display: flex; flex-direction: column; justify-content: center; overflow: hidden; margin-right: 12px; max-width: 250px;">
            <div id="anticensor-track-title" style="color: #ffffff; font-size: 14px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-family: var(--font-family, sans-serif); line-height: 1.2;"></div>
            <div id="anticensor-track-artist" style="color: #b3b3b3; font-size: 11px; margin-top: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-family: var(--font-family, sans-serif); line-height: 1.2;">m1raOnTheBlock</div>
          </div>
          <button id="anticensor-like-btn" title="Сохранить в Любимые" style="background: none; border: none; color: #1ed760; cursor: pointer; padding: 4px; display: flex; align-items: center; flex-shrink: 0;">
            <svg role="img" height="16" width="16" viewBox="0 0 16 16" fill="currentColor">
              <path d="M15.724 4.22A4.313 4.313 0 0 0 12.192.814a4.269 4.269 0 0 0-3.622 1.13.837.837 0 0 1-1.14 0 4.272 4.272 0 0 0-3.62-1.13A4.315 4.315 0 0 0 .276 4.22c-.6 2.404.303 4.908 2.712 7.457 2.015 2.133 4.417 3.659 4.623 3.788a.72.72 0 0 0 .778 0c.206-.129 2.608-1.655 4.623-3.788 2.409-2.549 3.313-5.053 2.712-7.457z"></path>
            </svg>
          </button>
        `;
        left.appendChild(customLeft);
      }

      if (hasOurAudio) {
        customLeft.style.display = "flex";
        for (let i = 0; i < left.children.length; i++) {
          const c = left.children[i];
          if (c !== customLeft) {
            c.style.setProperty("display", "none", "important");
          }
        }
      } else {
        customLeft.style.display = "none";
        for (let i = 0; i < left.children.length; i++) {
          const c = left.children[i];
          if (c !== customLeft) {
            c.style.removeProperty("display");
          }
        }
      }
    }

    // 2. Center Container: Insert scrubber INSIDE player-controls so it occupies the exact playback-bar slot
    if (center) {
      const controls = center.querySelector('[data-testid="player-controls"], ._b8eissBsp4_ca4mU_sz') || center;
      const nativePlaybackBar = controls.querySelector('.playback-bar');

      let customBar = document.getElementById("anticensor-playback-bar");
      if (!customBar) {
        customBar = document.createElement("div");
        customBar.id = "anticensor-playback-bar";
        customBar.style.cssText = "display: flex; align-items: center; width: 100%; max-width: 722px; gap: 8px; height: 24px; user-select: none;";
        customBar.innerHTML = `
          <div id="anticensor-time-pos" style="color: #a7a7a7; font-size: 11px; min-width: 40px; text-align: right; font-family: var(--font-family, sans-serif); font-variant-numeric: tabular-nums;">0:00</div>
          <div id="anticensor-progress-bg" style="position: relative; flex-grow: 1; height: 4px; background: hsla(0,0%,100%,.3); border-radius: 2px; cursor: pointer;">
            <div id="anticensor-progress-fill" style="position: absolute; left: 0; top: 0; height: 100%; width: 0%; background: #ffffff; border-radius: 2px; pointer-events: none; transition: width 0.1s linear;"></div>
            <div id="anticensor-progress-thumb" style="position: absolute; top: 50%; width: 12px; height: 12px; border-radius: 50%; background: #ffffff; transform: translate(-50%, -50%); display: none; pointer-events: none; box-shadow: 0 2px 4px rgba(0,0,0,0.5);"></div>
          </div>
          <div id="anticensor-time-dur" style="color: #a7a7a7; font-size: 11px; min-width: 40px; text-align: left; font-family: var(--font-family, sans-serif); font-variant-numeric: tabular-nums;">0:00</div>
        `;
        if (nativePlaybackBar && nativePlaybackBar.parentNode) {
          nativePlaybackBar.parentNode.insertBefore(customBar, nativePlaybackBar.nextSibling);
        } else {
          controls.appendChild(customBar);
        }
        setupScrubberListeners(customBar);
      }

      if (hasOurAudio) {
        customBar.style.display = "flex";
        if (nativePlaybackBar) {
          nativePlaybackBar.style.setProperty("display", "none", "important");
        }
      } else {
        customBar.style.display = "none";
        if (nativePlaybackBar) {
          nativePlaybackBar.style.removeProperty("display");
        }
      }
    }
  }

  function hideCustomPlayerUI() {
    const customLeft = document.getElementById("anticensor-nowplaying-left");
    if (customLeft) customLeft.style.display = "none";

    const customBar = document.getElementById("anticensor-playback-bar");
    if (customBar) customBar.style.display = "none";

    const { left, center } = getNowPlayingBarContainers();
    if (left) {
      for (let i = 0; i < left.children.length; i++) {
        const c = left.children[i];
        if (c !== customLeft) {
          c.style.removeProperty("display");
        }
      }
    }
    if (center) {
      const controls = center.querySelector('[data-testid="player-controls"], ._b8eissBsp4_ca4mU_sz') || center;
      const nativePlaybackBar = controls.querySelector('.playback-bar');
      if (nativePlaybackBar) {
        nativePlaybackBar.style.removeProperty("display");
      }
    }
  }

  function setupScrubberListeners(customBar) {
    const bg = customBar.querySelector("#anticensor-progress-bg");
    if (!bg) return;

    function seekToEvent(e) {
      if (!ourAudio) return;
      let dur = ourAudio.duration;
      if (!dur || isNaN(dur) || dur < 1) {
        if (currentPlayingTrackIndex >= 0 && currentPlayingTrackIndex < BUILTIN_ALBUM_TRACKS.length) {
          dur = BUILTIN_ALBUM_TRACKS[currentPlayingTrackIndex].duration || 140;
        } else {
          dur = 140;
        }
      }
      const rect = bg.getBoundingClientRect();
      const clickX = e.clientX - rect.left;
      const width = rect.width;
      if (width > 0) {
        const fraction = Math.max(0, Math.min(1, clickX / width));
        ourAudio.currentTime = fraction * dur;
        updatePlayerBarUI();
      }
    }

    bg.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      seekToEvent(e);
    });

    bg.addEventListener("mousedown", (e) => {
      isDraggingProgress = true;
      bg.classList.add("dragging");
      seekToEvent(e);
    });

    window.addEventListener("mousemove", (e) => {
      if (isDraggingProgress) {
        seekToEvent(e);
      }
    });

    window.addEventListener("mouseup", () => {
      if (isDraggingProgress) {
        isDraggingProgress = false;
        bg.classList.remove("dragging");
      }
    });
  }

  function updatePlayPauseButtonIcons(isPlaying) {
    const playPauseBtns = document.querySelectorAll('[data-testid="control-button-playpause"], .player-controls__buttons button:nth-child(3)');
    playPauseBtns.forEach(btn => {
      btn.setAttribute("aria-label", isPlaying ? "Пауза" : "Играть");
      const svg = btn.querySelector("svg");
      if (svg) {
        if (isPlaying) {
          svg.innerHTML = '<path d="M2.7 1a.7.7 0 0 0-.7.7v12.6a.7.7 0 0 0 .7.7h2.6a.7.7 0 0 0 .7-.7V1.7a.7.7 0 0 0-.7-.7H2.7zm8 0a.7.7 0 0 0-.7.7v12.6a.7.7 0 0 0 .7.7h2.6a.7.7 0 0 0 .7-.7V1.7a.7.7 0 0 0-.7-.7h-2.6z"></path>';
        } else {
          svg.innerHTML = '<path d="M3 1.713a.7.7 0 0 1 1.05-.607l10.89 6.288a.7.7 0 0 1 0 1.212L4.05 14.894A.7.7 0 0 1 3 14.287V1.713z"></path>';
        }
      }
    });

    const bigPlayBtns = document.querySelectorAll('button[data-testid="play-button"], button[data-testid="action-bar-button"], .action-bar-button');
    bigPlayBtns.forEach(btn => {
      const isAlbum = window.location.href.includes("1f1OCxkJ43A1qy9qqFNfuX") || document.title.includes("Coll. of $hiT") || document.querySelector('h1')?.textContent?.includes("Coll. of $hiT");
      if (isAlbum) {
        const svg = btn.querySelector("svg");
        if (svg) {
          if (isPlaying) {
            svg.innerHTML = '<path d="M2.7 1a.7.7 0 0 0-.7.7v12.6a.7.7 0 0 0 .7.7h2.6a.7.7 0 0 0 .7-.7V1.7a.7.7 0 0 0-.7-.7H2.7zm8 0a.7.7 0 0 0-.7.7v12.6a.7.7 0 0 0 .7.7h2.6a.7.7 0 0 0 .7-.7V1.7a.7.7 0 0 0-.7-.7h-2.6z"></path>';
          } else {
            svg.innerHTML = '<path d="M3 1.713a.7.7 0 0 1 1.05-.607l10.89 6.288a.7.7 0 0 1 0 1.212L4.05 14.894A.7.7 0 0 1 3 14.287V1.713z"></path>';
          }
        }
      }
    });
  }

  function updatePlayerBarUI() {
    if (!ourAudio) return;
    try {
      ensurePlayerBarElements();

      const curTime = ourAudio.currentTime || 0;
      let dur = ourAudio.duration;
      if (!dur || isNaN(dur) || dur < 1) {
        if (currentPlayingTrackIndex >= 0 && currentPlayingTrackIndex < BUILTIN_ALBUM_TRACKS.length) {
          dur = BUILTIN_ALBUM_TRACKS[currentPlayingTrackIndex].duration || 140;
        } else {
          dur = 140;
        }
      }

      const pct = Math.min(100, Math.max(0, (curTime / dur) * 100));

      const customTitle = document.getElementById("anticensor-track-title");
      if (customTitle && customTitle.textContent !== currentPlayingTrackTitle) {
        customTitle.textContent = currentPlayingTrackTitle;
        customTitle.setAttribute("title", currentPlayingTrackTitle);
      }

      const customArtist = document.getElementById("anticensor-track-artist");
      if (customArtist && customArtist.textContent !== currentPlayingTrackArtist) {
        customArtist.textContent = currentPlayingTrackArtist;
      }

      const customCover = document.getElementById("anticensor-cover-img");
      if (customCover && currentPlayingTrackCover && customCover.src !== currentPlayingTrackCover) {
        customCover.src = currentPlayingTrackCover;
      }

      const customPos = document.getElementById("anticensor-time-pos");
      if (customPos) customPos.textContent = formatTime(curTime);

      const customDur = document.getElementById("anticensor-time-dur");
      if (customDur) customDur.textContent = formatTime(dur);

      const customFill = document.getElementById("anticensor-progress-fill");
      if (customFill) customFill.style.width = pct + "%";

      const customThumb = document.getElementById("anticensor-progress-thumb");
      if (customThumb) customThumb.style.left = pct + "%";

      updatePlayPauseButtonIcons(!ourAudio.paused);
    } catch (_) {}
  }

  function setupNavButtons() {
    const skipFwdBtn = document.querySelector('button[data-testid="control-button-skip-forward"], .player-controls__buttons button:nth-child(4)');
    if (skipFwdBtn && !skipFwdBtn.hasAttribute("data-anticensor-nav")) {
      skipFwdBtn.setAttribute("data-anticensor-nav", "true");
      skipFwdBtn.addEventListener("click", (e) => {
        if (ourAudio || currentPlayingTrackIndex >= 0) {
          e.preventDefault();
          e.stopPropagation();
          playNextAlbumTrack();
        }
      }, true);
    }

    const skipBackBtn = document.querySelector('button[data-testid="control-button-skip-back"], .player-controls__buttons button:nth-child(2)');
    if (skipBackBtn && !skipBackBtn.hasAttribute("data-anticensor-nav")) {
      skipBackBtn.setAttribute("data-anticensor-nav", "true");
      skipBackBtn.addEventListener("click", (e) => {
        if (ourAudio || currentPlayingTrackIndex >= 0) {
          e.preventDefault();
          e.stopPropagation();
          playPrevAlbumTrack();
        }
      }, true);
    }
  }

  // --- START REPLACEMENT PLAYBACK ---
  function startReplacement(trackId, url, retryCount = 0, albumIndex = -1, explicitTitle = "", explicitArtist = "", explicitCover = "") {
    const sessionId = ++activeSessionId;
    currentPlayingTrackId = trackId;

    if (albumIndex >= 0) {
      currentPlayingTrackIndex = albumIndex;
    } else {
      const foundIdx = BUILTIN_ALBUM_TRACKS.findIndex(t => t.id === trackId || t.uri === trackId || (explicitTitle && t.title.toLowerCase() === explicitTitle.toLowerCase()));
      currentPlayingTrackIndex = foundIdx >= 0 ? foundIdx : -1;
    }

    if (currentPlayingTrackIndex >= 0 && currentPlayingTrackIndex < BUILTIN_ALBUM_TRACKS.length) {
      currentPlayingTrackTitle = explicitTitle || BUILTIN_ALBUM_TRACKS[currentPlayingTrackIndex].title;
      currentPlayingTrackArtist = explicitArtist || "m1raOnTheBlock";
      currentPlayingTrackCover = explicitCover || ALBUM_COVER_URL;
    } else {
      currentPlayingTrackTitle = explicitTitle || trackId;
      currentPlayingTrackArtist = explicitArtist || "AntiCensor (SoundCloud)";
      currentPlayingTrackCover = explicitCover || ALBUM_COVER_URL;
    }

    const streamUrl = getStreamUrl(url, retryCount >= 1);
    if (!streamUrl) return;

    if (progressInterval) {
      clearInterval(progressInterval);
      progressInterval = null;
    }

    if (ourAudio) {
      try {
        ourAudio.pause();
        ourAudio.removeAttribute("src");
        ourAudio.load();
        ourAudio.remove();
      } catch (_) {}
      ourAudio = null;
    }

    console.log("[AntiCensor PC] Starting playback:", currentPlayingTrackTitle, "Artist:", currentPlayingTrackArtist, "URL:", streamUrl);

    // Stop and pause ALL native / remote Spotify playback!
    pauseAllSpotifyPlayback();

    const audio = new Audio();
    audio.crossOrigin = "anonymous";
    audio.preload = "auto";
    audio.volume = (typeof userVolume === "number" && userVolume >= 0 && userVolume <= 1) ? userVolume : 1.0;
    audio.muted = false;
    ourAudio = audio;
    document.body.appendChild(audio);

    audio.addEventListener("error", (e) => {
      console.warn("[AntiCensor] Audio tag error:", audio.error, "URL:", streamUrl, "retry:", retryCount);
      if (sessionId !== activeSessionId) return;

      if (retryCount < 2) {
        setTimeout(() => {
          if (sessionId === activeSessionId) {
            startReplacement(trackId, url, retryCount + 1, albumIndex, explicitTitle, explicitArtist, explicitCover);
          }
        }, 1500);
        return;
      }
      stopReplacement();
    });

    audio.addEventListener("ended", () => {
      if (sessionId !== activeSessionId) return;
      // Встроенный альбом листается своим списком
      if (currentPlayingTrackIndex >= 0) {
        playNextAlbumTrack();
        return;
      }
      // SC/локальная замена: переключаем НАСТОЯЩУЮ очередь Spotify,
      // иначе после замены ничего не играет («отдельный мир»).
      console.log("[AntiCensor PC] replacement ended -> next Spotify track");
      try { Spicetify.Player?.next?.(); } catch (_) {}
      try { Spicetify.Platform?.PlayerAPI?.next?.(); } catch (_) {}
      setTimeout(() => {
        if (sessionId === activeSessionId) stopReplacement();
      }, 500);
    });

    audio.addEventListener("play", () => {
      if (sessionId === activeSessionId) {
        isAntiCensorPlaying = true;
        cleanTracklistRows();
        updatePlayerBarUI();
      }
    });

    audio.addEventListener("pause", () => {
      if (sessionId === activeSessionId) {
        isAntiCensorPlaying = false;
        cleanTracklistRows();
        updatePlayerBarUI();
      }
    });

    audio.src = streamUrl;
    audio.play().then(() => {
      isAntiCensorPlaying = true;
      cleanTracklistRows();
      setupNavButtons();
      updatePlayerBarUI();

      if (progressInterval) clearInterval(progressInterval);
      progressInterval = setInterval(() => {
        if (sessionId === activeSessionId && ourAudio && !ourAudio.paused && !isDraggingProgress) {
          updatePlayerBarUI();
          setupNavButtons();
        }
      }, 200);
    }).catch(err => {
      console.warn("[AntiCensor] Play promise rejected:", err);
    });
  }

  // --- CLICK INTERCEPTOR ---
  function handleTrackRowClick(evt) {
    // 1. Big green album play button
    const bigPlayBtn = evt.target && evt.target.closest && evt.target.closest('button[data-testid="play-button"], button[data-testid="action-bar-button"], .action-bar-button');
    if (bigPlayBtn) {
      const isAlbumPage = window.location.href.includes("1f1OCxkJ43A1qy9qqFNfuX") || document.title.includes("Coll. of $hiT") || document.querySelector('h1')?.textContent?.includes("Coll. of $hiT");
      if (isAlbumPage) {
        evt.preventDefault();
        evt.stopPropagation();
        evt.stopImmediatePropagation();
        if (ourAudio) {
          if (ourAudio.paused) {
            pauseAllSpotifyPlayback();
            ourAudio.play().catch(() => {});
          } else {
            ourAudio.pause();
          }
        } else {
          const tr = BUILTIN_ALBUM_TRACKS[0];
          startReplacement(tr.id, `/audio/${tr.file}`, 0, 0, tr.title);
        }
        return;
      }
    }

    // 2. Tracklist row (NEVER sidebar)
    if (evt.target.closest('aside, nav, [aria-label*="Library"], [aria-label*="Медиатека"]')) return;
    const row = evt.target && evt.target.closest && evt.target.closest('main div[role="row"], .xwwlUJUZLpjPnZByq04Y, [class*="trackListRow"], main div[aria-rowindex]');
    if (!row) return;

    if (evt.target.closest('button[data-testid*="more"], button[data-testid*="context-menu"], button[aria-haspopup="menu"]')) {
      return;
    }

    let rowIndex = -1;
    const ariaRowIndex = row.getAttribute("aria-rowindex");
    if (ariaRowIndex) {
      const parsed = parseInt(ariaRowIndex, 10);
      if (!isNaN(parsed) && parsed >= 2) {
        rowIndex = parsed - 2;
      }
    }

    let title = "";
    const titleCandidates = row.querySelectorAll('.WefHxIjXRkivXjQbBdqC, [data-encore-id="text"], div[dir="auto"], .standalone-ellipsis-one-line, [class*="title"], [class*="trackName"]');
    for (const el of titleCandidates) {
      const txt = (el.textContent || "").trim();
      if (txt.length > 1 && !/^\d+$/.test(txt)) {
        title = txt;
        break;
      }
    }

    let artist = "";
    const artistLinks = row.querySelectorAll('a[href*="/artist/"]');
    if (artistLinks && artistLinks.length > 0) {
      artist = Array.from(artistLinks).map(a => (a.textContent || "").trim()).filter(Boolean).join(", ");
    }

    let coverUrl = "";
    const rowImg = row.querySelector('img[src]');
    if (rowImg && rowImg.src) coverUrl = rowImg.src;

    let uri = row.getAttribute("data-uri");
    let id = null;
    if (uri) {
      id = trackIdFromUri(uri);
    } else {
      const trackLink = row.querySelector('a[href*="/track/"]');
      if (trackLink) {
        const href = trackLink.getAttribute("href") || "";
        const m = href.match(/\/track\/([a-zA-Z0-9]+)/);
        if (m) {
          id = m[1];
          uri = `spotify:track:${id}`;
        }
      }
    }

    const isAlbumPage = window.location.href.includes("1f1OCxkJ43A1qy9qqFNfuX") || document.title.includes("Coll. of $hiT") || document.querySelector('h1')?.textContent?.includes("Coll. of $hiT");
    if (isAlbumPage && rowIndex >= 0 && rowIndex < BUILTIN_ALBUM_TRACKS.length) {
      const tr = BUILTIN_ALBUM_TRACKS[rowIndex];
      id = tr.id;
      uri = tr.uri;
      title = title || tr.title;
      artist = artist || "m1raOnTheBlock";
    }

    const repUrl = getReplacementUrlForInfo({ id, uri, title, artist });
    if (repUrl) {
      evt.preventDefault();
      evt.stopPropagation();
      evt.stopImmediatePropagation();

      if (ourAudio && (currentPlayingTrackId === (id || uri || title) || (isAlbumPage && rowIndex >= 0 && rowIndex === currentPlayingTrackIndex))) {
        if (ourAudio.paused) {
          pauseAllSpotifyPlayback();
          ourAudio.play().catch(() => {});
        } else {
          ourAudio.pause();
        }
        return;
      }

      startReplacement(id || uri || title, repUrl, 0, isAlbumPage ? rowIndex : -1, title, artist, coverUrl);
    }
  }

  async function waitReady() {
    while (!Spicetify?.Player?.addEventListener) {
      await new Promise(r => setTimeout(r, 100));
    }
  }

  function checkAndHandleCurrentSpotifyTrack() {
    const track = Spicetify.Player?.data?.item;
    if (!track) return;
    const uri = track.uri || "";
    const id = trackIdFromUri(uri);
    const title = track.name || "";
    const artist = track.artists ? track.artists.map(a => a.name).join(", ") : "";
    const cover = (track.images && track.images[0] && track.images[0].url) ? track.images[0].url : "";

    const rep = getReplacementUrlForInfo({ uri, id, title, artist });
    if (rep) {
      const targetKey = id || uri || title;
      if (!ourAudio || currentPlayingTrackId !== targetKey) {
        console.log("[AntiCensor PC] Auto-intercepting synced track on songchange:", artist, "-", title);
        startReplacement(targetKey, rep, 0, -1, title, artist, cover);
      }
    } else if (ourAudio) {
      stopReplacement();
    }
  }

  // --- NOW PLAYING -> локальный мост (для Discord RPC) ---
  function pushNowPlayingToBridge() {
    try {
      const item = Spicetify.Player?.data?.item;
      if (!item) return;
      const payload = {
        title: item.name || "",
        artist: (item.artists || []).map(a => a.name).join(", "),
        cover: (item.images && item.images[0] && item.images[0].url) || "",
        url: item.uri || "",
        playing: !!(Spicetify.Player?.isPlaying && Spicetify.Player.isPlaying()),
        position: (Spicetify.Player?.getProgress ? Spicetify.Player.getProgress() : 0) / 1000,
        duration: ((item.duration && item.duration.milliseconds) || 0) / 1000,
      };
      fetch(`${LOCAL_BRIDGE_URL}/api/np`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }).catch(() => {});
    } catch (_) {}
  }

  async function init() {
    installImageFallback();
    await waitReady();

    purgeCorruptedLocalOverrides();
    probeLocalBridge();
    setInterval(probeLocalBridge, 30000);

    syncBidirectionalWithCloud(false, 1);
    setInterval(() => syncBidirectionalWithCloud(false, 1), 20000);

    pushNowPlayingToBridge();
    setInterval(pushNowPlayingToBridge, 5000);

    setupContextMenu();
    setupTopbarButton();

    injectAntiCensorStyles();
    cleanTracklistRows();

    // High frequency cleaner for instant React virtual DOM reaction
    setInterval(cleanTracklistRows, 150);

    const observer = new MutationObserver(() => {
      cleanTracklistRows();
      if (ourAudio) {
        ensurePlayerBarElements();
      }
    });
    observer.observe(document.body, { childList: true, subtree: true });

    // Auto-start synced replacements (Mobile -> PC & PC -> PC) OR stop replacement when normal track plays
    Spicetify.Player.addEventListener("songchange", () => {
      checkAndHandleCurrentSpotifyTrack();
    });

    Spicetify.Player.addEventListener("onplaypause", () => {
      try {
        if (Spicetify.Player?.isPlaying && Spicetify.Player.isPlaying()) {
          checkAndHandleCurrentSpotifyTrack();
        }
      } catch (_) {}
    });

    // Volume slider input
    document.addEventListener("input", (evt) => {
      const isVolSlider = evt.target && evt.target.closest && evt.target.closest('[data-testid="volume-bar"], .volume-bar');
      if (isVolSlider && evt.target.type === "range") {
        const v = parseFloat(evt.target.value);
        if (!isNaN(v)) {
          setUserVolume(v);
        }
      }
    }, true);

    // Play/Pause button in bottom bar
    document.addEventListener("click", (evt) => {
      const playPauseBtn = evt.target && evt.target.closest && evt.target.closest('[data-testid="control-button-playpause"], .player-controls__buttons button:nth-child(3)');
      if (playPauseBtn && ourAudio) {
        evt.preventDefault();
        evt.stopPropagation();
        if (ourAudio.paused) {
          pauseAllSpotifyPlayback();
          ourAudio.play().catch(() => {});
        } else {
          ourAudio.pause();
        }
      }
    }, true);

    // Minimize button click helper (top-right controls area)
    document.addEventListener("click", (evt) => {
      const spacer = evt.target && evt.target.closest && evt.target.closest('.jZZUhUAqjBxjeJnb4GIK');
      if (spacer) {
        const rect = spacer.getBoundingClientRect();
        const clickX = evt.clientX - rect.left;
        // On Windows titlebar, the left third of the 135px spacer is Minimize
        if (clickX >= 0 && clickX <= rect.width / 3) {
          minimizeSpotifyWindow();
        }
      }
    }, true);

    // Keyboard shortcuts: Spacebar (Play/Pause), Ctrl+M (Minimize window)
    window.addEventListener("keydown", (evt) => {
      // Ctrl + M to minimize
      if ((evt.ctrlKey || evt.metaKey) && evt.code === "KeyM") {
        evt.preventDefault();
        minimizeSpotifyWindow();
        return;
      }

      // Space to toggle play/pause
      if (evt.code === "Space" && !["INPUT", "TEXTAREA"].includes(evt.target?.tagName)) {
        if (ourAudio) {
          evt.preventDefault();
          if (ourAudio.paused) {
            pauseAllSpotifyPlayback();
            ourAudio.play().catch(() => {});
          } else {
            ourAudio.pause();
          }
        }
      }
    }, true);

    // Capture click and double-click on rows
    document.addEventListener("click", handleTrackRowClick, true);
    document.addEventListener("dblclick", handleTrackRowClick, true);

    setupNavButtons();
  }

  init();
})();
