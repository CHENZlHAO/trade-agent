import aiohttp
import time
from typing import Optional, Dict
from loguru import logger
from ..core.config import settings


class LunarCrushClient:
    """
    LunarCrush Social Sentiment Client
    Provides Galaxy Score and social volume metrics
    """

    BASE_URL = "https://api.lunarcrush.com/v2"

    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.lunarcrush_api_key
        logger.info("LunarCrushClient initialized")

    async def get_asset_data(self, symbol: str = "BTC") -> Optional[Dict]:
        """Get asset data including Galaxy Score and social metrics"""
        if not self.api_key:
            logger.warning("No LunarCrush API key configured")
            return None

        try:
            params = {
                'key': self.api_key,
                'symbol': symbol,
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.BASE_URL}/assets", params=params) as response:
                    if response.status != 200:
                        logger.error(f"LunarCrush API error: {response.status}")
                        return None

                    data = await response.json()
                    if 'data' in data and len(data['data']) > 0:
                        return data['data'][0]
                    return None

        except Exception as e:
            logger.error(f"Failed to fetch LunarCrush data: {e}")
            return None

    def extract_sentiment(self, asset_data: Dict) -> Optional[Dict]:
        """Extract relevant sentiment metrics from LunarCrush response"""
        if not asset_data:
            return None

        try:
            galaxy_score = asset_data.get('galaxy_score')
            alt_rank = asset_data.get('alt_rank')
            social_score = asset_data.get('social_score')
            social_volume = asset_data.get('social_volume')
            market_cap = asset_data.get('market_cap')
            price_btc = asset_data.get('price_btc')

            # Calculate social volume change
            volume_change = asset_data.get('volume_change_24h', 0)

            return {
                'galaxy_score': int(galaxy_score) if galaxy_score else None,
                'social_score': float(social_score) if social_score else None,
                'social_volume': int(social_volume) if social_volume else None,
                'volume_change_24h': float(volume_change) if volume_change else None,
                'alt_rank': int(alt_rank) if alt_rank else None,
            }
        except Exception as e:
            logger.error(f"Error extracting sentiment: {e}")
            return None

    async def get_sentiment_for_symbol(self, symbol: str) -> Optional[Dict]:
        """Get sentiment analysis for a symbol"""
        # Extract base symbol (BTC/USDT -> BTC)
        base_symbol = symbol.split('/')[0]
        asset_data = await self.get_asset_data(base_symbol)
        if asset_data:
            return self.extract_sentiment(asset_data)
        return None


class MockLunarCrushClient(LunarCrushClient):
    """Mock LunarCrush client for testing"""

    def __init__(self):
        super().__init__(api_key="mock_key")
        logger.info("MockLunarCrushClient initialized")

    async def get_sentiment_for_symbol(self, symbol: str) -> Optional[Dict]:
        """Return mock sentiment data"""
        import random
        time.sleep(0.1)  # Simulate network delay

        # Randomly generate realistic-looking data
        galaxy_score = random.randint(45, 85)
        social_volume = random.randint(5000, 50000)
        volume_change = random.uniform(-50, 150)

        return {
            'galaxy_score': galaxy_score,
            'social_score': galaxy_score / 100,
            'social_volume': social_volume,
            'volume_change_24h': volume_change,
            'alt_rank': random.randint(1, 50),
        }


def get_lunarcrush_client() -> LunarCrushClient:
    """Factory for LunarCrush client based on mock mode"""
    from ..core.config import settings
    if settings.mock_mode or not settings.lunarcrush_api_key:
        return MockLunarCrushClient()
    return LunarCrushClient()
