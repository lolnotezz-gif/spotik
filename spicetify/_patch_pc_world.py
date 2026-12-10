p = r"C:\Users\a\.gemini\antigravity\scratch\AntiCensor-iOS\spicetify\AntiCensor.js"
s = open(p, encoding="utf-8").read()

def rep(old, new, label, count=1):
    global s
    if old not in s:
        print("MISS:", label); raise SystemExit(2)
    s = s.replace(old, new, count)
    print("ok:", label)

# 1) запоминаем, что Spotify поставлен на паузу ИМЕННО нами
rep('''  function pauseAllSpotifyPlayback() {
    try { Spicetify.Player?.pause(); } catch (_) {}
    try { Spicetify.Platform?.PlayerAPI?.pause(); } catch (_) {}
    try { Spicetify.PlaybackControl?.pause(); } catch (_) {}
  }''',
    '''  // флаг: Spotify стоит на паузе потому, что мы включили замену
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
  }''',
    "pause flag + resume helper")

# 2) stopReplacement всегда возвращает Spotify
rep('''    cleanTracklistRows();
    hideCustomPlayerUI();
    updatePlayPauseButtonIcons(false);
  }''',
    '''    cleanTracklistRows();
    hideCustomPlayerUI();
    updatePlayPauseButtonIcons(false);
    // Раньше Spotify оставался на паузе, и следующие треки «не играли».
    resumeSpotifyIfWePausedIt();
  }''',
    "resume on stop")

# 3) конец замены: двигаем реальную очередь Spotify, а не только встроенный альбом
rep('''    audio.addEventListener("ended", () => {
      if (sessionId === activeSessionId) {
        playNextAlbumTrack();
      }
    });''',
    '''    audio.addEventListener("ended", () => {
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
    });''',
    "ended advances queue")

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched:", len(s))
