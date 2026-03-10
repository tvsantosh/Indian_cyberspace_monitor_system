"""
Configuration for the monitoring system.
"""

from datetime import timedelta

class Config:
    """Configuration for the monitoring system."""

    # News sources to scrape
    NEWS_SOURCES = {
        "times_of_india": {
            "url": "https://timesofindia.indiatimes.com/topic/cyber-security/news",
            "type": "website",
            "priority": "high",
            "country": "IN",
            "language": "en"
        },
        "the_hacker_news": {
            "url": "https://thehackernews.com/",
            "type": "website",
            "priority": "high",
            "country": "global",
            "language": "en"
        },
        "checkpoint_threatmap": {
            "url": "https://threatmap.checkpoint.com/",
            "type": "threatmap",
            "priority": "medium",
            "country": "global",
            "language": "en"
        },
        "indian_express_cybercrime": {
            "url": "https://indianexpress.com/about/cyber-crime/",
            "type": "website",
            "priority": "high",
            "country": "IN",
            "language": "en"
        },
        "radware_threatmap": {
            "url": "https://livethreatmap.radware.com/",
            "type": "threatmap",
            "priority": "medium",
            "country": "global",
            "language": "en"
        },
        "reuters_cybersecurity": {
            "url": "https://www.reuters.com/technology/cybersecurity/",
            "type": "website",
            "priority": "high",
            "country": "global",
            "language": "en"
        },
        # Additional RSS feeds for broader coverage
        "cybersecurity_news_rss": {
            "url": "https://feeds.feedburner.com/TheHackersNews",
            "type": "rss",
            "priority": "medium",
            "country": "global",
            "language": "en"
        },
        "krebs_on_security": {
            "url": "https://krebsonsecurity.com/feed/",
            "type": "rss",
            "priority": "medium",
            "country": "global",
            "language": "en"
        }
    }

    # Keywords for Indian cyberspace relevance
    INDIAN_KEYWORDS = [
        "india", "indian", "delhi", "mumbai", "bangalore", "chennai",
        "kolkata", "hyderabad", "pune", "ahmedabad", "jaipur",
        "lucknow", "gujarat", "maharashtra", "tamil nadu", "karnataka",
        "cert-in", "meity", "digital india", "make in india",
        "aadhaar", "pan", "gst", "income tax", "sbi", "hdfc", "icici",
        "axis bank", "kotak", "yes bank", "bsnl", "airtel", "jio",
        "flipkart", "amazon india", "paytm", "phonepe", "ola", "uber",
        "zomato", "swiggy", "irctc", "indian railways", "air india",
        "government of india", "goi", "ministry of", "ncrb", "cyber cell",
        "cyber police", "cyber crime", "cyber attack india"
    ]

    # Cyber incident categories
    CATEGORIES = {
        "phishing": ["phishing", "credential theft", "login scam", "password"],
        "ransomware": ["ransomware", "encryption", "decrypt", "bitcoin"],
        "data_breach": ["data breach", "data leak", "exposed", "records"],
        "ddos": ["ddos", "denial of service", "botnet", "flood"],
        "malware": ["malware", "trojan", "virus", "spyware"],
        "vulnerability": ["vulnerability", "cve", "patch", "exploit"],
        "social_engineering": ["social engineering", "impersonation", "fake"],
        "insider_threat": ["insider", "employee", "internal threat"],
        "iot_attack": ["iot", "smart device", "camera hack"],
        "cyber_fraud": ["fraud", "scam", "cheat", "online fraud"],
        "apt_attack": ["apt", "advanced persistent threat", "state-sponsored"],
        "zero_day": ["zero day", "0day", "undisclosed vulnerability"]
    }

    # Update intervals
    UPDATE_INTERVAL = 300  # 5 minutes
    SCRAPE_TIMEOUT = 30
    MAX_RETRIES = 3
    RETRY_DELAY = 5

    # Storage limits
    MAX_INCIDENTS = 1000
    INCIDENT_TTL_DAYS = 30

    # Web server
    PORT = 8000
    HOST = "0.0.0.0"