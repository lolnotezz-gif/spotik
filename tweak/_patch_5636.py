p = r"C:\Users\a\.gemini\antigravity\scratch\AntiCensor-iOS\tweak\AntiCensor.m"
s = open(p, encoding="utf-8").read()

def rep(old, new, label, count=1):
    global s
    if old not in s:
        print("MISS:", label); raise SystemExit(2)
    s = s.replace(old, new, count)
    print("ok:", label)

# 1) транзиентный rate=0 не должен сбрасывать состояние «играет»
rep('''    if (hasRate) {
        isSpotifyCurrentlyPlaying = isPlaying;
    }
''',
    '''    // ВАЖНО: не переключаем состояние по одиночному rate=0 — это буферизация.
    // «Играет» выставляется выше по rate>0, пауза — по устойчивому нулю.
''',
    "no transient rate flip")

# 2) разовое отслеживание ВНЕШНИХ перемоток (тап по строке в нативном тексте Spotify)
rep('''    if (hasElapsed) {
        if (position >= 0.0) g_realSpotifyElapsed = position;''',
    '''    if (hasElapsed) {
        if (position >= 0.0) g_realSpotifyElapsed = position;

        // ВНЕШНЯЯ ПЕРЕМОТКА: резкий скачок позиции (>2.5с за один тик) — это тап по строке
        // текста в самом Spotify или перетаскивание его ползунка. Обычное воспроизведение
        // двигается на ~0.25с за тик, поэтому цикл «догоняния» тут невозможен.
        if (position >= 0.0 && g_lastRawSpotifyPos >= 0.0) {
            double jump = fabs(position - g_lastRawSpotifyPos);
            if (jump > 2.5 && position > 2.0) {
                if (ourAudioPlayer && ourAudioPlayer.currentItem && !g_isPlayerSeeking) {
                    NSLog(@"[AntiCensor] external seek detected %.1fs -> %.1fs, following", g_lastRawSpotifyPos, position);
                    protectManualSeekTarget(position);
                    safeSeekPlayerToTime(position);
                    if (isSpotifyCurrentlyPlaying && ourAudioPlayer.timeControlStatus != AVPlayerTimeControlStatusPlaying) {
                        [ourAudioPlayer play];
                    }
                    checkAndSyncLyricsOnScreen();
                }
            }
        }
        if (position >= 0.0) g_lastRawSpotifyPos = position;''',
    "follow external seeks once")

# 3) глобал для предыдущей сырой позиции
rep('''static double g_realSpotifyElapsed = 0.0;''',
    '''static double g_realSpotifyElapsed = 0.0;
// предыдущая «сырая» позиция Spotify — чтобы ловить только резкие перемотки
static double g_lastRawSpotifyPos = -1.0;''',
    "raw pos global")

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("external seek follow added, len:", len(s))
