from crawler.url_manager import URLManager
from crawler.downloader import DownloaderWorker

seed_urls = [
    "https://news.ycombinator.com",
    "https://wikipedia.org",
    "https://github.com"
]


def main():
    # Step 1 → create URL manager
    url_manager = URLManager(seed_urls)

    # Step 2 → seed URLs (if your URLManager doesn't auto-seed)
    url_manager.seed(seed_urls)   # remove if already done in __init__

    workers = []
    max_workers = 2

    # Step 3 → start worker threads
    for _ in range(max_workers):
        worker = DownloaderWorker(url_manager)
        worker.start()
        workers.append(worker)

    # Step 4 → wait until all URLs processed
    url_manager.frontier.join()

    print("Crawling completed. Stopping workers...")

    # Step 5 → send stop signals (sentinel values)
    for _ in range(max_workers):
        url_manager.frontier.put(None)

    # Step 6 → wait for workers to exit
    for worker in workers:
        worker.join()

    print("All workers stopped successfully.")


if __name__ == "__main__":
    main()