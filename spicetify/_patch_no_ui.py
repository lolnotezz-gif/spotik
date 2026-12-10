p = r"C:\Users\a\.gemini\antigravity\scratch\AntiCensor-iOS\spicetify\AntiCensor.js"
s = open(p, encoding="utf-8").read()

def rep(old, new, label, count=1):
    global s
    if old not in s:
        print("MISS:", label); raise SystemExit(2)
    s = s.replace(old, new, count)
    print("ok:", label)

# 1) больше никакого своего плеера/сердечек — только родной интерфейс Spotify
rep('''  function ensurePlayerBarElements() {
    const { bar, left, center } = getNowPlayingBarContainers();
    if (!bar) return;

    const hasOurAudio = !!ourAudio;''',
    '''  function ensurePlayerBarElements() {
    // Как на мобилке: интерфейс Spotify не трогаем вообще.
    // Свой player bar (обложка/название/сердечко/скраббер) больше не рисуем.
    return;

    const { bar, left, center } = getNowPlayingBarContainers();
    if (!bar) return;

    const hasOurAudio = !!ourAudio;''',
    "disable custom player bar")

# 2) Spotify не должен играть одновременно с заменой + тап по тексту двигает нашу замену
rep('''  function syncSpotifyToOurAudio() {
    if (!isAntiCensorPlaying || !ourAudio) return;
    const now = Date.now();''',
    '''  let lastSpotifyProg = -1;

  function syncSpotifyToOurAudio() {
    if (!isAntiCensorPlaying || !ourAudio) return;
    const now = Date.now();

    // 3) Spotify не должен звучать вместе с заменой.
    // Тап по строке текста в Spotify «будит» его плеер — сразу глушим обратно.
    try {
      if (ourAudio && !ourAudio.paused && Spicetify.Player?.isPlaying?.()) {
        pauseAllSpotifyPlayback();
      }
    } catch (_) {}

    // 4) Внешняя перемотка (тап по строке текста) -> двигаем нашу замену.
    // Только ВПЕРЁД: откат назад — это почти всегда ложный «ноль» Spotify.
    try {
      const prog = Spicetify.Player?.getProgress ? (Spicetify.Player.getProgress() / 1000) : -1;
      if (prog >= 0 && lastSpotifyProg >= 0 && ourAudio) {
        if (prog - lastSpotifyProg > 2.5 && prog > (ourAudio.currentTime || 0) + 2.5) {
          console.log("[AntiCensor PC] external seek ->", prog.toFixed(1));
          ourAudio.currentTime = prog;
        }
      }
      lastSpotifyProg = prog;
    } catch (_) {}''',
    "pause guard + external seek follow")

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched:", len(s))
