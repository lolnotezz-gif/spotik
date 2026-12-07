p = r"C:\Users\a\.gemini\antigravity\scratch\AntiCensor-iOS\tweak\AntiCensor.m"
s = open(p, encoding="utf-8").read()

start_marker = "            BOOL ourPlayerRunning = (ourAudioPlayer.timeControlStatus == AVPlayerTimeControlStatusPlaying)"
end_marker = "    if (hasRate) {"
i = s.index(start_marker)
j = s.index(end_marker, i)

replacement = '''            // АВТОСИНХРОНИЗАЦИЯ ПОЗИЦИИ УДАЛЕНА НАСОВСЕМ.
            // Именно она дёргала трек: пока наш плеер стоял, позиция Spotify уезжала
            // вперёд, и каждые ~2 секунды выполнялся seek — «перематывает на стопе».
            // Позицию теперь задаёт только наш плеер; пользовательские перемотки
            // (тап по строке текста, ползунок) обрабатываются отдельными хуками.
            if (isElapsedPositionTrusted(position)) {
                lastKnownSpotifyPosition = position;
                lastSpotifyPositionTimestamp = [NSDate timeIntervalSinceReferenceDate];
            }
        }
    }

'''
s = s[:i] + replacement + s[j:]

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("auto-seek block removed; len:", len(s))
