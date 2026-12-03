"""
Каталог категорий, брендов, моделей
"""

CATEGORIES = {
    "phone":   "📱 Телефон",
    "tablet":  "📟 Планшет",
    "laptop":  "💻 Ноутбук",
    "watch":   "⌚ Умные часы",
    "headphones": "🎧 Наушники",
    "other":   "🖥 Другая техника",
}

CATEGORY_ICONS = {
    "phone":      "📱",
    "tablet":     "📟",
    "laptop":     "💻",
    "watch":      "⌚",
    "headphones": "🎧",
    "other":      "🔌",
}

BRANDS = {
    "phone": ["Apple", "Samsung", "Xiaomi", "Huawei", "Honor",
              "Realme", "OPPO", "vivo", "OnePlus", "Nokia",
              "Motorola", "Sony", "Google", "Другой"],
    "tablet": ["Apple", "Samsung", "Xiaomi", "Huawei", "Lenovo",
               "Honor", "Amazon", "Microsoft", "Другой"],
    "laptop": ["Apple", "ASUS", "Lenovo", "HP", "Dell",
               "Acer", "MSI", "Huawei", "Samsung", "Microsoft",
               "LG", "Gigabyte", "Другой"],
    "watch":  ["Apple", "Samsung", "Xiaomi", "Huawei", "Honor",
               "Garmin", "Fitbit", "AMAZFIT", "Другой"],
    "headphones": ["Apple", "Samsung", "Sony", "JBL", "Bose",
                   "Xiaomi", "Sennheiser", "Beats", "Jabra",
                   "Marshall", "Другой"],
    "other":  ["Sony", "LG", "Panasonic", "JBL", "Xiaomi",
               "Samsung", "Philips", "Nintendo", "Microsoft",
               "Canon", "Nikon", "GoPro", "Другой"],
}

MODELS = {
    # ══════════════════════════════════════════
    #  ТЕЛЕФОНЫ
    # ══════════════════════════════════════════

    "Apple_phone": [
        "iPhone 16 Pro Max", "iPhone 16 Pro", "iPhone 16 Plus", "iPhone 16",
        "iPhone 15 Pro Max", "iPhone 15 Pro", "iPhone 15 Plus", "iPhone 15",
        "iPhone 14 Pro Max", "iPhone 14 Pro", "iPhone 14 Plus", "iPhone 14",
        "iPhone 13 Pro Max", "iPhone 13 Pro", "iPhone 13 mini", "iPhone 13",
        "iPhone 12 Pro Max", "iPhone 12 Pro", "iPhone 12 mini", "iPhone 12",
        "iPhone 11 Pro Max", "iPhone 11 Pro", "iPhone 11",
        "iPhone XS Max", "iPhone XS", "iPhone XR", "iPhone X",
        "iPhone SE (3rd gen)", "iPhone SE (2nd gen)",
        "Другая модель",
    ],
    "Samsung_phone": [
        "Galaxy S24 Ultra", "Galaxy S24+", "Galaxy S24",
        "Galaxy S23 Ultra", "Galaxy S23+", "Galaxy S23",
        "Galaxy S22 Ultra", "Galaxy S22+", "Galaxy S22",
        "Galaxy S21 Ultra", "Galaxy S21+", "Galaxy S21",
        "Galaxy S20 Ultra", "Galaxy S20+", "Galaxy S20",
        "Galaxy Z Fold 6", "Galaxy Z Fold 5", "Galaxy Z Fold 4", "Galaxy Z Fold 3",
        "Galaxy Z Flip 6", "Galaxy Z Flip 5", "Galaxy Z Flip 4", "Galaxy Z Flip 3",
        "Galaxy A55 5G", "Galaxy A54 5G", "Galaxy A53 5G",
        "Galaxy A35 5G", "Galaxy A34 5G", "Galaxy A33 5G",
        "Galaxy A25 5G", "Galaxy A24", "Galaxy A23",
        "Galaxy A15 5G", "Galaxy A14 5G", "Galaxy A13",
        "Galaxy M55", "Galaxy M54", "Galaxy M34",
        "Другая модель",
    ],
    "Xiaomi_phone": [
        "Xiaomi 14 Ultra", "Xiaomi 14 Pro", "Xiaomi 14",
        "Xiaomi 13 Ultra", "Xiaomi 13 Pro", "Xiaomi 13",
        "Xiaomi 12 Pro", "Xiaomi 12", "Xiaomi 11 Ultra",
        "Redmi Note 13 Pro+ 5G", "Redmi Note 13 Pro 5G", "Redmi Note 13 Pro",
        "Redmi Note 13 5G", "Redmi Note 13",
        "Redmi Note 12 Pro+ 5G", "Redmi Note 12 Pro", "Redmi Note 12",
        "Redmi Note 11 Pro+", "Redmi Note 11 Pro", "Redmi Note 11",
        "Redmi 13C", "Redmi 12C", "Redmi 12", "Redmi A3",
        "POCO X6 Pro", "POCO X6", "POCO X5 Pro", "POCO X5",
        "POCO F6 Pro", "POCO F6", "POCO F5 Pro", "POCO F5",
        "POCO M6 Pro", "POCO M5s", "POCO C65",
        "Другая модель",
    ],
    "Huawei_phone": [
        "Pura 70 Ultra", "Pura 70 Pro+", "Pura 70 Pro", "Pura 70",
        "P60 Pro", "P60", "P50 Pro", "P50",
        "P40 Pro+", "P40 Pro", "P40",
        "Mate 60 Pro+", "Mate 60 Pro", "Mate 60",
        "Mate 50 Pro", "Mate 50",
        "nova 12 Ultra", "nova 12 Pro", "nova 12",
        "nova 11 Ultra", "nova 11 Pro", "nova 11",
        "Другая модель",
    ],
    "Honor_phone": [
        "Honor Magic6 Pro", "Honor Magic6 Ultimate", "Honor Magic6",
        "Honor Magic5 Pro", "Honor Magic5 Ultimate", "Honor Magic5",
        "Honor 90 Pro", "Honor 90", "Honor 90 Lite",
        "Honor 80 Pro", "Honor 80", "Honor 80 SE",
        "Honor X9b", "Honor X8b", "Honor X7b",
        "Honor X9a", "Honor X8a", "Honor X7a",
        "Другая модель",
    ],
    "Realme_phone": [
        "Realme GT 6 Pro", "Realme GT 6", "Realme GT 5 Pro", "Realme GT 5",
        "Realme 12 Pro+", "Realme 12 Pro", "Realme 12+", "Realme 12",
        "Realme 11 Pro+", "Realme 11 Pro", "Realme 11",
        "Realme C67", "Realme C55", "Realme C53", "Realme C51",
        "Другая модель",
    ],
    "OPPO_phone": [
        "OPPO Find X8 Pro", "OPPO Find X8", "OPPO Find X7 Ultra", "OPPO Find X7",
        "OPPO Find X6 Pro", "OPPO Find X6",
        "OPPO Reno 12 Pro", "OPPO Reno 12F", "OPPO Reno 12",
        "OPPO Reno 11 Pro", "OPPO Reno 11F", "OPPO Reno 11",
        "OPPO A3 Pro", "OPPO A79", "OPPO A78", "OPPO A58",
        "Другая модель",
    ],
    "vivo_phone": [
        "vivo X200 Pro", "vivo X200", "vivo X100 Ultra", "vivo X100 Pro", "vivo X100",
        "vivo V40 Pro", "vivo V40", "vivo V30 Pro", "vivo V30",
        "vivo Y200 Pro", "vivo Y200", "vivo Y100", "vivo Y36",
        "Другая модель",
    ],
    "OnePlus_phone": [
        "OnePlus 13", "OnePlus 12R", "OnePlus 12",
        "OnePlus 11R", "OnePlus 11",
        "OnePlus 10 Pro", "OnePlus 10T",
        "OnePlus Nord 4", "OnePlus Nord CE 4", "OnePlus Nord CE 4 Lite",
        "OnePlus Nord CE 3 Lite", "OnePlus Nord CE 3",
        "Другая модель",
    ],
    "Nokia_phone": [
        "Nokia G42 5G", "Nokia G22", "Nokia G21", "Nokia G11",
        "Nokia C32", "Nokia C22", "Nokia C12",
        "Nokia XR21", "Nokia X30 5G",
        "Другая модель",
    ],
    "Motorola_phone": [
        "Motorola Edge 50 Ultra", "Motorola Edge 50 Pro", "Motorola Edge 50 Fusion",
        "Motorola Edge 40 Neo", "Motorola Edge 40 Pro", "Motorola Edge 40",
        "Moto G85", "Moto G84", "Moto G54", "Moto G34",
        "Motorola Razr 50 Ultra", "Motorola Razr 50", "Motorola Razr 40 Ultra",
        "Другая модель",
    ],
    "Sony_phone": [
        "Xperia 1 VI", "Xperia 1 V", "Xperia 1 IV",
        "Xperia 5 VI", "Xperia 5 V", "Xperia 5 IV",
        "Xperia 10 VI", "Xperia 10 V",
        "Другая модель",
    ],
    "Google_phone": [
        "Pixel 9 Pro XL", "Pixel 9 Pro Fold", "Pixel 9 Pro", "Pixel 9",
        "Pixel 8 Pro", "Pixel 8a", "Pixel 8",
        "Pixel 7 Pro", "Pixel 7a", "Pixel 7",
        "Pixel 6 Pro", "Pixel 6a", "Pixel 6",
        "Другая модель",
    ],
    "Другой_phone": [],

    # ══════════════════════════════════════════
    #  ПЛАНШЕТЫ
    # ══════════════════════════════════════════

    "Apple_tablet": [
        "iPad Pro 13\" M4 (2024)", "iPad Pro 11\" M4 (2024)",
        "iPad Pro 13\" M2 (2022)", "iPad Pro 11\" M2 (2022)",
        "iPad Air 13\" M2 (2024)", "iPad Air 11\" M2 (2024)",
        "iPad Air 5 M1 (2022)",
        "iPad mini 7 (2024)", "iPad mini 6 (2021)",
        "iPad 10th gen (2022)", "iPad 9th gen (2021)",
        "Другая модель",
    ],
    "Samsung_tablet": [
        "Galaxy Tab S9 Ultra", "Galaxy Tab S9+", "Galaxy Tab S9",
        "Galaxy Tab S9 FE+", "Galaxy Tab S9 FE",
        "Galaxy Tab S8 Ultra", "Galaxy Tab S8+", "Galaxy Tab S8",
        "Galaxy Tab S7 FE", "Galaxy Tab S7+", "Galaxy Tab S7",
        "Galaxy Tab A9+", "Galaxy Tab A9",
        "Galaxy Tab A8", "Galaxy Tab A7 Lite",
        "Другая модель",
    ],
    "Xiaomi_tablet": [
        "Xiaomi Pad 6S Pro", "Xiaomi Pad 6 Pro", "Xiaomi Pad 6",
        "Xiaomi Pad 5 Pro 5G", "Xiaomi Pad 5 Pro", "Xiaomi Pad 5",
        "Redmi Pad Pro", "Redmi Pad SE", "Redmi Pad",
        "Другая модель",
    ],
    "Huawei_tablet": [
        "MatePad Pro 13.2", "MatePad Pro 12.2", "MatePad Pro 11",
        "MatePad 11.5 PaperMatte", "MatePad 11.5", "MatePad 11",
        "MatePad SE 11", "MatePad SE 10.4",
        "Другая модель",
    ],
    "Lenovo_tablet": [
        "Tab P12 Pro", "Tab P12", "Tab P11 Pro Gen 2",
        "Tab P11 Gen 2", "Tab M11", "Tab M10 Plus Gen 3",
        "Legion Tab Gen 3", "Legion Y700 Gen 2",
        "Другая модель",
    ],
    "Honor_tablet": [
        "MagicPad 2 13\"", "MagicPad 13", "MagicPad 2",
        "Honor Pad 9", "Honor Pad 8",
        "Другая модель",
    ],
    "Amazon_tablet": [
        "Fire HD 10 (2023)", "Fire HD 10 Plus (2023)",
        "Fire HD 8 (2022)", "Fire HD 8 Plus (2022)",
        "Fire 7 (2022)",
        "Другая модель",
    ],
    "Microsoft_tablet": [
        "Surface Pro 10", "Surface Pro 9", "Surface Pro 8",
        "Surface Go 4", "Surface Go 3",
        "Другая модель",
    ],
    "Другой_tablet": [],

    # ══════════════════════════════════════════
    #  НОУТБУКИ
    # ══════════════════════════════════════════

    "Apple_laptop": [
        "MacBook Pro 16\" M4 Max", "MacBook Pro 16\" M4 Pro",
        "MacBook Pro 14\" M4 Max", "MacBook Pro 14\" M4 Pro", "MacBook Pro 14\" M4",
        "MacBook Pro 16\" M3 Max", "MacBook Pro 16\" M3 Pro",
        "MacBook Pro 14\" M3 Max", "MacBook Pro 14\" M3 Pro", "MacBook Pro 14\" M3",
        "MacBook Pro 16\" M2 Max", "MacBook Pro 16\" M2 Pro",
        "MacBook Pro 14\" M2 Max", "MacBook Pro 14\" M2 Pro",
        "MacBook Air 15\" M3", "MacBook Air 13\" M3",
        "MacBook Air 15\" M2", "MacBook Air 13\" M2",
        "Другая модель",
    ],
    "ASUS_laptop": [
        "ROG Zephyrus G16 (2024)", "ROG Zephyrus G14 (2024)",
        "ROG Zephyrus Duo 16", "ROG Flow X13", "ROG Flow Z13",
        "ROG Strix G18", "ROG Strix G16", "ROG Strix SCAR 18",
        "TUF Gaming A16", "TUF Gaming F15", "TUF Gaming F17",
        "ZenBook 14 OLED", "ZenBook Pro 14 OLED",
        "VivoBook 16X OLED", "VivoBook 15 OLED",
        "ExpertBook B9", "ProArt Studiobook 16",
        "Другая модель",
    ],
    "Lenovo_laptop": [
        "ThinkPad X1 Carbon Gen 12", "ThinkPad X1 Extreme Gen 5",
        "ThinkPad T16 Gen 3", "ThinkPad E16 Gen 2",
        "ThinkPad P16 Gen 2",
        "Legion Pro 9i Gen 9", "Legion Pro 7i Gen 9", "Legion Pro 5i Gen 9",
        "Legion 9i Gen 9", "Legion 7i Gen 9", "Legion 5i Gen 9",
        "Yoga 9i 2-in-1", "Yoga 7i 2-in-1", "Yoga Slim 7i",
        "IdeaPad 5 Pro", "IdeaPad Gaming 3", "IdeaPad Flex 5",
        "Другая модель",
    ],
    "HP_laptop": [
        "Spectre x360 14 (2024)", "Spectre x360 16",
        "ENVY x360 16", "ENVY x360 14",
        "ENVY 17", "ENVY 16",
        "OMEN 17", "OMEN 16", "OMEN Transcend 16",
        "Pavilion Plus 16", "Pavilion 15",
        "EliteBook 840 G11", "EliteBook 865 G10",
        "Другая модель",
    ],
    "Dell_laptop": [
        "XPS 15 (9530)", "XPS 14 (9440)", "XPS 13 (9340)",
        "XPS 15 2-in-1", "XPS 13 Plus",
        "Inspiron 16 Plus", "Inspiron 15 3000", "Inspiron 14",
        "Alienware m18 R2", "Alienware m16 R2", "Alienware x16 R2",
        "Latitude 14 5450", "Latitude 15 5550",
        "Precision 5690", "Precision 5490",
        "Другая модель",
    ],
    "Acer_laptop": [
        "Swift 14 AI", "Swift 16 AI", "Swift X 14",
        "Aspire 5", "Aspire 7", "Aspire 3",
        "Nitro 17", "Nitro 16", "Nitro V 16", "Nitro V 15",
        "Predator Helios 18", "Predator Helios 16", "Predator Triton 16",
        "ConceptD 7 Pro", "TravelMate P6",
        "Другая модель",
    ],
    "MSI_laptop": [
        "Titan GT77 HX", "Raider GE78 HX", "Raider GE68 HX",
        "Stealth 18 AI Studio", "Stealth 16 AI Studio",
        "Vector GP78 HX", "Vector GP68 HX",
        "Prestige 16 AI Evo", "Prestige 14 AI Evo",
        "Cyborg 15 AI", "Thin 15 AI",
        "Creator Z16 HX", "Creator M16",
        "Другая модель",
    ],
    "Huawei_laptop": [
        "MateBook X Pro (2024)", "MateBook X Pro (2023)",
        "MateBook 16s (2023)", "MateBook 14s",
        "MateBook D16 (2024)", "MateBook D16 (2023)",
        "MateBook D14 (2024)", "MateBook D14 (2023)",
        "Другая модель",
    ],
    "Samsung_laptop": [
        "Galaxy Book4 Ultra", "Galaxy Book4 Pro 360", "Galaxy Book4 Pro",
        "Galaxy Book4 360", "Galaxy Book4 Edge", "Galaxy Book4",
        "Galaxy Book3 Ultra", "Galaxy Book3 Pro 360", "Galaxy Book3 Pro",
        "Другая модель",
    ],
    "Microsoft_laptop": [
        "Surface Laptop 7 (Snapdragon X Elite)", "Surface Laptop 7 (Snapdragon X Plus)",
        "Surface Laptop 6", "Surface Laptop Studio 2",
        "Surface Pro 10", "Surface Pro 9",
        "Другая модель",
    ],
    "LG_laptop": [
        "LG gram 17 (2024)", "LG gram 16 (2024)", "LG gram 14 (2024)",
        "LG gram 16 2-in-1", "LG gram 14 2-in-1",
        "LG gram Pro 16", "LG gram Pro 14",
        "Другая модель",
    ],
    "Gigabyte_laptop": [
        "AORUS 17X (2024)", "AORUS 17 (2024)", "AORUS 16X",
        "AORUS 15 (2024)", "AORUS 15X",
        "AERO 16 OLED", "AERO 14 OLED",
        "G6X", "G5 KF", "G5 MF",
        "Другая модель",
    ],
    "Другой_laptop": [],

    # ══════════════════════════════════════════
    #  УМНЫЕ ЧАСЫ
    # ══════════════════════════════════════════

    "Apple_watch": [
        "Apple Watch Ultra 2", "Apple Watch Ultra",
        "Apple Watch Series 10", "Apple Watch Series 9", "Apple Watch Series 8",
        "Apple Watch Series 7", "Apple Watch Series 6",
        "Apple Watch SE 2", "Apple Watch SE",
        "Другая модель",
    ],
    "Samsung_watch": [
        "Galaxy Watch 7", "Galaxy Watch Ultra",
        "Galaxy Watch 6 Classic", "Galaxy Watch 6",
        "Galaxy Watch 5 Pro", "Galaxy Watch 5",
        "Galaxy Watch 4 Classic", "Galaxy Watch 4",
        "Galaxy Watch FE",
        "Другая модель",
    ],
    "Xiaomi_watch": [
        "Xiaomi Watch 2 Pro", "Xiaomi Watch 2",
        "Xiaomi Watch S3", "Xiaomi Watch S2",
        "Redmi Watch 5", "Redmi Watch 4", "Redmi Watch 3 Active",
        "Mi Band 9 Pro", "Mi Band 9", "Mi Band 8 Pro", "Mi Band 8",
        "Другая модель",
    ],
    "Huawei_watch": [
        "WATCH Ultimate Design", "WATCH Ultimate",
        "WATCH GT 4 Pro", "WATCH GT 4",
        "WATCH GT 3 Pro", "WATCH GT 3",
        "WATCH FIT 3", "WATCH FIT 2",
        "WATCH Buds",
        "Другая модель",
    ],
    "Honor_watch": [
        "Honor Watch 4 Pro", "Honor Watch 4",
        "Honor Watch GS Pro", "Honor MagicWatch 2",
        "Honor Band 9", "Honor Band 8",
        "Другая модель",
    ],
    "Garmin_watch": [
        "Garmin Fenix 8", "Garmin Fenix 7 Pro", "Garmin Fenix 7",
        "Garmin Epix Pro Gen 2", "Garmin Epix Gen 2",
        "Garmin Forerunner 965", "Garmin Forerunner 265",
        "Garmin Venu 3", "Garmin Venu 3S",
        "Garmin Instinct 2X Solar", "Garmin Instinct 2 Solar",
        "Другая модель",
    ],
    "Fitbit_watch": [
        "Fitbit Sense 2", "Fitbit Versa 4", "Fitbit Versa 3",
        "Fitbit Charge 6", "Fitbit Charge 5",
        "Fitbit Inspire 3",
        "Другая модель",
    ],
    "AMAZFIT_watch": [
        "Amazfit GTR 4", "Amazfit GTR 3 Pro", "Amazfit GTR 3",
        "Amazfit GTS 4", "Amazfit GTS 3",
        "Amazfit Balance", "Amazfit Active",
        "Amazfit T-Rex Ultra", "Amazfit T-Rex 2",
        "Amazfit Bip 5 Unity", "Amazfit Bip 5",
        "Другая модель",
    ],
    "Другой_watch": [],

    # ══════════════════════════════════════════
    #  НАУШНИКИ
    # ══════════════════════════════════════════

    "Apple_headphones": [
        "AirPods Pro 2 (USB-C)", "AirPods Pro 2 (Lightning)",
        "AirPods 4 (ANC)", "AirPods 4",
        "AirPods 3", "AirPods 2",
        "AirPods Max (USB-C)", "AirPods Max (Lightning)",
        "Другая модель",
    ],
    "Samsung_headphones": [
        "Galaxy Buds3 Pro", "Galaxy Buds3",
        "Galaxy Buds2 Pro", "Galaxy Buds2",
        "Galaxy Buds FE", "Galaxy Buds Live",
        "Другая модель",
    ],
    "Sony_headphones": [
        "WH-1000XM5", "WH-1000XM4",
        "WF-1000XM5", "WF-1000XM4",
        "WH-CH720N", "WH-CH520",
        "LinkBuds S", "LinkBuds Open",
        "Inzone H9", "Inzone H7", "Inzone H5",
        "Другая модель",
    ],
    "JBL_headphones": [
        "JBL Tour Pro 3", "JBL Tour Pro 2",
        "JBL Tour One M2", "JBL Tour One",
        "JBL Live Beam 3", "JBL Live Pro 2",
        "JBL Tune Beam 2", "JBL Tune Beam",
        "JBL Tune 770NC", "JBL Tune 760NC",
        "JBL Quantum 910", "JBL Quantum 810",
        "Другая модель",
    ],
    "Bose_headphones": [
        "Bose QuietComfort Ultra Headphones",
        "Bose QuietComfort Ultra Earbuds",
        "Bose QuietComfort Headphones 45",
        "Bose QuietComfort Earbuds 2",
        "Bose SoundLink Max",
        "Другая модель",
    ],
    "Xiaomi_headphones": [
        "Xiaomi Buds 5 Pro", "Xiaomi Buds 5",
        "Xiaomi Buds 4 Pro", "Xiaomi Buds 4",
        "Redmi Buds 6 Pro", "Redmi Buds 6",
        "Redmi Buds 5 Pro", "Redmi Buds 5",
        "Другая модель",
    ],
    "Sennheiser_headphones": [
        "Momentum 4 Wireless", "Momentum True Wireless 4",
        "Momentum True Wireless 3",
        "ACCENTUM Wireless", "ACCENTUM Plus Wireless",
        "CX True Wireless",
        "Другая модель",
    ],
    "Beats_headphones": [
        "Beats Studio Pro", "Beats Solo 4",
        "Beats Fit Pro", "Beats Studio Buds+", "Beats Studio Buds",
        "Beats Flex",
        "Другая модель",
    ],
    "Jabra_headphones": [
        "Jabra Evolve2 85", "Jabra Evolve2 65",
        "Jabra Elite 10", "Jabra Elite 8 Active",
        "Jabra Elite 4", "Jabra Elite 3",
        "Другая модель",
    ],
    "Marshall_headphones": [
        "Marshall Monitor III ANC", "Marshall Monitor II ANC",
        "Marshall Motif II ANC", "Marshall Motif ANC",
        "Marshall Major V", "Marshall Major IV",
        "Другая модель",
    ],
    "Другой_headphones": [],

    # ══════════════════════════════════════════
    #  ДРУГАЯ ТЕХНИКА
    # ══════════════════════════════════════════

    "Sony_other": [
        "PlayStation 5 Slim (disc)", "PlayStation 5 Slim (digital)",
        "PlayStation 5 (disc)", "PlayStation 5 (digital)",
        "PlayStation 4 Pro", "PlayStation 4 Slim",
        "PlayStation VR2",
        "Другая модель",
    ],
    "Nintendo_other": [
        "Nintendo Switch OLED",
        "Nintendo Switch (rev 2)",
        "Nintendo Switch Lite",
        "Другая модель",
    ],
    "Microsoft_other": [
        "Xbox Series X", "Xbox Series S",
        "Xbox One X", "Xbox One S",
        "Другая модель",
    ],
    "LG_other": [
        "OLED C4", "OLED G4", "OLED B4",
        "OLED C3", "OLED G3",
        "UltraGear 32GS95UE", "UltraGear 27GR95QE",
        "Другая модель",
    ],
    "Samsung_other": [
        "Odyssey Neo G9 (2024)", "Odyssey G9", "Odyssey G7",
        "Smart Monitor M8", "Smart Monitor M7",
        "The Frame 55\"", "The Frame 65\"",
        "Другая модель",
    ],
    "Canon_other": [
        "EOS R5 Mark II", "EOS R5", "EOS R6 Mark II", "EOS R6",
        "EOS R8", "EOS R50", "EOS R100",
        "PowerShot V10",
        "Другая модель",
    ],
    "Nikon_other": [
        "Nikon Z8", "Nikon Z6 III", "Nikon Z6 II",
        "Nikon Zf", "Nikon Zfc",
        "Nikon Z50 II", "Nikon Z30",
        "Другая модель",
    ],
    "GoPro_other": [
        "GoPro HERO13 Black", "GoPro HERO12 Black",
        "GoPro HERO11 Black Mini", "GoPro HERO11 Black",
        "GoPro HERO10 Black",
        "Другая модель",
    ],
    "JBL_other": [
        "JBL Boombox 3 Wi-Fi", "JBL Boombox 3",
        "JBL Xtreme 4", "JBL Charge 6", "JBL Flip 7",
        "JBL Clip 5", "JBL Go 4",
        "Другая модель",
    ],
    "Xiaomi_other": [
        "Xiaomi TV Box S 4K (2nd gen)", "Xiaomi TV Stick 4K",
        "Xiaomi Smart Band 9 Pro",
        "Другая модель",
    ],
    "Panasonic_other": ["Lumix G9M2", "Lumix S5M2X", "Lumix S5M2", "Другая модель"],
    "Philips_other":   ["OLED+959", "OLED+909", "OLED808", "Другая модель"],
    "Другой_other":    [],
}

STORAGE_OPTIONS = ["32 ГБ", "64 ГБ", "128 ГБ", "256 ГБ", "512 ГБ", "1 ТБ", "2 ТБ", "Без памяти"]

CONDITIONS = {
    "perfect": "✨ Отличное",
    "good":    "👍 Хорошее",
    "fair":    "😐 Удовлетворительное",
    "poor":    "👎 Плохое",
    "custom":  "✏️ Описать вручную",
}

CONDITION_LABELS = {
    "perfect": "Отличное",
    "good":    "Хорошее",
    "fair":    "Удовлетворительное",
    "poor":    "Плохое",
}

KIT_ITEMS = ["Коробка", "Зарядка", "Чек", "Полный комплект", "Только устройство", "Другое"]
