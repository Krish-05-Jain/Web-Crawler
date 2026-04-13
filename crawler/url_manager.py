# concurrent_web_crawler/url_manager/url_manager.py

from queue import Queue, Empty
import threading
from urllib.parse import urlparse, urlunparse, urljoin


class URLManager:
    """
    Responsible for:
    - managing URL frontier (queue)
    - tracking visited URLs
    - URL normalization
    - URL validation
    - thread-safe operations
    """

    def __init__(self, seed_urls=None, maxsize=0):
        """
        seed_urls: list[str]
        maxsize: queue size limit (0 = infinite)
        """

        self.frontier = Queue(maxsize=maxsize)
        self.visited = set()

        # use RLock for nested locking if needed
        self.lock = threading.RLock()

        if seed_urls:
            self.seed(seed_urls)

    # -------------------------
    # SEEDING
    # -------------------------
    def seed(self, seed_urls):
        """Add initial URLs to crawl."""
        for url in seed_urls:
            self.add_url(url)

    # -------------------------
    # URL NORMALIZATION
    # -------------------------
    def normalize_url(self, url, base_url=None):
        """
        Normalize URL to avoid duplicates.

        Steps:
        - resolve relative URLs
        - remove fragments (#section)
        - lowercase scheme + domain
        """

        if base_url:
            url = urljoin(base_url, url)

        parsed = urlparse(url)

        # ignore fragments
        parsed = parsed._replace(fragment="")

        # normalize scheme + host
        netloc = parsed.netloc.lower()
        scheme = parsed.scheme.lower()

        return urlunparse(parsed._replace(netloc=netloc, scheme=scheme))

    # -------------------------
    # URL VALIDATION
    # -------------------------
    def is_valid_url(self, url):
        """
        Basic URL validation.
        Accept only http/https.
        """

        try:
            parsed = urlparse(url)
            return parsed.scheme in ("http", "https") and bool(parsed.netloc)
        except Exception:
            return False

    # -------------------------
    # ADD URL (THREAD SAFE)
    # -------------------------
    def add_url(self, url, base_url=None):
        """
        Add URL to queue if:
        - valid
        - not visited
        """

        normalized = self.normalize_url(url, base_url)

        if not self.is_valid_url(normalized):
            return False

        with self.lock:
            if normalized in self.visited:
                return False

            self.visited.add(normalized)
            self.frontier.put(normalized)
            return True

    # -------------------------
    # GET URL FOR WORKERS
    # -------------------------
    def get_url(self, timeout=3):
        """
        Worker threads call this.
        Returns next URL to crawl.
        """

        try:
            return self.frontier.get(timeout=timeout)
        except Empty:
            return None

    # -------------------------
    # MARK COMPLETE
    # -------------------------
    def task_done(self):
        """Signal queue task completion."""
        self.frontier.task_done()

    # -------------------------
    # STATUS HELPERS
    # -------------------------
    def queue_size(self):
        return self.frontier.qsize()

    def visited_count(self):
        return len(self.visited)

    def is_empty(self):
        return self.frontier.empty()