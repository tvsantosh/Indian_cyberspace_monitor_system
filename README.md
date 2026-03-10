# 🛡️ Indian Cyberspace Incident Monitor System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![aiohttp](https://img.shields.io/badge/aiohttp-3.8+-2C5BB4?style=for-the-badge&logo=python&logoColor=white)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup4-4.12+-59666C?style=for-the-badge)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.1-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge)

**A real-time, multi-source cyber threat intelligence aggregation and monitoring dashboard focused on the Indian cyberspace.**

*Final Year Project — B.Tech Computer Science & Engineering*

[Features](#-features) • [Architecture](#-architecture) • [Installation](#-installation) • [API Reference](#-api-reference) • [Screenshots](#-screenshots) • [Tech Stack](#-tech-stack)

</div>

---

## 📌 About The Project

The **Indian Cyberspace Incident Monitor System** is an automated threat intelligence platform that continuously scrapes, classifies, deduplicates, and visualises cyber incidents from 8+ live news sources and global threat feeds. It provides a centralised real-time dashboard specifically focused on cybersecurity events affecting the Indian digital ecosystem — covering government infrastructure, banking, telecom, e-commerce, and citizen-facing digital services.

### 🎯 Problem Statement

India is one of the fastest-growing digital economies in the world, yet there is no freely available, automated tool that aggregates India-specific cyber threat intelligence from public sources in real time. Security analysts, students, and researchers must manually monitor multiple news websites, RSS feeds, and threat maps — a time-consuming and error-prone process. This project solves that problem by automating the entire pipeline from data collection to visual presentation.

### ✅ Key Highlights

- **Fully asynchronous** — scrapes all 8 sources *simultaneously* using Python's `asyncio` + `aiohttp`
- **Smart deduplication** — three-stage pipeline prevents any incident from appearing more than once
- **India-focused** — 50+ keywords covering Indian geography, banks, government bodies, and digital platforms
- **Zero external database** — entirely in-memory with automatic TTL expiry and size-capping
- **Live dashboard** — real-time updates via Server-Sent Events (SSE) without page refresh
- **REST API** — 10 JSON endpoints for programmatic access to all incident data

---

## ✨ Features

### 🔄 Real-Time Multi-Source Scraping
- Scrapes **8 configured sources** every **5 minutes** using fully non-blocking `asyncio.gather()`
- Each source runs as an independent coroutine — a failure in one never affects the others
- Automatic retry logic with configurable `MAX_RETRIES` and `RETRY_DELAY`
- Browser-mimicking HTTP headers to avoid bot detection on news websites

### 🗂️ Automatic Incident Classification
Classifies every incident into one of **12 attack categories** using keyword matching:

| Category | Description |
|---|---|
| `phishing` | Credential theft, login scams, password attacks |
| `ransomware` | File encryption, ransom demands, decryption |
| `data_breach` | Exposed records, data leaks, database dumps |
| `ddos` | Denial-of-service, botnets, traffic flooding |
| `malware` | Trojans, viruses, spyware, worms |
| `vulnerability` | CVEs, patches, exploits, zero-day disclosures |
| `social_engineering` | Impersonation, fake calls, pretexting |
| `insider_threat` | Employee abuse, internal data theft |
| `iot_attack` | Smart device hacks, camera breaches, router attacks |
| `cyber_fraud` | UPI fraud, online scams, digital financial crime |
| `apt_attack` | State-sponsored campaigns, advanced persistent threats |
| `zero_day` | Undisclosed vulnerabilities, 0day exploits |

### 🇮🇳 India-Focus Intelligence
Flags incidents as India-relevant using **50+ keywords** covering:
- **Geography**: India, Delhi, Mumbai, Bangalore, Chennai, Kolkata, Hyderabad, Pune, Gujarat, Maharashtra...
- **Government**: CERT-In, MEITY, Digital India, Government of India, NCRB, Cyber Cell
- **Banking**: SBI, HDFC Bank, ICICI Bank, Axis Bank, Kotak, Yes Bank, PNB
- **Telecom**: BSNL, Airtel, Jio, Vodafone Idea
- **Digital Platforms**: Paytm, PhonePe, Flipkart, Amazon India, Zomato, Swiggy, IRCTC

### 🧹 Smart Deduplication (3-Stage Pipeline)
1. **SHA-256 ID check** — same incident never added twice by ID
2. **Same-source title check** — re-scraped articles from the same source are discarded
3. **Cross-source consolidation** — same story from multiple sources is merged with cross-reference URLs

### 📊 Live Web Dashboard
- **6 real-time stat cards** — Total, Critical, High, Medium, Low, Indian incidents
- **Category doughnut chart** — attack type distribution visualised with Chart.js
- **Source pie chart** — which sources are contributing the most intelligence
- **Recent incidents panel** — colour-coded by severity with source link and entity tags
- **Keyword search** — filter all incidents by any search term in real time
- **SSE stream** — new incidents appear on the dashboard without page refresh

### 🔌 REST API
10 JSON endpoints for programmatic access — see [API Reference](#-api-reference) below.

---

## 🏗️ Architecture

```
indian_cyber_monitor/
│
├── main.py                        # Entry point — orchestrates monitoring loop + web server
├── config.py                      # All configuration: URLs, keywords, categories, limits
├── models.py                      # CyberIncident dataclass with serialisation
├── requirements.txt               # Runtime dependencies
│
├── manager/
│   ├── __init__.py
│   ├── incident_manager.py        # In-memory store, 5 indexes, dedup, TTL, stats
│   └── scraper_factory.py         # Factory pattern — instantiates correct scraper per source
│
├── scrapers/
│   ├── __init__.py
│   ├── base_scraper.py            # Abstract WebScraper — HTTP client, retry, error handling
│   ├── the_hacker_news.py         # THN website parser + IOC extractor
│   ├── reuters_scraper.py         # Reuters cybersecurity section parser
│   ├── times_of_india.py          # TOI cybersecurity section parser
│   ├── indian_express_scraper.py  # Indian Express cybercrime parser
│   ├── threatmap_scraper.py       # CheckPoint + Radware threat map processor
│   └── rss_scraper.py             # Generic RSS/Atom feed parser (feedparser)
│
├── dashboard/
│   ├── __init__.py
│   └── web_server.py              # aiohttp web server — REST API + HTML dashboard
│
└── utils/
    ├── __init__.py
    └── mock_generator.py          # Mock incident generator for testing
```

### Data Flow

```
┌─────────────────────────────────────────────────────────┐
│                      main.py                            │
│   asyncio event loop — monitoring loop + web server     │
└────────────────────┬────────────────────────────────────┘
                     │  every 5 minutes
                     ▼
┌─────────────────────────────────────────────────────────┐
│              asyncio.gather() — concurrent scraping     │
│  ┌──────────┐ ┌─────────┐ ┌──────────┐ ┌───────────┐  │
│  │  THN     │ │ Reuters │ │   TOI    │ │  IndExp   │  │
│  └──────────┘ └─────────┘ └──────────┘ └───────────┘  │
│  ┌──────────┐ ┌─────────┐ ┌──────────┐ ┌───────────┐  │
│  │ CheckPt  │ │ Radware │ │ RSS THN  │ │ RSS Krebs │  │
│  └──────────┘ └─────────┘ └──────────┘ └───────────┘  │
└────────────────────┬────────────────────────────────────┘
                     │  List[CyberIncident]
                     ▼
┌─────────────────────────────────────────────────────────┐
│                 IncidentManager                         │
│  Stage 1: SHA-256 ID dedup                              │
│  Stage 2: Same-source title dedup                       │
│  Stage 3: Cross-source title consolidation              │
│  → Insert into 5 indexes (id, category, severity,       │
│    source, date)                                        │
│  → TTL cleanup + MAX_INCIDENTS pruning                  │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              aiohttp Web Server                         │
│  REST API (/api/*)  +  SSE Stream (/api/stream)         │
│  HTML Dashboard (/)                                     │
└─────────────────────────────────────────────────────────┘
                     │  Browser
                     ▼
┌─────────────────────────────────────────────────────────┐
│           Bootstrap 5 + Chart.js Dashboard              │
│  Stat Cards │ Doughnut Chart │ Pie Chart │ Incident List │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager
- Active internet connection (for live scraping)

### Step-by-Step Setup

**1. Clone the repository**
```bash
git clone https://github.com/tvsantosh/Indian_cyberspace_monitor_system.git
cd Indian_cyberspace_monitor_system
```

**2. Create a virtual environment**
```bash
python -m venv .venv
```

**3. Activate the virtual environment**

On Windows:
```bash
.venv\Scripts\activate.bat
```
On Linux / macOS:
```bash
source .venv/bin/activate
```

**4. Install dependencies**
```bash
pip install -r requirements.txt
```

**5. Start the monitor**
```bash
python main.py
```

**6. Open the dashboard**
```
http://localhost:8000
```

The system will immediately begin its first scrape cycle. New incidents will appear on the dashboard within 30–60 seconds depending on network speed.

---

## 📡 API Reference

All endpoints return JSON. Base URL: `http://localhost:8000`

### Incidents

| Method | Endpoint | Query Params | Description |
|---|---|---|---|
| `GET` | `/api/incidents` | `limit` (default: 100) | All stored incidents |
| `GET` | `/api/incidents/recent` | `hours` (default: 24), `limit` (default: 50) | Incidents from last N hours |
| `GET` | `/api/incidents/indian` | `limit` (default: 50) | India-relevant incidents only |
| `GET` | `/api/incidents/category/{c}` | — | Filter by attack category |
| `GET` | `/api/incidents/severity/{s}` | — | Filter by severity level |
| `GET` | `/api/incidents/source/{s}` | — | Filter by source name |

### Search & Analytics

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/search?q={query}` | Full-text relevance-scored search |
| `GET` | `/api/stats` | Aggregated stats — counts, categories, sources, daily activity |
| `GET` | `/api/status` | System health — uptime, scraper status, last update |
| `GET` | `/api/stream` | Server-Sent Events stream of new incidents (real-time) |

### Example Response — `/api/stats`
```json
{
  "total_incidents": 142,
  "total_scraped": 389,
  "categories": {
    "phishing": 28,
    "ransomware": 19,
    "data_breach": 34,
    "vulnerability": 22
  },
  "severities": {
    "critical": 15,
    "high": 67,
    "medium": 48,
    "low": 12
  },
  "geographic_distribution": {
    "india": 61,
    "global": 81
  },
  "daily_activity": {
    "2025-03-10": 23,
    "2025-03-09": 18,
    "2025-03-08": 31
  },
  "latest_incident": "2025-03-10T14:32:11"
}
```

### Example Response — `/api/incidents/recent`
```json
{
  "count": 5,
  "hours": 24,
  "incidents": [
    {
      "id": "a3f7c2e1d9b04851a0f2c3e4d5b6a7f8",
      "title": "Phishing Campaign Targets SBI Customers",
      "description": "A large-scale phishing operation...",
      "source": "times_of_india",
      "source_url": "https://timesofindia.indiatimes.com/...",
      "category": "phishing",
      "severity": "high",
      "confidence": 0.85,
      "timestamp": "2025-03-10T13:45:00",
      "country": "IN",
      "affected_entities": ["State Bank Of India"],
      "tags": ["india", "phishing", "banking"]
    }
  ]
}
```

---

## ⚙️ Configuration

All settings are in `config.py`. Key parameters:

```python
# Scrape interval (seconds)
UPDATE_INTERVAL = 300       # 5 minutes

# HTTP timeout per request (seconds)
SCRAPE_TIMEOUT = 30

# Retry behaviour
MAX_RETRIES = 3
RETRY_DELAY = 5             # seconds between retries

# Storage limits
MAX_INCIDENTS = 1000        # max incidents in memory at any time
INCIDENT_TTL_DAYS = 30      # incidents older than this are auto-deleted

# Web server
HOST = "0.0.0.0"
PORT = 8000
```

### Adding a New Source

1. Add an entry to `Config.NEWS_SOURCES` in `config.py`:
```python
"my_new_source": {
    "url": "https://example.com/cybersecurity",
    "type": "website",          # website | rss | threatmap
    "priority": "medium",
    "country": "global",
    "language": "en"
}
```

2. Create a new scraper class in `scrapers/`:
```python
from scrapers.base_scraper import WebScraper

class MyNewSourceScraper(WebScraper):
    async def parse_html(self, html: str) -> List[CyberIncident]:
        # implement parsing logic
        ...
```

3. Register it in `manager/scraper_factory.py`:
```python
elif source_name == "my_new_source":
    return MyNewSourceScraper(source_name, source_config)
```

That's it — no other files need to change.

---

## 🧱 Tech Stack

### Backend
| Technology | Version | Purpose |
|---|---|---|
| Python | 3.10+ | Primary language |
| asyncio | stdlib | Concurrent event loop — runs all scrapers simultaneously |
| aiohttp | ≥3.8.0 | Async HTTP client (scraping) + web server (dashboard + API) |
| BeautifulSoup4 | ≥4.12.0 | HTML parsing for website scrapers |
| lxml | ≥4.9.0 | Fast C-based HTML/XML parser backend for BeautifulSoup4 |
| feedparser | ≥6.0.0 | RSS and Atom feed parsing |
| hashlib | stdlib | SHA-256 incident ID generation |
| dataclasses | stdlib | CyberIncident data model |
| collections | stdlib | defaultdict for O(1) incident indexing |
| logging | stdlib | Structured log output to console and file |

### Frontend
| Technology | Version | Purpose |
|---|---|---|
| Bootstrap | 5.1.3 (CDN) | Responsive layout, cards, badges, navbar |
| Bootstrap Icons | 1.8.1 (CDN) | UI icon set |
| Chart.js | Latest (CDN) | Doughnut and pie charts |
| EventSource API | Browser built-in | Server-Sent Events for real-time streaming |
| Fetch API | Browser built-in | REST API calls from dashboard JavaScript |

### DevOps
| Tool | Purpose |
|---|---|
| Git | Version control |
| GitHub | Remote repository and project hosting |
| VS Code | Development IDE with Python extension |
| venv | Dependency isolation |

---

## 🔧 Bugs Fixed

Five critical defects were identified and resolved during development:

| # | File | Bug | Fix |
|---|---|---|---|
| 1 | `threatmap_scraper.py` | `datetime.now()` in ID generation caused 10 new duplicate incidents every 5 minutes — **2,880 duplicates per day** | Replaced with date-stable noon timestamp so same threat = same ID all day |
| 2 | `incident_manager.py` | Re-scraped articles from the same source bypassed dedup and accumulated | Added same-source + same-title dedup gate |
| 3 | `rss_scraper.py` | `datetime.fromtimestamp(struct_time_tuple)` raised `TypeError` — RSS scraper silently produced no incidents | Replaced with `datetime(*published[:6])` to correctly unpack feedparser dates |
| 4 | `the_hacker_news.py` | `logging.debug()` called without `import logging` — `NameError` crashed parse loop | Added missing `import logging` |
| 5 | `base_scraper.py` | Raw integer `30` passed to aiohttp `timeout=` — silently ignored, requests hung indefinitely | Replaced with `aiohttp.ClientTimeout(total=Config.SCRAPE_TIMEOUT)` |

---

## 📂 Data Sources

| Source | Type | Coverage |
|---|---|---|
| [The Hacker News](https://thehackernews.com) | Website | Global cybersecurity news |
| [Reuters Cybersecurity](https://www.reuters.com/technology/cybersecurity/) | Website | Global business & security news |
| [Times of India](https://timesofindia.indiatimes.com/topic/cyber-security/news) | Website | India cybersecurity news |
| [Indian Express](https://indianexpress.com/about/cyber-crime/) | Website | India cybercrime coverage |
| [CheckPoint Threat Map](https://threatmap.checkpoint.com) | Threat Map | Global real-time attack map |
| [Radware Live Threat Map](https://livethreatmap.radware.com) | Threat Map | Global DDoS & botnet activity |
| [THN RSS Feed](https://feeds.feedburner.com/TheHackersNews) | RSS | The Hacker News structured feed |
| [Krebs on Security](https://krebsonsecurity.com/feed/) | RSS | Investigative cybercrime journalism |

---

## 📋 CyberIncident Data Model

Every incident stored and served by the system is represented as a `CyberIncident` dataclass:

```python
@dataclass
class CyberIncident:
    id: str                              # SHA-256 hash (32 chars) — primary key
    title: str                           # Incident headline
    description: str                     # Article summary
    source: str                          # Source identifier key
    source_url: str                      # Original article URL
    category: str                        # One of 12 attack categories
    severity: str                        # critical | high | medium | low
    confidence: float                    # Classification confidence [0.0–1.0]
    timestamp: datetime                  # Ingestion time
    published_date: Optional[datetime]   # Original publication date
    affected_entities: List[str]         # Affected organisations
    indicators: List[str]                # CVEs, IPs, malware names
    references: List[str]                # Cross-source URLs
    tags: List[str]                      # Taxonomy tags
    location: str                        # City/state (India incidents)
    country: str                         # 'IN' or 'global'
    language: str                        # Language code (default: 'en')
    verified: bool                       # Source credibility flag
```

---

## 🗂️ Incident Storage Details

- **Primary store**: `dict[str, CyberIncident]` — O(1) lookup by ID
- **Secondary indexes**: `defaultdict(list)` for category, severity, source, and date
- **Deduplication**: SHA-256 hash of `title + source + timestamp` truncated to 32 hex characters
- **Capacity**: Maximum 1,000 incidents in memory; oldest pruned when limit exceeded
- **Expiry**: Incidents older than 30 days automatically removed after each scrape cycle
- **Thread safety**: All operations run on the same asyncio event loop — no locking required

---

## 🔒 Security Notes

- The system makes **read-only HTTP GET requests** to public news websites — no login credentials are used or stored anywhere
- The web server exposes **read-only GET endpoints** only — no POST, PUT, or DELETE operations
- SSL verification is disabled for some scraping targets where certificates fail validation — the risk is acceptable for public news content
- The dashboard is intended for **localhost or trusted intranet deployment** — not hardened for public internet exposure
- No user data is collected, stored, or transmitted by this system

---

## 📁 Log File

The system writes structured log output to both `stdout` and `cyber_monitor.log`:

```
2025-03-10 14:30:00 - __main__ - INFO - Starting Indian Cyber Incident Monitor...
2025-03-10 14:30:00 - __main__ - INFO - Monitoring 8 sources
2025-03-10 14:30:00 - __main__ - INFO - Web server started at http://0.0.0.0:8000
2025-03-10 14:30:01 - __main__ - INFO - Starting scrape cycle at 2025-03-10 14:30:01
2025-03-10 14:30:04 - __main__ - INFO - New incident: Ransomware Attack Hits Indian Hospital...
2025-03-10 14:30:04 - __main__ - INFO - Added 7 new incidents from the_hacker_news
2025-03-10 14:30:06 - __main__ - INFO - Scrape cycle completed in 5.23 seconds
2025-03-10 14:30:06 - __main__ - INFO - Total incidents: 47
```

---

## 🛠️ Development

### Running with Mock Data (for Testing)

If you want to test the dashboard without live internet access, use the mock data generator:

```python
from utils.mock_generator import populate_with_mock_data
from manager.incident_manager import IncidentManager

manager = IncidentManager()
count = populate_with_mock_data(manager, count=100)
print(f"Generated {count} mock incidents")
```

### Project Structure Rationale

| Design Decision | Reason |
|---|---|
| Abstract base class for scrapers | Enforces `parse_html()` contract at language level; `TypeError` on missing implementation |
| Factory pattern for instantiation | Adds new scrapers without touching `main.py` or monitoring loop |
| defaultdict for indexes | Auto-creates empty list on first key access — no manual key existence checks |
| Centralised `config.py` | All tunable constants in one place — no magic numbers scattered across files |
| In-memory store (no database) | Simpler deployment, zero database setup, sufficient for academic demonstration scale |
| Single asyncio event loop | Avoids thread synchronisation — scraping and serving share one loop safely |

---

## 👤 Author

**T V Santosh**
- GitHub: [@tvsantosh](https://github.com/tvsantosh)
- Repository: [Indian_cyberspace_monitor_system](https://github.com/tvsantosh/Indian_cyberspace_monitor_system)

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🎓 Academic Context

This project was developed as a **Final Year Project** for the degree of **Bachelor of Technology in Computer Science and Engineering**. It demonstrates the practical application of:

- Asynchronous programming with Python's `asyncio` and `aiohttp`
- Web scraping and HTML parsing with `BeautifulSoup4` and `lxml`
- RSS feed processing with `feedparser`
- Software design patterns (Factory, Abstract Base Class, Strategy)
- REST API design and implementation
- Real-time web communication with Server-Sent Events
- Data deduplication using cryptographic hashing
- Frontend dashboard development with Bootstrap 5 and Chart.js

---

<div align="center">
<strong>⭐ If you found this project useful, please give it a star on GitHub ⭐</strong>
</div>
