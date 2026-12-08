"""
RSS Feed 角色分配配置
按角色分類 RSS Feed，確保內容來源多樣性
"""
from typing import Dict, List, Tuple
from app.models.topic import Category


# ========== Fashion 角色分配（§5：3 時尚 + 3 美妝；舊角鍵保留不刪）==========
FASHION_ROLES: Dict[str, List[Tuple[str, str, float]]] = {
    # —— Select shop active（yaml／DEFAULT 日額只排此六角）——
    "fashion_euus": [
        ("Vogue", "https://www.vogue.com/feed/rss", 1.0),
        ("Elle", "https://www.elle.com/rss/all.xml", 0.95),
        ("Hypebeast", "https://hypebeast.com/feed", 0.85),
        ("Highsnobiety", "https://www.highsnobiety.com/feeds/rss", 0.8),
        # greylist／partial_paywall：降權備援，入選仍靠 publish_gate
        ("Business of Fashion", "https://www.businessoffashion.com/arc/outboundfeeds/rss/?outputType=xml", 0.55),
        ("WWD", "https://wwd.com/feed/", 0.5),
    ],
    "fashion_kr": [
        ("Soompi", "https://www.soompi.com/feed", 1.0),
        ("SCMP Style", "https://www.scmp.com/rss/91/feed/", 0.9),
        ("Variety", "https://variety.com/feed/", 0.85),
    ],
    "fashion_jpth": [
        ("Popbee", "https://popbee.com/feed", 0.95),
        ("Natalie", "https://natalie.mu/music/feed/news", 0.85),
        # 泰英：Bangkok Post RSS 本環境 451 → 用 Coconuts Bangkok
        ("Coconuts Bangkok", "https://coconuts.co/bangkok/feed/", 0.8),
    ],
    "beauty_euus": [
        ("Allure", "https://www.allure.com/feed/rss", 1.0),
        ("Glossy", "https://www.glossy.co/feed/", 0.9),
        ("Who What Wear", "https://www.whowhatwear.com/feeds.xml", 0.8),
        ("Refinery29", "https://www.refinery29.com/rss.xml", 0.75),
    ],
    "beauty_kr": [
        ("Soompi", "https://www.soompi.com/feed", 0.95),
        ("Allkpop", "https://www.allkpop.com/rss", 0.85),
        ("SCMP Style", "https://www.scmp.com/rss/91/feed/", 0.8),
    ],
    "beauty_asia": [
        ("Popbee", "https://popbee.com/feed", 0.9),
        ("BEAUTY美人圈", "https://www.beauty321.com/feed", 0.85),
        ("Coconuts Bangkok", "https://coconuts.co/bangkok/feed/", 0.75),
    ],
    # —— 舊角鍵（相容／回退；不進 DEFAULT 日額）——
    "authority": [
        ("Vogue", "https://www.vogue.com/feed/rss", 1.0),
        ("Elle", "https://www.elle.com/rss/all.xml", 0.95),
    ],
    "streetwear": [
        ("Hypebeast", "https://hypebeast.com/feed", 0.9),
        ("Highsnobiety", "https://www.highsnobiety.com/feeds/rss", 0.85),
    ],
    "asian": [
        ("Popbee", "https://popbee.com/feed", 0.8),
        ("SCMP Style", "https://www.scmp.com/rss/91/feed/", 0.75),
    ],
    "industry": [
        ("Business of Fashion", "https://www.businessoffashion.com/arc/outboundfeeds/rss/?outputType=xml", 0.9),
        ("WWD", "https://wwd.com/feed/", 0.85),
    ],
    "practical": [
        ("Who What Wear", "https://www.whowhatwear.com/feeds.xml", 0.8),
        ("Fashionista", "https://fashionista.com/.rss/excerpt/", 0.75),
        ("Refinery29", "https://www.refinery29.com/rss.xml", 0.7),
    ],
    "beauty": [
        ("Who What Wear", "https://www.whowhatwear.com/feeds.xml", 0.85),
        ("Refinery29", "https://www.refinery29.com/rss.xml", 0.8),
    ],
}

# ========== Food 角色分配 ==========
FOOD_ROLES: Dict[str, List[Tuple[str, str, float]]] = {
    "mainstream": [
        ("Eater", "https://www.eater.com/rss/index.xml", 1.0),
        ("Bon Appétit", "https://www.bonappetit.com/feed/rss", 0.95),
    ],
    "professional": [
        ("Epicurious", "https://www.epicurious.com/feed/rss", 0.9),
        ("The Kitchn", "https://www.thekitchn.com/main.rss", 0.85),
    ],
    "cultural": [
        ("BBC Good Food", "https://www.bbcgoodfood.com/feed", 0.85),
        ("Simply Recipes", "https://feeds.feedburner.com/simplyrecipes", 0.8),
    ],
    "healthy": [
        ("Eat This Not That", "https://www.eatthis.com/feed/", 0.8),
    ],
    "casual": [
        ("The Takeout", "https://www.thetakeout.com/feed/", 0.75),
        ("Mashed", "https://www.mashed.com/feed/", 0.7),
    ],
    "midlife": [
        ("Eat This Not That", "https://www.eatthis.com/feed/", 0.85),
        ("BBC Good Food", "https://www.bbcgoodfood.com/feed", 0.8),
    ],
}

# ========== Trend 角色分配 ==========
TREND_ROLES: Dict[str, List[Tuple[str, str, float]]] = {
    "tech": [
        ("TechCrunch", "https://techcrunch.com/feed/", 1.0),
        ("The Verge", "https://www.theverge.com/rss/index.xml", 0.95),
    ],
    "science": [
        ("Ars Technica", "https://arstechnica.com/feed/", 0.9),
        ("IEEE Spectrum", "https://spectrum.ieee.org/feeds/feed.rss", 0.85),
    ],
    "culture": [
        ("Vox", "https://www.vox.com/rss/index.xml", 0.9),
        ("Rest of World", "https://restofworld.org/feed/latest/", 0.85),
        # partial_paywall：降權備援
        ("The Atlantic", "https://www.theatlantic.com/feed/all/", 0.55),
    ],
    "innovation": [
        ("WIRED", "https://www.wired.com/feed/rss", 0.95),
        ("MIT Technology Review", "https://www.technologyreview.com/feed/", 0.9),
        ("Singularity Hub", "https://singularityhub.com/feed/", 0.8),
    ],
    "lifestyle": [
        ("Fast Company", "https://www.fastcompany.com/latest/rss", 0.85),
        ("Rest of World", "https://restofworld.org/feed/latest/", 0.8),
        ("The Next Web", "https://thenextweb.com/feed", 0.75),
    ],
    "crypto": [
        ("TechCrunch", "https://techcrunch.com/feed/", 0.9),
        ("WIRED", "https://www.wired.com/feed/rss", 0.85),
    ],
    "games": [
        ("The Verge", "https://www.theverge.com/rss/index.xml", 0.9),
        ("WIRED", "https://www.wired.com/feed/rss", 0.8),
    ],
}


# ========== Entertainment 角色分配（亞洲娛樂 · 韓為主／英日源）==========
ENTERTAINMENT_ROLES: Dict[str, List[Tuple[str, str, float]]] = {
    "kdrama_feature": [
        ("Soompi", "https://www.soompi.com/feed", 1.0),
        ("Variety", "https://variety.com/feed/", 0.9),
        ("Allkpop", "https://www.allkpop.com/rss", 0.85),
    ],
    "kstar_news": [
        ("Soompi", "https://www.soompi.com/feed", 0.95),
        ("SCMP Entertainment", "https://www.scmp.com/rss/72/feed", 0.85),
        ("Koreaboo", "https://www.koreaboo.com/feed/", 0.8),
    ],
    "jp_k_wave": [
        ("Natalie", "https://natalie.mu/music/feed/news", 0.9),
        ("Variety", "https://variety.com/feed/", 0.8),
    ],
    "asia_ent_feature": [
        ("SCMP Entertainment", "https://www.scmp.com/rss/72/feed", 0.85),
        ("Variety", "https://variety.com/feed/", 0.8),
        ("Allkpop", "https://www.allkpop.com/rss", 0.75),
    ],
}

# ========== Finance 角色分配（環球股市 · 美／日／台）==========
# high partial_paywall（WSJ／Economist）不進主角色；改藏於 *_paywall_backup
FINANCE_ROLES: Dict[str, List[Tuple[str, str, float]]] = {
    "us_equity_feature": [
        ("Bloomberg", "https://feeds.bloomberg.com/markets/news.rss", 1.0),
        ("Yahoo Finance", "https://finance.yahoo.com/news/rssindex", 0.9),
        ("CNBC", "https://www.cnbc.com/id/100003114/device/rss/rss.html", 0.85),
        ("BBC Business", "https://feeds.bbci.co.uk/news/business/rss.xml", 0.8),
    ],
    "jp_equity": [
        ("Nikkei Asia", "https://asia.nikkei.com/rss/feed/nar", 1.0),
        ("Bloomberg", "https://feeds.bloomberg.com/markets/news.rss", 0.9),
    ],
    "tw_equity": [
        ("經濟日報", "https://money.udn.com/rssfeed/news/1001/5591", 1.0),
        ("Yahoo Finance", "https://finance.yahoo.com/news/rssindex", 0.8),
    ],
    "earnings_feature": [
        ("Bloomberg", "https://feeds.bloomberg.com/markets/news.rss", 0.95),
        ("BBC Business", "https://feeds.bbci.co.uk/news/business/rss.xml", 0.85),
        ("Yahoo Finance", "https://finance.yahoo.com/news/rssindex", 0.8),
    ],
    # 藏：高付費牆備援（不進 DEFAULT 日額）
    "us_paywall_backup": [
        ("WSJ", "https://feeds.a.dj.com/rss/RSSMarketsMain.xml", 0.5),
    ],
    "earnings_paywall_backup": [
        ("The Economist", "https://www.economist.com/finance-and-economics/rss.xml", 0.5),
    ],
}

# 角色到分類的映射
CATEGORY_ROLES: Dict[Category, Dict[str, List[Tuple[str, str, float]]]] = {
    Category.FASHION: FASHION_ROLES,
    Category.FOOD: FOOD_ROLES,
    Category.TREND: TREND_ROLES,
    Category.ENTERTAINMENT: ENTERTAINMENT_ROLES,
    Category.FINANCE: FINANCE_ROLES,
}

# 預設角色分配比例（與 topic_generation.yaml count=6 對齊）
DEFAULT_ROLE_DISTRIBUTION: Dict[Category, Dict[str, int]] = {
    Category.FASHION: {
        "fashion_euus": 1,
        "fashion_kr": 1,
        "fashion_jpth": 1,
        "beauty_euus": 1,
        "beauty_kr": 1,
        "beauty_asia": 1,
    },
    Category.FOOD: {
        "mainstream": 1,
        "professional": 1,
        "cultural": 1,
        "healthy": 1,
        "casual": 1,
        "midlife": 1,
    },
    Category.TREND: {
        "tech": 1,
        "science": 1,
        "culture": 1,
        "innovation": 1,
        "crypto": 1,
        "games": 1,
    },
    Category.ENTERTAINMENT: {
        "kdrama_feature": 2,
        "kstar_news": 2,
        "jp_k_wave": 1,
        "asia_ent_feature": 1,
    },
    # P1（2026-12-08）：日額 us3／jp2／earnings1；tw_equity 鍵保留於 FINANCE_ROLES，不進日額
    Category.FINANCE: {
        "us_equity_feature": 3,
        "jp_equity": 2,
        "earnings_feature": 1,
    },
}

# 來源權重（用於評分）
SOURCE_WEIGHTS: Dict[str, float] = {
    # Tier S (1.0) - 權威來源
    "Vogue": 1.0,
    "Elle": 0.95,
    "Business of Fashion": 0.95,
    "NYT": 1.0,
    "BBC": 0.95,
    
    # Tier A (0.85-0.9) - 專業來源
    "TechCrunch": 0.9,
    "The Verge": 0.9,
    "WIRED": 0.9,
    "Hypebeast": 0.85,
    "WWD": 0.85,
    "Eater": 0.9,
    "Bon Appétit": 0.85,
    "Bloomberg": 1.0,
    "WSJ": 0.95,
    "Nikkei Asia": 0.95,
    "The Economist": 0.95,
    "Yahoo Finance": 0.85,
    "經濟日報": 0.9,
    "Soompi": 0.9,
    "Variety": 0.9,
    "SCMP Entertainment": 0.85,
    "Natalie": 0.85,
    "Allkpop": 0.8,
    "Koreaboo": 0.75,
    "Allure": 0.95,
    "Glossy": 0.9,
    "BEAUTY美人圈": 0.85,
    "Coconuts Bangkok": 0.8,
    "CNBC": 0.85,
    "BBC Business": 0.85,
    
    # Tier B (0.7-0.8) - 可靠來源
    "Highsnobiety": 0.8,
    "Ars Technica": 0.8,
    "Fast Company": 0.8,
    "Epicurious": 0.75,
    "The Kitchn": 0.75,
    
    # Tier C (0.5-0.7) - 一般來源
    "Popbee": 0.7,
    "Fashionista": 0.65,
    "The Takeout": 0.6,
    "Mashed": 0.55,
    
    # Tier D (0.4-0.5) - 外部搜尋
    "Unsplash": 0.5,
    "Pexels": 0.5,
    "Pixabay": 0.45,
}


def get_roles_for_category(category: Category) -> Dict[str, List[Tuple[str, str, float]]]:
    """獲取分類的角色配置"""
    return CATEGORY_ROLES.get(category, {})


def get_role_distribution(category: Category) -> Dict[str, int]:
    """獲取分類的角色分配比例"""
    return DEFAULT_ROLE_DISTRIBUTION.get(category, {})


def get_source_weight(source_name: str) -> float:
    """獲取來源權重，未知來源返回 0.5"""
    # 模糊匹配：檢查來源名稱是否包含已知來源
    for known_source, weight in SOURCE_WEIGHTS.items():
        if known_source.lower() in source_name.lower():
            return weight
    return 0.5  # 未知來源預設權重


def get_all_feeds_for_category(category: Category) -> List[Tuple[str, str, float]]:
    """獲取分類的所有 Feed（扁平化）"""
    roles = get_roles_for_category(category)
    all_feeds = []
    for role_feeds in roles.values():
        all_feeds.extend(role_feeds)
    return all_feeds

