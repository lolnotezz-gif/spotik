p = r"C:\Users\a\.gemini\antigravity\scratch\AntiCensor-iOS\tweak\AntiCensor.m"
s = open(p, encoding="utf-8").read()

def rep(old, new, label, count=1):
    global s
    if old not in s:
        print("MISS:", label); raise SystemExit(2)
    s = s.replace(old, new, count)
    print("ok:", label)

# 1) защита от откатов: автосинхронизация только ВПЕРЁД
rep('''                BOOL spuriousZero = (position < 0.5 && ourTime > 30.0);''',
    '''                // Откаты назад запрещены: именно они «перематывали на 2 секунды».
                // Назад двигаем только по явному тапу пользователя (отдельные хуки).
                BOOL spuriousZero = (position < 2.0 && ourTime > 5.0);''',
    "spurious zero widened")

rep('''                if (positionTrusted && !spuriousZero && fabs(position - ourTime) > 0.8) {''',
    '''                if (positionTrusted && !spuriousZero && (position - ourTime) > 1.2) {''',
    "forward only")

# 2) пауза: запоминаем РЕАЛЬНЫЙ rate Spotify (наш собственный отфильтрован выше)
rep('static BOOL g_isUpdatingNowPlaying = NO;',
    '''static BOOL g_isUpdatingNowPlaying = NO;
// последний rate, который прислал ИМЕННО Spotify (для честной паузы)
static double g_lastSpotifyRate = 1.0;
static NSTimeInterval g_lastSpotifyRateTs = 0;
static NSTimeInterval g_spotifyRateZeroSince = 0;''',
    "rate globals")

rep('''            isPlaying = ([info[k] floatValue] > 0.01f);
            hasRate = YES;''',
    '''            isPlaying = ([info[k] floatValue] > 0.01f);
            hasRate = YES;
            g_lastSpotifyRate = isPlaying ? 1.0 : 0.0;
            g_lastSpotifyRateTs = [NSDate timeIntervalSinceReferenceDate];
            if (isPlaying) {
                g_spotifyRateZeroSince = 0;
            } else if (g_spotifyRateZeroSince == 0) {
                g_spotifyRateZeroSince = g_lastSpotifyRateTs;
            }''',
    "capture spotify rate")

# 3) периодическая проверка: rate 0 дольше 0.8с => это пауза пользователя
rep('''static void onPeriodicSyncCheck(NSTimer *timer) {''',
    '''// Честная пауза: Spotify прислал rate=0 и держит его >0.8с — ставим на паузу и нашу замену.
// (Раньше мы реагировали только на этот же сигнал, но без защиты от дребезга,
//  а после 5.6.31 появился сторож, который всё ломал. Сторожа больше нет.)
static void enforceSpotifyPauseState(void) {
    if (!ourAudioPlayer || !isSpotifyCurrentlyPlaying) return;
    NSTimeInterval now = [NSDate timeIntervalSinceReferenceDate];
    if (g_lastSpotifyRate > 0.01) { g_spotifyRateZeroSince = 0; return; }
    if (g_spotifyRateZeroSince == 0) g_spotifyRateZeroSince = now;
    if (now - g_spotifyRateZeroSince < 0.8) return;
    if (ourAudioPlayer.timeControlStatus == AVPlayerTimeControlStatusPlaying) {
        NSLog(@"[AntiCensor] Spotify paused -> pausing replacement");
        isSpotifyCurrentlyPlaying = NO;
        [ourAudioPlayer pause];
        updateNowPlayingCenter();
    }
}

static void onPeriodicSyncCheck(NSTimer *timer) {
    enforceSpotifyPauseState();''',
    "pause enforcement")

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched, len:", len(s))
