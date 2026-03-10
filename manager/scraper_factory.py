"""
Scraper factory to create appropriate scrapers.
"""

from typing import Dict

from scrapers.base_scraper import WebScraper
from scrapers.times_of_india import TimesOfIndiaScraper
from scrapers.the_hacker_news import TheHackerNewsScraper
from scrapers.reuters_scraper import ReutersScraper
from scrapers.rss_scraper import RSSScraper
from scrapers.threatmap_scraper import ThreatmapScraper
from scrapers.indian_express_scraper import IndianExpressScraper


class ScraperFactory:
    """Factory to create appropriate scrapers."""

    @staticmethod
    def create_scraper(source_name: str, source_config: Dict) -> WebScraper:
        """Create scraper based on source type."""
        source_type = source_config.get('type', 'website')

        if source_name == "times_of_india":
            return TimesOfIndiaScraper(source_name, source_config)
        elif source_name == "the_hacker_news":
            return TheHackerNewsScraper(source_name, source_config)
        elif source_name == "reuters_cybersecurity":
            return ReutersScraper(source_name, source_config)
        elif source_name == "indian_express_cybercrime":
            return IndianExpressScraper(source_name, source_config)
        elif "threatmap" in source_name:
            return ThreatmapScraper(source_name, source_config)
        elif source_type == "rss":
            return RSSScraper(source_name, source_config)
        else:
            # Return a generic scraper with parse_html implementation
            return GenericScraper(source_name, source_config)


class GenericScraper(WebScraper):
    """Generic scraper for websites without specific implementation."""
    
    async def parse_html(self, html: str):
        """Generic parse_html implementation."""
        # Return empty list for now
        # In production, you might want to implement generic parsing
        return []