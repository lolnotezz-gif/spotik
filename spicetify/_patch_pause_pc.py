p = r"C:\Users\a\.gemini\antigravity\scratch\AntiCensor-iOS\spicetify\AntiCensor.js"
s = open(p, encoding="utf-8").read()

def rep(old, new, label, count=1):
    global s
    if old not in s:
        print("MISS:", label); raise SystemExit(2)
    s = s.replace(old, new, count)
    print("ok:", label)

# 1) убираем постоянные seek'и Spotify — из-за них UI дёргался «на 2 секунды» даже на паузе
rep('''    if (now - lastLyricsSync > 2000) {
      lastLyricsSync = now;
      const ours = Math.floor((ourAudio.currentTime || 0) * 1000);
      let theirs = -1;
      try { theirs = Spicetify.Player?.getProgress ? Spicetify.Player.getProgress() : -1; } catch (_) {}
      if (ours > 0 && (theirs < 0 || Math.abs(theirs - ours) > 1500)) spotifySeek(ours);
    }''',
    '''    // Spotify больше не двигаем: любые seek'и на паузе заставляли его дёргаться
    // («откатывает на 2 секунды»). Позиция Spotify нужна только для тапа по тексту
    // (обрабатывается выше, только вперёд).''',
    "remove spotify seek loop")

# 2) пауза: слушаем состояние плеера Spotify, а не только клик по кнопке
rep('''    Spicetify.Player.addEventListener("onplaypause", () => {
      try {
        if (Spicetify.Player?.isPlaying && Spicetify.Player.isPlaying()) {
          checkAndHandleCurrentSpotifyTrack();
        }
      } catch (_) {}
    });''',
    '''    Spicetify.Player.addEventListener("onplaypause", () => {
      let spotifyPlaying = false;
      try { spotifyPlaying = !!(Spicetify.Player?.isPlaying && Spicetify.Player.isPlaying()); } catch (_) {}

      if (!ourAudio) {
        if (spotifyPlaying) checkAndHandleCurrentSpotifyTrack();
        return;
      }

      if (!spotifyPlaying) {
        // Это МЫ только что поставили Spotify на паузу — наш звук не трогаем.
        if (spotifyPausedByUs) return;
        // Пользователь сам поставил паузу в Spotify -> пауза и у замены.
        if (!ourAudio.paused) {
          ourAudio.pause();
          console.log("[AntiCensor PC] pause mirrored from Spotify");
        }
        isAntiCensorPlaying = false;
        return;
      }

      // Spotify «разбудили» (тап по тексту, кнопка в плеере): играть должна замена.
      if (ourAudio.paused) {
        ourAudio.play().catch(() => {});
      }
      pauseAllSpotifyPlayback();
    });''',
    "mirror spotify pause")

# 3) клик по кнопке play/pause: расширяем селекторы под новые версии Spotify
rep('''      const playPauseBtn = evt.target && evt.target.closest && evt.target.closest('[data-testid="control-button-playpause"], .player-controls__buttons button:nth-child(3)');''',
    '''      const playPauseBtn = evt.target && evt.target.closest && evt.target.closest(
        '[data-testid="control-button-playpause"], [data-testid="play-pause-button"], ' +
        'button[aria-label*="Пауза"], button[aria-label*="Pause"], button[aria-label*="Воспроизвести"], ' +
        'button[aria-label*="Play"], .player-controls__buttons button:nth-child(3)'
      );''',
    "broader playpause selector")

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched:", len(s))
