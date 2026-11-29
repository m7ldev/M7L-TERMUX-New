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
    ("WIFI AND NETWORK", "Connectivity", "Connectivity & privacy check  |  الاتصال والخصوصية", ["MyLocalIPs", "TCPPing", "MultiHostPing", "NTPTime", "ServiceCheck", "BannerGrab", "NetcatClient", "PortListener", "NetConnections", "ProxyStatus", "TorCheck", "CloudflareTrace", "HTTPFingerprint"]),
    ("WIFI AND NETWORK", "SubnetCalc", "Subnet & CIDR  |  الشبكات الفرعية", ["SubnetCalculator", "CIDRExpander"]),
    ("WIFI AND NETWORK", "WiFiRadio", "Wi-Fi & radio  |  الواي فاي", ["WifiInfo", "WifiScan", "WifiChannelInfo", "dBmConverter", "FreeSpacePathLoss", "LinkBudget", "FresnelZone", "AntennaLength", "BandwidthCalc", "DataUsage"]),
    ("WIFI AND NETWORK", "LANTools", "LAN tools  |  الشبكة المحلية", ["FileShareServer", "LANChat", "WakeOnLAN"]),
    ("WIFI AND NETWORK", "NetReference", "Network reference  |  مراجع الشبكات", ["MACTools", "PortReference", "HTTPStatusCodes", "URLParser"]),
    # ---------------- OSINT
    ("OSINT", "Reports", "One-tap full reports (IP / domain / email)  |  تقارير كاملة", ["IPReport", "DomainReport", "EmailReport"]),
    ("OSINT", "WebOSINT", "Website OSINT  |  تحليل المواقع", ["TechDetect", "WebRecon", "LinkExtractor", "JSEndpoints", "TrackingIDs", "WaybackURLs", "FaviconHash", "DomainDorks"]),
    ("OSINT", "DomainIntel", "Domain intelligence  |  معلومات الدومين", ["WhoisRaw", "RDAPDomain", "DomainAge", "DomainAvailability", "Subdomains", "CertHistory", "WaybackTimeline", "URLScanSearch", "ReverseIPLookup", "ContactExtractor", "TyposquatFinder"]),
    ("OSINT", "SocialProfiles", "Public social profiles  |  الحسابات العامة", ["UsernameHunter", "RedditUser", "SubredditInfo", "RedditSearch", "HackerNewsUser", "HackerNewsSearch", "BlueskyProfile", "MastodonLookup", "TelegramChannel", "KeybaseLookup", "GravatarProfile", "VideoInfo", "ChessPlayer", "LichessUser"]),
    ("OSINT", "GitHubTools", "GitHub & GitLab  |  جيت هب", ["GitHubUser", "GitHubUserRepos", "GitHubRepoInfo", "GitHubSearch", "GitHubOrgInfo", "GitLabUser"]),
    ("OSINT", "ContactOSINT", "Phone & email OSINT  |  الأرقام والإيميلات", ["PhoneLinks", "EmailIntel", "EmailValidator", "EmailHeaderAnalyzer", "PhoneCountryCodes"]),
    ("OSINT", "ImageOSINT", "Photo OSINT (EXIF, GPS, reverse search)  |  تحليل الصور", ["PhotoMetadata", "MetadataRemover", "ReverseImageLinks"]),
    ("OSINT", "ThreatCheck", "Threat & scam check  |  كشف الاحتيال", ["PhishingURLCheck", "HomoglyphDetector", "DNSBLCheck", "TorExitCheck", "DomainBreaches", "LatestBreaches", "HashIdentifier", "PasswordLeakCheck2", "CVELookup", "CVESearch"]),
    ("OSINT", "PackageIntel", "Software packages  |  الحزم البرمجية", ["PyPIPackage", "NPMPackage", "DockerHubImage", "CratesPackage"]),
    ("OSINT", "PlacesCompanies", "Places, companies & news  |  أماكن وشركات وأخبار", ["GeocodeAddress", "ReverseGeocode", "CityInfo", "CompanyLEI", "WikidataSearch", "NewsSearch", "VINDecoder", "ISBNLookup", "SearchEngineLinks"]),
    ("OSINT", "BitcoinLedger", "Bitcoin public ledger  |  البيتكوين", ["BTCAddressLookup", "BTCTransaction"]),
    # ---------------- TOOL DOWNLOAD
    ("TOOL DOWNLOAD", "VideoDownloader", "Video & music downloader (YouTube, TikTok, Instagram, X ... 1000+ sites)  |  تحميل الفيديو والصوت", ["DL-*"]),
    ("TOOL DOWNLOAD", "ImageDownloader", "Pictures & files downloader  |  تحميل الصور والملفات", ["IMG-*", "FILE-Download"]),
    # ---------------- MEDIA
    ("MEDIA", "VideoConverter", "Video converter & editor (all formats)  |  تحويل وتعديل الفيديو", ["V-*"]),
    ("MEDIA", "AudioTools", "Audio & MP3 tools  |  الصوت و MP3", ["A-*"]),
    ("MEDIA", "ImageTools", "Image converter & editor  |  تحويل وتعديل الصور", ["I-*"]),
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
                      "LinkExtractor", "WebsiteTechDetect", "MetadataExtractor", "ReverseImageSearch"],
            "WIFI AND NETWORK": ["HeadersSecurityCheck", "WebsiteStatus"],
            "TOOL DOWNLOAD": ["MediaDownloader", "FileDownloader"], "OTHER": ["VideoConverter", "ImageTool"]}
# tools written but not shown (duplicates of better ones)
DROP = ["HTTPRequestBuilder", "RouterCheck", "PhotoGPS", "UPnPDiscovery"]
