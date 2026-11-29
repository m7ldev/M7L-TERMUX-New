# Every suite = ONE main.py with a numbered menu of related tools.
# (category, folder, title, [tool names or "prefix*"])
SUITES = [
    # ---------------- NETWORK
    ("WIFI AND NETWORK", "NetworkScanner", "Network scanner (your Wi-Fi)  |  فحص الشبكة", ["LANDevices", "PortScanner", "UPnPDevices", "MDNSServices", "RouterFinder", "LANWebFinder", "Traceroute", "MTUFinder", "PTRSweep"]),
    ("WIFI AND NETWORK", "NmapScanner", "Nmap scanner (your own network)  |  فحص nmap", ["Nmap*"]),
    ("WIFI AND NETWORK", "SpeedQuality", "Internet speed & quality  |  سرعة وجودة الإنترنت", ["CloudflareSpeed", "SpeedDownload", "SpeedUpload", "LatencyJitter", "DNSLeakTest", "BandwidthMonitor"]),
    ("WIFI AND NETWORK", "IPTools", "IP tools  |  أدوات الـ IP", ["PublicIP", "IPInfoLookup", "IPWhoIs", "IPClassifier", "IPConverter", "IPv6Tools", "ReverseDNSLookup", "RDAPIP", "InternetDBScan", "AbuseContact", "IPRangeInfo"]),
    ("WIFI AND NETWORK", "ASNRouting", "ASN & routing  |  الشبكات والتوجيه", ["ASNLookup", "ASPrefixes", "IPRouting", "DomainToNetwork"]),
    ("WIFI AND NETWORK", "DNSTools", "DNS tools  |  أدوات DNS", ["DoHLookup", "DNSPropagation", "EmailDNSCheck", "DNSSECCheck", "DNSBenchmark"]),
    ("WIFI AND NETWORK", "WebsiteAudit", "Website & TLS audit  |  فحص المواقع", ["WebsiteStatus", "HTTPRequest", "HTTPHeaders", "SecurityHeaders", "SSLCertInfo", "TLSVersions", "CertExpiryBatch", "HSTSPreload", "RedirectTracer", "HTTPTiming", "HTTPMethodsCheck", "CookieInspector", "CORSCheck", "CDNDetect", "RobotsTxt", "SitemapReader", "SecurityTxt", "SEOAudit", "BrokenLinkChecker", "PageWeight", "UptimeMonitor"]),
    ("WIFI AND NETWORK", "Connectivity", "Connectivity & privacy check  |  الاتصال والخصوصية", ["MyLocalIPs", "TCPPing", "MultiHostPing", "NTPTime", "ServiceCheck", "BannerGrab", "NetcatClient", "PortListener", "NetConnections", "TorCheck", "CloudflareTrace", "HTTPFingerprint"]),
    ("WIFI AND NETWORK", "SubnetCalc", "Subnet & CIDR  |  الشبكات الفرعية", ["SubnetCalculator", "CIDRExpander"]),
    ("WIFI AND NETWORK", "WiFiRadio", "Wi-Fi & radio  |  الواي فاي", ["WifiInfo", "WifiScan", "WifiChannelInfo", "dBmConverter", "FreeSpacePathLoss", "LinkBudget", "FresnelZone", "AntennaLength", "BandwidthCalc", "DataUsage"]),
    ("WIFI AND NETWORK", "LANTools", "LAN tools  |  الشبكة المحلية", ["FileShareServer", "LANChat", "WakeOnLAN"]),
    ("WIFI AND NETWORK", "NetReference", "Network reference  |  مراجع الشبكات", ["MACTools", "PortReference", "HTTPStatusCodes", "URLParser"]),
    # ---------------- OSINT
    ("OSINT", "Reports", "One-tap full reports (IP / domain / email)  |  تقارير كاملة", ["IPReport", "DomainReport", "EmailReport"]),
    ("OSINT", "WebOSINT", "Website OSINT  |  تحليل المواقع", ["TechDetect", "WebRecon", "SiteCrawlerContacts", "LinkExtractor", "JSEndpoints", "TrackingIDs", "WaybackURLs", "CommonCrawlURLs", "FaviconHash", "DomainDorks", "orig:DorkBuilder"]),
    ("OSINT", "DomainIntel", "Domain intelligence  |  معلومات الدومين", ["WhoisRaw", "RDAPDomain", "DomainAge", "DomainAvailability", "Subdomains", "CertHistory", "WaybackTimeline", "URLScanSearch", "ReverseIPLookup", "ContactExtractor", "TyposquatFinder", "SubdomainBrute"]),
    ("OSINT", "SocialProfiles", "Public social profiles  |  الحسابات العامة", ["UsernameHunter", "orig:UsernameSearch", "RedditUser", "SubredditInfo", "RedditSearch", "HackerNewsUser", "HackerNewsSearch", "BlueskyProfile", "MastodonLookup", "TelegramChannel", "KeybaseLookup", "GravatarProfile", "DevToUser", "VideoInfo"]),
    ("OSINT", "GamingProfiles", "Gaming profiles  |  حسابات الألعاب", ["SteamProfile", "RobloxUser", "MinecraftPlayer", "ChessPlayer", "LichessUser", "DuolingoUser"]),
    ("OSINT", "PeopleSearch", "People, researchers & archives  |  البحث عن الأشخاص", ["WikiSummary", "WikiSummaryAR", "ORCIDSearch", "ArchiveSearch", "EmailPermutator"]),
    ("OSINT", "IPIntel", "IP intelligence (location, VPN, proxy)  |  تحليل الـ IP", ["IPGeoCompare", "IPProxyDetect"]),
    ("OSINT", "GitHubTools", "GitHub & GitLab  |  جيت هب", ["GitHubUser", "GitHubUserRepos", "GitHubRepoInfo", "GitHubSearch", "GitHubOrgInfo", "GitHubEmails", "GitHubKeys", "GitLabUser", "CodebergUser"]),
    ("OSINT", "ContactOSINT", "Phone & email OSINT  |  الأرقام والإيميلات", ["orig:PhoneInfo", "PhoneLinks", "PhoneCountryCodes", "orig:EmailCheck", "EmailIntel", "EmailBreach", "EmailValidator", "EmailHeaderAnalyzer"]),
    ("OSINT", "ImageOSINT", "Photo & document OSINT (EXIF, GPS, authors)  |  تحليل الصور والملفات", ["PhotoMetadata", "DocMetadata", "MetadataRemover", "ReverseImageLinks"]),
    ("OSINT", "ThreatCheck", "Threat & scam check  |  كشف الاحتيال", ["PhishingURLCheck", "HomoglyphDetector", "DNSBLCheck", "TorExitCheck", "DomainBreaches", "LatestBreaches", "HashIdentifier", "HashLookup", "PasswordLeakCheck2", "orig:URLExpander", "CVELookup", "CVESearch"]),
    ("OSINT", "PackageIntel", "Software packages  |  الحزم البرمجية", ["PyPIPackage", "NPMPackage", "DockerHubImage", "CratesPackage"]),
    ("OSINT", "PlacesCompanies", "Places, companies & news  |  أماكن وشركات وأخبار", ["GeocodeAddress", "ReverseGeocode", "CityInfo", "CompanyLEI", "WikidataSearch", "NewsSearch", "VINDecoder", "ISBNLookup", "SearchEngineLinks"]),
    ("OSINT", "BitcoinLedger", "Crypto wallets & Bitcoin ledger  |  المحافظ الرقمية", ["CryptoAddressDetect", "BTCAddressLookup", "BTCTransaction"]),
    # ---------------- TOOL DOWNLOAD
    ("TOOL DOWNLOAD", "VideoDownloader", "Video & music downloader (YouTube, TikTok, Instagram, X ... 1000+ sites)  |  تحميل الفيديو والصوت", ["DL-*"]),
    ("TOOL DOWNLOAD", "ImageDownloader", "Pictures & files downloader  |  تحميل الصور والملفات", ["IMG-*", "FILE-Download"]),
    # ---------------- MEDIA
    ("MEDIA", "VideoConverter", "Video converter: formats, size & shape  |  تحويل الفيديو والأبعاد", ["V-Convert", "V-Mp4Mkv", "V-BatchConvert", "V-Codec", "V-AspectRatio", "V-ReelsYouTube",
     "V-Resize", "V-Upscale", "V-Crop", "V-Compress", "V-CompressToSize", "V-FPS", "V-Info"]),
    ("MEDIA", "VideoEditor", "Video editor & effects  |  تعديل الفيديو والمؤثرات", ["V-Trim", "V-Split", "V-Merge", "V-Speed", "V-Rotate", "V-Reverse", "V-Loop", "V-Fade", "V-Filters",
     "V-Text", "V-Watermark", "V-Subtitles", "V-Stack", "V-PiP", "V-GreenScreen", "V-ToGIF", "V-Frames", "V-Slideshow", "V-ContactSheet", "V-Cover"]),
    ("MEDIA", "VideoSound", "Video sound: remove voice, keep music, volume  |  صوت الفيديو", ["V-RemoveVoice", "V-Mute", "V-AddAudio", "V-CleanAudio", "V-Volume", "V-ExtractAudio", "A-VideoToMP3"]),
    ("MEDIA", "AudioTools", "Audio & MP3 tools (all formats)  |  الصوت و MP3", ["A-Convert", "A-BatchMP3", "A-VocalRemover", "A-Trim", "A-Ringtone", "A-Fade", "A-Volume", "A-Normalize",
     "A-Equalizer", "A-Effects", "A-Quality", "A-Merge", "A-SplitParts", "A-Tags", "A-Waveform", "A-ToVideo", "A-Record"]),
    ("MEDIA", "ImageTools", "Image converter & sizes (all formats)  |  تحويل الصور والمقاسات", ["I-ConvertAll", "I-Batch", "I-SocialSizes", "I-AspectRatio", "I-ExactSize", "I-Resize",
     "I-CompressKB", "I-Upscale", "I-StripMetadata", "I-ToGIF"]),
    ("MEDIA", "PhotoEditor", "Photo editor: remove background, filters, text  |  محرر الصور وإزالة الخلفية", ["IE-RemoveBG", "I-Edit", "IE-Filters", "IE-Text", "IE-Circle", "IE-Collage",
     "IE-GridSplit", "IE-ToPDF", "IE-Palette", "IE-Icon"]),
    # ---------------- OTHER
    ("OTHER", "TextTools", "Text tools  |  أدوات النصوص", ["TextStats", "WordFrequency", "CaseConverter", "SlugGenerator", "LoremIpsum", "LineTools", "FindReplace", "FileDiff", "RegexTester", "MorseCode", "BigText"]),
    ("OTHER", "DataFormats", "Data formats  |  JSON / CSV / HTML", ["JSONFormatter", "JSONtoCSV", "CSVViewer", "HTMLtoText", "MarkdownToHTML", "Base64Tool", "ColorConverter"]),
    ("OTHER", "SecurityTools", "Security & passwords  |  الأمان وكلمات السر", ["PasswordStrength", "PassphraseGenerator", "TOTPGenerator", "TextHasher", "HMACGenerator", "UUIDGenerator", "JWTDecoder", "ClassicCiphers"]),
    ("OTHER", "FileManager", "File manager tools  |  إدارة الملفات", ["FileFinder", "LargeFileFinder", "DuplicateFinder", "DiskUsage", "FolderTree", "BulkRename", "ZipTool", "FileSplitter", "FileTypeDetector", "FileEncryptor", "SecureDelete", "FileChecksumVerify"]),
    ("OTHER", "PhoneTools", "Phone tools (Termux:API)  |  أدوات الجوال", ["BatteryStatus", "DeviceLocation", "ClipboardView", "TelephonyInfo", "SensorList", "AudioInfo", "TextToSpeech", "Flashlight", "PhoneNotify"]),
    ("OTHER", "OnlineUtils", "Online utilities  |  أدوات أونلاين", ["Translator", "URLShortener", "PasteShare", "QRCodeOnline"]),
    # ---------------- TOOLS OTHER
    ("TOOLS OTHER", "IslamicTools", "Islamic tools  |  أدوات إسلامية", ["PrayerTimes", "QiblaDirection", "QuranAyah", "HijriConverter", "ZakatCalculator", "TasbihCounter"]),
    ("TOOLS OTHER", "TimeWeather", "Time, dates & weather  |  الوقت والتاريخ والطقس", ["WeatherASCII", "WorldClock", "UnixTimeConverter", "DateCalculator", "AgeCalculator", "MoonPhase", "PublicHolidays", "Stopwatch", "CountdownTimer", "SleepCalculator"]),
    ("TOOLS OTHER", "MoneyCalculators", "Money & everyday calculators  |  حاسبات مالية ويومية", ["LoanCalculator", "CompoundInterest", "SavingsGoal", "TipSplitter", "DiscountCalc", "SalaryConverter", "ProfitMargin", "GPACalculator", "CookingConverter", "ExchangeRates", "CryptoPrices", "FearGreedIndex"]),
    ("TOOLS OTHER", "Productivity", "Notes, to-do & expenses  |  الإنتاجية", ["NotesApp", "TodoList", "ExpenseTracker", "HabitTracker"]),
    ("TOOLS OTHER", "Games", "Games  |  ألعاب", ["SnakeGame", "Game2048", "TicTacToe", "TriviaQuiz", "TypingTest", "MathPractice", "NumberGuess", "DiceCoin"]),
    ("TOOLS OTHER", "FunDaily", "Quotes, jokes & facts  |  منوعات", ["RandomQuote", "RandomJoke", "RandomFact", "AdviceSlip"]),
    ("TOOLS OTHER", "Validators", "Validators & parsers  |  أدوات التحقق", ["IBANValidator", "LuhnChecker", "UserAgentParser"]),
]

# older single tools now covered by a suite (removed from the categories)
REPLACED = {"OSINT": ["GitHubUserInfo", "IPLookup", "DNSLookup", "WhoisLookup", "DomainInfo", "WaybackLookup", "SSLCertInfo", "SubdomainFinder",
                      "LinkExtractor", "WebsiteTechDetect", "MetadataExtractor", "ReverseImageSearch",
                      "UsernameSearch", "PhoneInfo", "EmailCheck", "URLExpander", "PasswordLeakCheck", "MACLookup", "DorkBuilder"],
            "WIFI AND NETWORK": ["HeadersSecurityCheck", "WebsiteStatus"],
            "TOOL DOWNLOAD": ["MediaDownloader", "FileDownloader"], "OTHER": ["VideoConverter", "ImageTool"]}
# tools written but not shown (duplicates of better ones)
DROP = ["I-Convert", "ProxyStatus", "HTTPRequestBuilder", "RouterCheck", "PhotoGPS", "UPnPDiscovery"]
