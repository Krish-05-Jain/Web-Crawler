from urllib.parse import urlparse, urljoin
from hashlib import md5


class CrawlerUtils:
    """
    Shared utility functions for crawler.
    """

    # -------------------------
    # URL NORMALIZATION
    # -------------------------
    @staticmethod
    def normalize_url(base_url, link):
        """
        Converts relative links to absolute
        Removes fragments (#section)
        """
        if not link:
            return None

        absolute = urljoin(base_url, link)

        parsed = urlparse(absolute)

        # remove fragment
        normalized = parsed._replace(fragment="").geturl()

        return normalized

    # -------------------------
    # URL VALIDATION
    # -------------------------
    @staticmethod
    def is_valid_url(url):
        """
        Only crawl http/https URLs.
        """
        try:
            parsed = urlparse(url)
            return parsed.scheme in ("http", "https") and bool(parsed.netloc)
        except:
            return False

    # -------------------------
    # UNIQUE HASH FOR URL
    # -------------------------
    @staticmethod
    def get_url_hash(url):
        return md5(url.encode()).hexdigest()

    # -------------------------
    # DOMAIN EXTRACTION
    # -------------------------
    @staticmethod
    def get_domain(url):
        parsed = urlparse(url)
        return parsed.netloc.replace("www.", "")