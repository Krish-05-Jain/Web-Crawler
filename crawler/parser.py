# concurrent_web_crawler/parser/parser.py

from bs4 import BeautifulSoup
from crawler.crawler_utils import CrawlerUtils


class Parser:
    """
    Extracts links from HTML and feeds them back to URLManager.
    """

    def __init__(self, url_manager):
        self.url_manager = url_manager

    # -------------------------
    # EXTRACT LINKS
    # -------------------------
    def extract_links(self, base_url, html):
        """
        Extract all <a href=""> links from page.
        """

        soup = BeautifulSoup(html, "html.parser")

        for tag in soup.find_all("a", href=True):
            raw_link = tag.get("href")

            normalized = CrawlerUtils.normalize_url(base_url, raw_link)

            if not normalized:
                continue

            if CrawlerUtils.is_valid_url(normalized):
                self.url_manager.add_url(normalized)