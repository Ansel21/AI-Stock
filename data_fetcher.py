"""
Market data fetcher for Indian stock markets (NSE/BSE).
Fetches top gainers/losers, FII/DII data, and sector performance.
"""

import requests
import logging
from datetime import datetime, timedelta
from config import NSE_HEADERS, TOP_N_MOVERS

logger = logging.getLogger(__name__)


class NSESession:
    """Manages a session with NSE website (handles cookies automatically)."""

    BASE_URL = "https://www.nseindia.com"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(NSE_HEADERS)
        self._cookies_set = False

    def _init_cookies(self):
        """Hit NSE homepage first to get session cookies."""
        if not self._cookies_set:
            try:
                self.session.get(self.BASE_URL, timeout=10)
                self._cookies_set = True
            except requests.RequestException as e:
                logger.warning(f"Failed to init NSE cookies: {e}")

    def get(self, endpoint: str) -> dict | None:
        """Make authenticated GET request to NSE API."""
        self._init_cookies()
        url = f"{self.BASE_URL}{endpoint}"
        try:
            resp = self.session.get(url, timeout=15)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as e:
            logger.error(f"NSE request failed for {endpoint}: {e}")
            return None
        except ValueError as e:
            logger.error(f"Invalid JSON from {endpoint}: {e}")
            return None


def fetch_top_gainers_losers(nse: NSESession) -> str:
    """Fetch top gainers and losers from NSE NIFTY 500."""
    output_lines = []

    # --- Top Gainers ---
    data = nse.get("/api/live-analysis-variations?index=gainers")
    if data and "NIFTY" in data:
        gainers = data["NIFTY"]["data"][:TOP_N_MOVERS]
        output_lines.append("📈 TOP GAINERS (NIFTY)")
        output_lines.append(f"{'Ticker':<15} {'LTP':>10} {'% Chg':>8} {'Volume':>12}")
        output_lines.append("-" * 48)
        for stock in gainers:
            symbol = stock.get("symbol", "N/A")
            ltp = stock.get("ltp", 0)
            pchange = stock.get("pChange", 0)
            volume = stock.get("tradedQuantity", "N/A")
            output_lines.append(f"{symbol:<15} ₹{ltp:>9.2f} {pchange:>+7.2f}% {volume:>12}")
    else:
        output_lines.append("📈 TOP GAINERS: Data unavailable")

    output_lines.append("")

    # --- Top Losers ---
    data = nse.get("/api/live-analysis-variations?index=losers")
    if data and "NIFTY" in data:
        losers = data["NIFTY"]["data"][:TOP_N_MOVERS]
        output_lines.append("📉 TOP LOSERS (NIFTY)")
        output_lines.append(f"{'Ticker':<15} {'LTP':>10} {'% Chg':>8} {'Volume':>12}")
        output_lines.append("-" * 48)
        for stock in losers:
            symbol = stock.get("symbol", "N/A")
            ltp = stock.get("ltp", 0)
            pchange = stock.get("pChange", 0)
            volume = stock.get("tradedQuantity", "N/A")
            output_lines.append(f"{symbol:<15} ₹{ltp:>9.2f} {pchange:>+7.2f}% {volume:>12}")
    else:
        output_lines.append("📉 TOP LOSERS: Data unavailable")

    return "\n".join(output_lines)


def fetch_fii_dii_data(nse: NSESession) -> str:
    """Fetch FII/DII cash market activity."""
    data = nse.get("/api/fiidiiTradeReact")
    if not data:
        return "💰 FII/DII DATA: Unavailable"

    output_lines = ["💰 FII/DII CASH MARKET ACTIVITY"]
    output_lines.append(f"{'Category':<6} {'Buy (₹Cr)':>12} {'Sell (₹Cr)':>12} {'Net (₹Cr)':>12}")
    output_lines.append("-" * 46)

    for entry in data:
        category = entry.get("category", "N/A")
        buy = entry.get("buyValue", "N/A")
        sell = entry.get("sellValue", "N/A")
        net = entry.get("netValue", "N/A")
        date = entry.get("date", "")
        output_lines.append(f"{category:<6} {buy:>12} {sell:>12} {net:>12}")
        if date:
            output_lines.append(f"  Date: {date}")

    return "\n".join(output_lines)


def fetch_sector_performance(nse: NSESession) -> str:
    """Fetch Nifty sectoral index performance."""
    sectors = [
        ("NIFTY BANK", "/api/equity-stockIndices?index=NIFTY%20BANK"),
        ("NIFTY IT", "/api/equity-stockIndices?index=NIFTY%20IT"),
        ("NIFTY PHARMA", "/api/equity-stockIndices?index=NIFTY%20PHARMA"),
        ("NIFTY AUTO", "/api/equity-stockIndices?index=NIFTY%20AUTO"),
        ("NIFTY METAL", "/api/equity-stockIndices?index=NIFTY%20METAL"),
        ("NIFTY REALTY", "/api/equity-stockIndices?index=NIFTY%20REALTY"),
        ("NIFTY ENERGY", "/api/equity-stockIndices?index=NIFTY%20ENERGY"),
        ("NIFTY FMCG", "/api/equity-stockIndices?index=NIFTY%20FMCG"),
        ("NIFTY FIN SERVICE", "/api/equity-stockIndices?index=NIFTY%20FINANCIAL%20SERVICES"),
        ("NIFTY PSU BANK", "/api/equity-stockIndices?index=NIFTY%20PSU%20BANK"),
        ("NIFTY MEDIA", "/api/equity-stockIndices?index=NIFTY%20MEDIA"),
    ]

    output_lines = ["🏭 SECTOR HEATMAP"]
    output_lines.append(f"{'Sector':<20} {'Value':>10} {'% Change':>10}")
    output_lines.append("-" * 42)

    for name, endpoint in sectors:
        data = nse.get(endpoint)
        if data and "metadata" in data:
            meta = data["metadata"]
            value = meta.get("last", "N/A")
            pchange = meta.get("percChange", "N/A")
            try:
                pchange_f = float(pchange)
                output_lines.append(f"{name:<20} {value:>10} {pchange_f:>+9.2f}%")
            except (ValueError, TypeError):
                output_lines.append(f"{name:<20} {value:>10} {'N/A':>10}")
        else:
            output_lines.append(f"{name:<20} {'N/A':>10} {'N/A':>10}")

    return "\n".join(output_lines)


def fetch_market_summary(nse: NSESession) -> str:
    """Fetch Nifty 50 and Sensex summary."""
    data = nse.get("/api/equity-stockIndices?index=NIFTY%2050")
    if not data or "metadata" not in data:
        return "📊 MARKET SUMMARY: Unavailable"

    meta = data["metadata"]
    output_lines = ["📊 MARKET SUMMARY"]
    output_lines.append(f"  NIFTY 50: {meta.get('last', 'N/A')} ({meta.get('percChange', 'N/A')}%)")
    output_lines.append(f"  Open: {meta.get('open', 'N/A')} | High: {meta.get('high', 'N/A')} | Low: {meta.get('low', 'N/A')}")
    output_lines.append(f"  Prev Close: {meta.get('previousClose', 'N/A')}")

    advances = data.get("advance", {})
    if advances:
        output_lines.append(f"  Advances: {advances.get('advances', 'N/A')} | Declines: {advances.get('declines', 'N/A')} | Unchanged: {advances.get('unchanged', 'N/A')}")

    return "\n".join(output_lines)


def fetch_all_morning_data() -> str:
    """Fetch all morning data and return formatted string."""
    nse = NSESession()

    timestamp = datetime.now().strftime("%d %b %Y, %I:%M %p IST")
    sections = [
        f"🇮🇳 INDIAN MARKET DATA — {timestamp}",
        "=" * 50,
    ]

    logger.info("Fetching market summary...")
    sections.append(fetch_market_summary(nse))
    sections.append("")

    logger.info("Fetching FII/DII data...")
    sections.append(fetch_fii_dii_data(nse))
    sections.append("")

    logger.info("Fetching top gainers/losers...")
    sections.append(fetch_top_gainers_losers(nse))
    sections.append("")

    logger.info("Fetching sector performance...")
    sections.append(fetch_sector_performance(nse))
    sections.append("")

    sections.append("=" * 50)
    sections.append("📋 Copy this entire message and paste to your AI analyst.")

    return "\n".join(sections)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(fetch_all_morning_data())
