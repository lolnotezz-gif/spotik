p = r"C:\Users\a\.gemini\antigravity\scratch\AntiCensor-iOS\tweak\AntiCensor.m"
s = open(p, encoding="utf-8").read()

def rep(old, new, label, count=1):
    global s
    if old not in s:
        print("MISS:", label); raise SystemExit(2)
    s = s.replace(old, new, count)
    print("ok:", label)

# 1) rate>0 => сразу считаем Spotify играющим (иначе старт трека мог остаться «на паузе»)
rep('''    BOOL didTrackChange = NO;
    if (title && title.length > 0) {''',
    '''    if (hasRate && isPlaying) {
        if (!isSpotifyCurrentlyPlaying) NSLog(@"[AntiCensor] Spotify is playing (rate>0) — resuming");
        isSpotifyCurrentlyPlaying = YES;
        g_rateZeroSince = 0;
    }

    BOOL didTrackChange = NO;
    if (title && title.length > 0) {''',
    "rate>0 means playing")

# 2) стартуем замену с реальной позиции Spotify, а не всегда с нуля
rep('''    // Spotify реально воспроизводит звук: стартуем замену с самого начала (0.0)!
    isMutingSpotify = YES;''',
    '''    // Spotify реально воспроизводит звук: стартуем замену С ТЕКУЩЕЙ ПОЗИЦИИ Spotify,
    // иначе наш плеер начинает с 0 и следующий тик перематывает его вперёд.
    double startPos = (hasElapsed && position > 1.5 && position < 36000.0) ? position : 0.0;
    NSLog(@"[AntiCensor] starting replacement at %.1fs", startPos);
    isMutingSpotify = YES;''',
    "start at spotify position")

rep('''    isSpotifyCurrentlyPlaying = YES;
    startReplacementAudio(trackKey, repUrl, 0.0);
    return;

    // Если трек уже играет''',
    '''    isSpotifyCurrentlyPlaying = YES;
    lastKnownSpotifyPosition = startPos;
    lastSpotifyPositionTimestamp = [NSDate timeIntervalSinceReferenceDate];
    startReplacementAudio(trackKey, repUrl, startPos);
    return;

    // Если трек уже играет''',
    "pass start position")

# 3) не тащим позицию, пока наш плеер стоит на паузе
rep('''            if (!isStartupNoise && !didTrackChange && !justReturnedFromBg) {''',
    '''            BOOL ourPlayerRunning = (ourAudioPlayer.timeControlStatus == AVPlayerTimeControlStatusPlaying)
                                    || (ourAudioPlayer.rate > 0.01f);
            if (!isStartupNoise && !didTrackChange && !justReturnedFromBg && ourPlayerRunning && isSpotifyCurrentlyPlaying) {''',
    "don't seek while paused")

s = s.replace('@"v5.6.32-OTA"', '@"v5.6.33-OTA"').replace("2026112130", "2026112131")
open(p, "w", encoding="utf-8", newline="\n").write(s)
open("version.txt", "w", encoding="utf-8").write("2026112131")
open("_v.txt", "w", encoding="utf-8").write("2026112131")
print("patched + bumped 5.6.33")
