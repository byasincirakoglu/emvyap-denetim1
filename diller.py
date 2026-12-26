"""Dil menüsündeki seçenekler: (Google Çeviri kodu, dilin kendi adı)."""

DILLER = [
    ("tr", "Türkçe"), ("en", "English"), ("de", "Deutsch"), ("fr", "Français"),
    ("es", "Español"), ("it", "Italiano"), ("pt", "Português"), ("nl", "Nederlands"),
    ("ru", "Русский"), ("uk", "Українська"), ("ar", "العربية"), ("fa", "فارسی"),
    ("ku", "Kurdî (Kurmancî)"), ("ckb", "کوردی (سۆرانی)"), ("az", "Azərbaycanca"),
    ("zh-CN", "简体中文"), ("zh-TW", "繁體中文"), ("ja", "日本語"), ("ko", "한국어"),
    ("hi", "हिन्दी"), ("ur", "اردو"), ("bn", "বাংলা"), ("pa", "ਪੰਜਾਬੀ"),
    ("gu", "ગુજરાતી"), ("mr", "मराठी"), ("ta", "தமிழ்"), ("te", "తెలుగు"),
    ("kn", "ಕನ್ನಡ"), ("ml", "മലയാളം"), ("ne", "नेपाली"), ("si", "සිංහල"),
    ("id", "Bahasa Indonesia"), ("ms", "Bahasa Melayu"), ("vi", "Tiếng Việt"),
    ("th", "ไทย"), ("tl", "Filipino"), ("km", "ខ្មែរ"), ("lo", "ລາວ"),
    ("my", "မြန်မာ"), ("mn", "Монгол"), ("kk", "Қазақша"), ("ky", "Кыргызча"),
    ("uz", "Oʻzbekcha"), ("tk", "Türkmençe"), ("tt", "Татарча"), ("ug", "ئۇيغۇرچە"),
    ("tg", "Тоҷикӣ"), ("ps", "پښتو"), ("ka", "ქართული"), ("hy", "Հայերեն"),
    ("iw", "עברית"), ("el", "Ελληνικά"), ("bg", "Български"), ("ro", "Română"),
    ("sr", "Српски"), ("hr", "Hrvatski"), ("bs", "Bosanski"), ("sl", "Slovenščina"),
    ("mk", "Македонски"), ("sq", "Shqip"), ("hu", "Magyar"), ("cs", "Čeština"),
    ("sk", "Slovenčina"), ("pl", "Polski"), ("lt", "Lietuvių"), ("lv", "Latviešu"),
    ("et", "Eesti"), ("fi", "Suomi"), ("sv", "Svenska"), ("no", "Norsk"),
    ("da", "Dansk"), ("is", "Íslenska"), ("ga", "Gaeilge"), ("cy", "Cymraeg"),
    ("ca", "Català"), ("eu", "Euskara"), ("gl", "Galego"), ("mt", "Malti"),
    ("be", "Беларуская"), ("sw", "Kiswahili"), ("am", "አማርኛ"), ("so", "Soomaali"),
    ("ha", "Hausa"), ("yo", "Yorùbá"), ("ig", "Igbo"), ("zu", "isiZulu"),
    ("af", "Afrikaans"), ("eo", "Esperanto"), ("la", "Latina"),
]

DIL_KODLARI = {kod for kod, _ad in DILLER}
