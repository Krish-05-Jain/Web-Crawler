import os
import threading
import requests
from urllib.parse import urlparse
from hashlib import md5


class DownloaderWorker(threading.Thread):
    """
    Worker thread responsible for:

    - fetching HTML
    - saving pages
    - notifying URLManager when done
    """

    def __init__(self, url_manager, storage_path="html_files", timeout=3):
        super().__init__()
        self.url_manager = url_manager
        self.storage_path = storage_path
        self.timeout = timeout
        self.daemon = True  # allows clean program exit

        os.makedirs(self.storage_path, exist_ok=True)

        # session reuse = faster connections
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "ConcurrentCrawler/1.0"
        })

    # -------------------------
    # THREAD ENTRY POINT
    # -------------------------
    def run(self):
        while True:
            url = self.url_manager.get_url()

            if url is None:
                self.url_manager.task_done()
                break

            try:
                html = self.fetch(url)
                if html:
                    self.save_page(url, html)

            finally:
                self.url_manager.task_done()

    # -------------------------
    # FETCH PAGE
    # -------------------------
    def fetch(self, url):
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response.text

        except requests.exceptions.Timeout:
            print(f"[Timeout] {url}")

        except requests.exceptions.HTTPError as e:
            print(f"[HTTP Error] {url} → {e}")

        except requests.exceptions.RequestException as e:
            print(f"[Request Failed] {url} → {e}")

        return None

    # -------------------------
    # SAVE PAGE
    # -------------------------
    def save_page(self, url, html):
        """
        Save page with unique filename.
        Avoids overwrite collisions.
        """

        parsed = urlparse(url)
        domain = parsed.netloc.replace("www.", "")

        # unique filename using hash
        unique_id = md5(url.encode()).hexdigest()[:8]
        filename = f"{domain}_{unique_id}.html"

        filepath = os.path.join(self.storage_path, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)

        print(f"[Saved] {filename}")