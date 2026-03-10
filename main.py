#main

"""
Main entry point for the Indian Cyber Incident Monitor.
"""

import asyncio
import logging
import sys
from datetime import datetime
from typing import Dict, Any

import aiohttp

from config import Config
from models import CyberIncident
from manager.incident_manager import IncidentManager
from manager.scraper_factory import ScraperFactory
from dashboard.web_server import CyberIncidentDashboard


class CyberIncidentMonitor:
    """Main monitoring system."""

    def __init__(self):
        self.config = Config()
        self.incident_manager = IncidentManager()
        self.scrapers: Dict[str, Any] = {}
        self.dashboard = None
        self.is_running = False
        self.start_time = datetime.now()

        # Setup logging
        self.setup_logging()

        # Initialize scrapers
        self.initialize_scrapers()

    def setup_logging(self):
        """Setup logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(sys.stdout),
                logging.FileHandler('cyber_monitor.log')
            ]
        )
        self.logger = logging.getLogger(__name__)

    def initialize_scrapers(self):
        """Initialize all scrapers from configuration."""
        for source_name, source_config in self.config.NEWS_SOURCES.items():
            try:
                scraper = ScraperFactory.create_scraper(source_name, source_config)
                self.scrapers[source_name] = scraper
                self.logger.info(f"Initialized scraper for {source_name}")
            except Exception as e:
                self.logger.error(f"Failed to initialize scraper for {source_name}: {e}")

    async def scrape_all_sources(self):
        """Scrape all configured sources."""
        import aiohttp

        async with aiohttp.ClientSession() as session:
            tasks = []
            for source_name, scraper in self.scrapers.items():
                task = asyncio.create_task(self.scrape_source(source_name, scraper, session))
                tasks.append(task)

            await asyncio.gather(*tasks, return_exceptions=True)

    async def scrape_source(self, source_name: str, scraper, session):
        """Scrape a single source."""
        try:
            incidents = await scraper.scrape(session)
            new_count = 0

            for incident in incidents:
                if self.incident_manager.add_incident(incident):
                    new_count += 1
                    self.logger.info(f"New incident: {incident.title[:50]}...")

            if new_count > 0:
                self.logger.info(f"Added {new_count} new incidents from {source_name}")

        except Exception as e:
            self.logger.error(f"Error scraping {source_name}: {e}")

    async def monitoring_loop(self):
        """Main monitoring loop."""
        self.logger.info("Starting monitoring loop...")
        self.is_running = True

        while self.is_running:
            try:
                start_time = datetime.now()
                self.logger.info(f"Starting scrape cycle at {start_time}")

                await self.scrape_all_sources()

                elapsed = (datetime.now() - start_time).total_seconds()
                self.logger.info(f"Scrape cycle completed in {elapsed:.2f} seconds")

                stats = self.incident_manager.get_stats()
                self.logger.info(f"Total incidents: {stats['total_incidents']}")

                # Wait for next cycle
                await asyncio.sleep(self.config.UPDATE_INTERVAL)

            except KeyboardInterrupt:
                self.logger.info("Monitoring stopped by user")
                break
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(60)  # Wait a minute before retrying

    def get_status(self) -> Dict[str, Any]:
        """Get current monitor status."""
        stats = self.incident_manager.get_stats()

        return {
            "status": "running" if self.is_running else "stopped",
            "uptime": str(datetime.now() - self.start_time),
            "total_scrapers": len(self.scrapers),
            "active_scrapers": sum(1 for s in self.scrapers.values() if s.success_count > 0),
            "incident_stats": stats,
            "last_update": self.incident_manager.latest_timestamp.isoformat() if self.incident_manager.latest_timestamp else None,
            "config": {
                "update_interval": self.config.UPDATE_INTERVAL,
                "max_incidents": self.config.MAX_INCIDENTS,
                "incident_ttl_days": self.config.INCIDENT_TTL_DAYS
            }
        }

    async def stream_incidents(self):
        """Stream new incidents as they are added."""
        # This would be implemented with async generator
        # For now, it's a placeholder
        while self.is_running:
            await asyncio.sleep(1)
            # In a real implementation, this would yield new incidents
            yield None

    async def start_web_server(self):
        """Start the web dashboard."""
        self.dashboard = CyberIncidentDashboard(self)

        runner = aiohttp.web.AppRunner(self.dashboard.app)
        await runner.setup()

        site = aiohttp.web.TCPSite(runner, self.config.HOST, self.config.PORT)
        await site.start()

        self.logger.info(f"Web server started at http://{self.config.HOST}:{self.config.PORT}")
        return runner

    async def start(self):
        """Start the monitoring system."""
        self.logger.info("Starting Indian Cyber Incident Monitor...")
        self.logger.info(f"Monitoring {len(self.scrapers)} sources")
        self.logger.info(f"Update interval: {self.config.UPDATE_INTERVAL} seconds")

        # Start web server
        runner = await self.start_web_server()

        try:
            # Start monitoring loop
            await self.monitoring_loop()
        finally:
            # Cleanup
            await runner.cleanup()
            self.logger.info("Monitor shutdown complete")


async def main():
    """Main entry point."""
    monitor = CyberIncidentMonitor()

    try:
        await monitor.start()
    except KeyboardInterrupt:
        monitor.logger.info("Shutting down...")
        monitor.is_running = False
    except Exception as e:
        monitor.logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())