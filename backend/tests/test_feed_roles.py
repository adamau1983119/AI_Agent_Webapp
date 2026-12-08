"""
Phase 1.1 測試 - RSS Feed 角色分配
"""
import pytest
from app.config.feed_roles import (
    FASHION_ROLES,
    FOOD_ROLES,
    TREND_ROLES,
    ENTERTAINMENT_ROLES,
    FINANCE_ROLES,
    get_roles_for_category,
    get_role_distribution,
    get_source_weight,
    get_all_feeds_for_category,
    DEFAULT_ROLE_DISTRIBUTION,
)
from app.models.topic import Category


class TestFeedRoles:
    """Feed 角色配置測試"""
    
    def test_fashion_roles_exist(self):
        """測試 Fashion：§5 新六角＋舊角鍵皆保留"""
        assert len(FASHION_ROLES) >= 12
        for role in (
            "fashion_euus",
            "fashion_kr",
            "fashion_jpth",
            "beauty_euus",
            "beauty_kr",
            "beauty_asia",
        ):
            assert role in FASHION_ROLES
        # 舊角鍵加／藏不刪
        for role in (
            "authority",
            "streetwear",
            "asian",
            "industry",
            "practical",
            "beauty",
        ):
            assert role in FASHION_ROLES
        # 美妝專源（非僅 Who What Wear／Refinery29 複用）
        beauty_names = {n for n, _u, _w in FASHION_ROLES["beauty_euus"]}
        assert "Allure" in beauty_names
    
    def test_food_roles_exist(self):
        """測試 Food 角色配置存在"""
        assert len(FOOD_ROLES) >= 5
        assert "mainstream" in FOOD_ROLES
        assert "professional" in FOOD_ROLES
        assert "cultural" in FOOD_ROLES
        assert "healthy" in FOOD_ROLES
        assert "casual" in FOOD_ROLES
    
    def test_trend_roles_exist(self):
        """測試 Trend 角色配置存在"""
        assert len(TREND_ROLES) >= 5
        assert "tech" in TREND_ROLES
        assert "science" in TREND_ROLES
        assert "culture" in TREND_ROLES
        assert "innovation" in TREND_ROLES
        assert "crypto" in TREND_ROLES or "lifestyle" in TREND_ROLES

    def test_entertainment_roles_exist(self):
        """測試 Entertainment 角色配置存在"""
        assert len(ENTERTAINMENT_ROLES) >= 4
        assert "kdrama_feature" in ENTERTAINMENT_ROLES
        assert "kstar_news" in ENTERTAINMENT_ROLES
        assert "jp_k_wave" in ENTERTAINMENT_ROLES
        assert "asia_ent_feature" in ENTERTAINMENT_ROLES

    def test_finance_roles_exist(self):
        """測試 Finance 角色配置存在"""
        assert len(FINANCE_ROLES) >= 4
        assert "us_equity_feature" in FINANCE_ROLES
        assert "jp_equity" in FINANCE_ROLES
        assert "tw_equity" in FINANCE_ROLES
        assert "earnings_feature" in FINANCE_ROLES
    
    def test_each_role_has_feeds(self):
        """測試每個角色都有 Feed"""
        for role, feeds in FASHION_ROLES.items():
            assert len(feeds) >= 1, f"Fashion role '{role}' has no feeds"
            for name, url, weight in feeds:
                assert len(name) > 0
                assert url.startswith("http")
                assert 0 <= weight <= 1
        
        for role, feeds in FOOD_ROLES.items():
            assert len(feeds) >= 1, f"Food role '{role}' has no feeds"
        
        for role, feeds in TREND_ROLES.items():
            assert len(feeds) >= 1, f"Trend role '{role}' has no feeds"

        for role, feeds in ENTERTAINMENT_ROLES.items():
            assert len(feeds) >= 1, f"Entertainment role '{role}' has no feeds"

        for role, feeds in FINANCE_ROLES.items():
            assert len(feeds) >= 1, f"Finance role '{role}' has no feeds"


class TestGetRolesForCategory:
    """獲取分類角色測試"""
    
    def test_get_fashion_roles(self):
        """測試獲取 Fashion 角色"""
        roles = get_roles_for_category(Category.FASHION)
        
        assert roles == FASHION_ROLES
    
    def test_get_food_roles(self):
        """測試獲取 Food 角色"""
        roles = get_roles_for_category(Category.FOOD)
        
        assert roles == FOOD_ROLES
    
    def test_get_trend_roles(self):
        """測試獲取 Trend 角色"""
        roles = get_roles_for_category(Category.TREND)
        
        assert roles == TREND_ROLES

    def test_get_entertainment_roles(self):
        """測試獲取 Entertainment 角色"""
        roles = get_roles_for_category(Category.ENTERTAINMENT)
        assert roles == ENTERTAINMENT_ROLES

    def test_get_finance_roles(self):
        """測試獲取 Finance 角色"""
        roles = get_roles_for_category(Category.FINANCE)
        assert roles == FINANCE_ROLES


class TestGetRoleDistribution:
    """獲取角色分配比例測試（與 yaml count=6 對齊）"""
    
    def test_fashion_distribution_sums_to_6(self):
        """測試 Fashion 分配總和為 6（§5 新六角）"""
        distribution = get_role_distribution(Category.FASHION)
        assert sum(distribution.values()) == 6
        for role in (
            "fashion_euus",
            "fashion_kr",
            "fashion_jpth",
            "beauty_euus",
            "beauty_kr",
            "beauty_asia",
        ):
            assert distribution.get(role) == 1
        # 舊角／付費備援不進日額
        assert "authority" not in distribution
        assert "beauty" not in distribution

    def test_finance_active_roles_avoid_sole_high_paywall(self):
        """Finance 主角色不得僅剩 high partial_paywall 單源"""
        high_paywall = {"WSJ", "The Economist"}
        dist = get_role_distribution(Category.FINANCE)
        roles = get_roles_for_category(Category.FINANCE)
        for role, count in dist.items():
            names = {n for n, _u, _w in roles[role]}
            assert names - high_paywall, (
                f"Finance active role '{role}' only high-paywall sources: {names}"
            )
        # 備援鍵保留但非日額
        assert "us_paywall_backup" in FINANCE_ROLES
        assert "us_paywall_backup" not in dist
        assert "earnings_paywall_backup" not in dist
    
    def test_food_distribution_sums_to_6(self):
        """測試 Food 分配總和為 6"""
        distribution = get_role_distribution(Category.FOOD)
        
        total = sum(distribution.values())
        assert total == 6
    
    def test_trend_distribution_sums_to_6(self):
        """測試 Trend 分配總和為 6"""
        distribution = get_role_distribution(Category.TREND)
        
        total = sum(distribution.values())
        assert total == 6

    def test_entertainment_distribution_sums_to_6(self):
        """測試 Entertainment 分配總和為 6"""
        distribution = get_role_distribution(Category.ENTERTAINMENT)
        assert sum(distribution.values()) == 6

    def test_finance_distribution_sums_to_6(self):
        """測試 Finance 分配總和為 6"""
        distribution = get_role_distribution(Category.FINANCE)
        assert sum(distribution.values()) == 6

    def test_finance_p1_us3_jp2_earnings1_tw_hidden(self):
        """P1：日額 us3／jp2／earnings1；tw_equity 不進日額但鍵保留"""
        dist = get_role_distribution(Category.FINANCE)
        assert dist.get("us_equity_feature") == 3
        assert dist.get("jp_equity") == 2
        assert dist.get("earnings_feature") == 1
        assert "tw_equity" not in dist
        assert "tw_equity" in FINANCE_ROLES
    
    def test_each_role_has_at_least_1(self):
        """測試每個角色至少分配 1 個"""
        for category in [Category.FASHION, Category.FOOD, Category.TREND, Category.ENTERTAINMENT, Category.FINANCE]:
            distribution = get_role_distribution(category)
            for role, count in distribution.items():
                assert count >= 1, f"Role '{role}' in {category.value} has count {count}"


class TestGetSourceWeight:
    """獲取來源權重測試"""
    
    def test_vogue_weight_tier_s(self):
        """測試 Vogue 權重為 Tier S"""
        weight = get_source_weight("Vogue")
        
        assert weight >= 0.95
    
    def test_hypebeast_weight_tier_a(self):
        """測試 Hypebeast 權重為 Tier A"""
        weight = get_source_weight("Hypebeast")
        
        assert 0.8 <= weight <= 0.9
    
    def test_unknown_source_default_weight(self):
        """測試未知來源返回預設權重"""
        weight = get_source_weight("Unknown Random Blog")
        
        assert weight == 0.5
    
    def test_partial_match(self):
        """測試部分匹配（來源名稱包含已知來源）"""
        weight = get_source_weight("Vogue International")
        
        assert weight >= 0.95


class TestGetAllFeedsForCategory:
    """獲取分類所有 Feed 測試"""
    
    def test_fashion_has_multiple_feeds(self):
        """測試 Fashion 有多個 Feed"""
        feeds = get_all_feeds_for_category(Category.FASHION)
        
        assert len(feeds) >= 10
    
    def test_food_has_multiple_feeds(self):
        """測試 Food 有多個 Feed"""
        feeds = get_all_feeds_for_category(Category.FOOD)
        
        assert len(feeds) >= 5
    
    def test_trend_has_multiple_feeds(self):
        """測試 Trend 有多個 Feed"""
        feeds = get_all_feeds_for_category(Category.TREND)
        
        assert len(feeds) >= 10
    
    def test_no_single_source_monopoly(self):
        """測試沒有單一來源壟斷（每個分類 >= 5 個不同來源）"""
        for category in [Category.FASHION, Category.FOOD, Category.TREND, Category.ENTERTAINMENT, Category.FINANCE]:
            feeds = get_all_feeds_for_category(category)
            sources = set(name for name, url, weight in feeds)
            
            assert len(sources) >= 5, f"Category {category.value} has only {len(sources)} unique sources"

