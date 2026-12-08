p = r"C:\Users\a\.gemini\antigravity\scratch\AntiCensor-iOS\tweak\AntiCensor.m"
s = open(p, encoding="utf-8").read()

def rep(old, new, label, count=1):
    global s
    if old not in s:
        print("MISS:", label); raise SystemExit(2)
    s = s.replace(old, new, count)
    print("ok:", label)

# 1) helpers: кэш client_id + соскабливание с сайта
anchor = "#define SC_CLIENT_ID               @\"39AVoiZVrdvJEMFLH8T0c5WGshQaAPRJ\""
assert anchor in s
helpers = anchor + """

#define SC_CID_DEFAULTS_KEY        @"AntiCensor_SCClientId"
#define SC_CID_TS_KEY              @"AntiCensor_SCClientIdTs"

static NSString *g_scClientIdRuntime = nil;

// Актуальный client_id SoundCloud. Статический протухает за пару недель,
// поэтому тянем свежий с сайта и кэшируем на час.
static NSString *currentSoundCloudClientID(void) {
    if (g_scClientIdRuntime.length >= 20) return g_scClientIdRuntime;
    NSUserDefaults *d = [NSUserDefaults standardUserDefaults];
    NSString *cid = [d stringForKey:SC_CID_DEFAULTS_KEY];
    double ts = [d doubleForKey:SC_CID_TS_KEY];
    if (cid.length >= 20 && ts > 0 && ([NSDate timeIntervalSinceReferenceDate] - ts) < 3600.0) {
        g_scClientIdRuntime = cid;
        return cid;
    }
    return SC_CLIENT_ID;
}

static void refreshSoundCloudClientID(void (^completion)(NSString *cid)) {
    NSMutableURLRequest *req = [NSMutableURLRequest requestWithURL:[NSURL URLWithString:@"https://soundcloud.com/"]
                                                       cachePolicy:NSURLRequestReloadIgnoringCacheData
                                                   timeoutInterval:12.0];
    [req setValue:@"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122 Safari/537.36"
        forHTTPHeaderField:@"User-Agent"];
    [[[NSURLSession sharedSession] dataTaskWithRequest:req completionHandler:^(NSData *data, NSURLResponse *resp, NSError *err) {
        NSString *found = nil;
        if (data.length > 0 && !err) {
            NSString *html = [[NSString alloc] initWithData:data encoding:NSUTF8StringEncoding];
            NSRegularExpression *re = [NSRegularExpression regularExpressionWithPattern:@"\\"([A-Za-z0-9]{32})\\"" options:0 error:nil];
            NSArray<NSTextCheckingResult *> *ms = [re matchesInString:html options:0 range:NSMakeRange(0, html.length)];
            for (NSTextCheckingResult *m in ms) {
                NSString *tok = [html substringWithRange:[m rangeAtIndex:1]];
                if (tok.length == 32) { found = tok; break; }
            }
        }
        if (found.length == 32) {
            g_scClientIdRuntime = found;
            NSUserDefaults *d = [NSUserDefaults standardUserDefaults];
            [d setObject:found forKey:SC_CID_DEFAULTS_KEY];
            [d setDouble:[NSDate timeIntervalSinceReferenceDate] forKey:SC_CID_TS_KEY];
            [d synchronize];
            NSLog(@"[AntiCensor] SC client_id refreshed: %@...", [found substringToIndex:6]);
        } else {
            NSLog(@"[AntiCensor] SC client_id refresh failed: %@", err ?: (id)@"no token");
        }
        if (completion) completion(found.length == 32 ? found : currentSoundCloudClientID());
    }] resume];
}
"""
s = s.replace(anchor, helpers, 1)

# 2) в прямом резолве используем живой client_id
rep("""        NSString *endpoint = [NSString stringWithFormat:@"https://api-v2.soundcloud.com/resolve?url=%@&client_id=%@",
                              encClean,
                              SC_CLIENT_ID];""",
    """        NSString *endpoint = [NSString stringWithFormat:@"https://api-v2.soundcloud.com/resolve?url=%@&client_id=%@",
                              encClean,
                              currentSoundCloudClientID()];""",
    "resolve uses live cid")

rep("""                        NSString *fullSApi = [NSString stringWithFormat:@"%@%@client_id=%@", sApi, sep, SC_CLIENT_ID];""",
    """                        NSString *fullSApi = [NSString stringWithFormat:@"%@%@client_id=%@", sApi, sep, currentSoundCloudClientID()];""",
    "stream api uses live cid")

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("client id scraping added, len:", len(s))
