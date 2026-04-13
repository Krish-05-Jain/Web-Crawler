# concurrent_web_crawler/indexer/indexer.py

import threading
from crawler.crawler_utils import CrawlerUtils


class Indexer:
    """
    Stores crawled pages and metadata.
    Thread-safe.
    """

    def __init__(self):
        self.index = {}
        self.lock = threading.Lock()

    # -------------------------
    # STORE PAGE
    # -------------------------
    def store(self, url, html):
        """
        Store page content + metadata.
        """

        url_hash = CrawlerUtils.get_url_hash(url)

        data = {
            "url": url,
            "length": len(html),
            "content": html
        }

        with self.lock:
            self.index[url_hash] = data

    # -------------------------
    # GET PAGE
    # -------------------------
    def get(self, url):
        url_hash = CrawlerUtils.get_url_hash(url)
        return self.index.get(url_hash)

    # -------------------------
    # STATS
    # -------------------------
    def size(self):
        return len(self.index)