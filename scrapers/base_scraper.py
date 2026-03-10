# Base scraper class

"""
Base web scraper class.
"""

import aiohttp
import logging
from datetime import datetime
from typing import Dict, List, Optional
from abc import ABC, abstractmethod

from models import CyberIncident
from config import Config


class WebScraper(ABC):
    """Base web scraper class."""

    def __init__(self, source_name: str, source_config: Dict):
        self.source_name = source_name
        self.config = source_config
        self.url = source_config['url']
        self.last_scraped: Optional[datetime] = None
        self.error_count = 0
        self.success_count = 0

    async def scrape(self, session: aiohttp.ClientSession) -> List[CyberIncident]:
        """Scrape incidents from the source."""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Cache-Control': 'max-age=0'
            }

            async with session.get(
                self.url,
                headers=headers,
                ssl=False,
                timeout=aiohttp.ClientTimeout(total=Config.SCRAPE_TIMEOUT)
            ) as response:
                if response.status != 200:
                    self.error_count += 1
                    logging.warning(f"HTTP {response.status} from {self.source_name}")
                    return []

                html = await response.text()
                incidents = await self.parse_html(html)

                self.last_scraped = datetime.now()
                self.success_count += 1

                logging.info(f"Scraped {len(incidents)} incidents from {self.source_name}")
                return incidents

        except Exception as e:
            self.error_count += 1
            logging.error(f"Error scraping {self.source_name}: {e}")
            return []

    @abstractmethod
    async def parse_html(self, html: str) -> List[CyberIncident]:
        """Parse HTML content - to be implemented by subclasses."""
        pass