# File: async_crawler.py

import asyncio
import re
from collections import deque, defaultdict
from urllib.parse import urljoin, urlparse, unquote

import aiohttp
from aiohttp_retry import RetryClient, ExponentialRetry
from bs4 import BeautifulSoup

# --- Configuration ---
CONCURRENT_REQUESTS = 15  # Max number of concurrent requests
REQUEST_TIMEOUT = 10      # Seconds to wait for a response
CRAWL_LIMIT = 100         # Max number of pages to crawl
MAX_DEPTH = 3             # Max link depth to follow

# --- Helper Functions ---

def normalize_url(url: str) -> str:
    """Normalizes a URL to a canonical form to avoid crawling duplicates."""
    try:
        parsed = urlparse(url)
        scheme = parsed.scheme.lower()
        netloc = parsed.netloc.lower()

        if (scheme == 'http' and netloc.endswith(':80')) or \
           (scheme == 'https' and netloc.endswith(':443')):
            netloc = netloc.rsplit(':', 1)[0]
        
        path = unquote(parsed.path)
        
        normalized = f"{scheme}://{netloc}{path}"
        if parsed.query:
            normalized += f"?{parsed.query}"
        return normalized
    except Exception:
        return url

# --- Main Crawler Class ---

class AsyncCrawler:
    def __init__(self, start_url: str):
        self.start_url = normalize_url(start_url)
        self.base_domain = urlparse(self.start_url).netloc
        self.queue = deque([(self.start_url, 0)])
        self.visited = {self.start_url}
        self.discovered_params = defaultdict(set)
        self.crawled_count = 0
        self.semaphore = asyncio.Semaphore(CONCURRENT_REQUESTS)

    async def fetch(self, session: RetryClient, url: str):
        """Performs a single HTTP GET request with rate limiting and retries."""
        async with self.semaphore:
            print(f"  -> Fetching: {url}")
            headers = {'User-Agent': 'AdvancedAsyncCrawler/1.0'}
            try:
                # The RetryClient will handle 429s and other transient errors
                async with session.get(url, timeout=REQUEST_TIMEOUT, headers=headers) as response:
                    return await response.text(), response.status
            except asyncio.TimeoutError:
                print(f"  [❌] Timeout error for {url}")
            except aiohttp.ClientError as e:
                print(f"  [❌] Client error for {url}: {e}")
            return None, None

    def process_html(self, html: str, url: str, depth: int):
        """Parses HTML to find links and form parameters."""
        soup = BeautifulSoup(html, 'html.parser')

        # Find form parameters
        for form in soup.find_all('form'):
            for inp in form.find_all(['input', 'textarea', 'select']):
                name = inp.get('name')
                if name:
                    self.discovered_params[name].add(url)
        
        # Find new links to crawl if within depth limit
        if depth < MAX_DEPTH:
            for a_tag in soup.find_all('a', href=True):
                link = urljoin(url, a_tag['href'])
                normalized_link = normalize_url(link)
                
                # Check if link is on the same domain and not visited
                if urlparse(normalized_link).netloc == self.base_domain and normalized_link not in self.visited:
                    self.visited.add(normalized_link)
                    if len(self.visited) < CRAWL_LIMIT:
                        self.queue.append((normalized_link, depth + 1))

    async def crawl_page(self, session: RetryClient, url: str, depth: int):
        """Handles the crawling logic for a single page."""
        self.crawled_count += 1
        print(f"\n[{self.crawled_count}/{CRAWL_LIMIT}] Depth:{depth} Crawling: {url}")

        html, status = await self.fetch(session, url)
        
        if html and status == 200:
            # 1. Check URL for query parameters
            query = urlparse(url).query
            if query:
                for param in query.split('&'):
                    key = param.split('=')[0]
                    if key:
                        self.discovered_params[key].add(url)
            
            # 2. Process HTML for links and form inputs
            self.process_html(html, url, depth)

    async def run(self):
        """Main entry point to start the crawling process."""
        print(f"🚀 Starting async crawl on: {self.start_url}")
        print(f"🎯 Concurrency: {CONCURRENT_REQUESTS} | Crawl Limit: {CRAWL_LIMIT} pages | Max Depth: {MAX_DEPTH}")
        print("--------------------------------------------------")

        # Configure retry logic for session
        # This will automatically handle 429s and other server errors
        retry_options = ExponentialRetry(
            attempts=3,
            start_timeout=1,
            max_timeout=30,
            statuses={500, 502, 503, 504, 429} # Status codes to retry on
        )
        
        async with aiohttp.ClientSession() as session:
            retry_client = RetryClient(session, retry_options=retry_options)
            
            while self.queue and self.crawled_count < CRAWL_LIMIT:
                tasks = []
                # Create a batch of tasks to run concurrently
                while self.queue and len(tasks) < CONCURRENT_REQUESTS:
                    url, depth = self.queue.popleft()
                    task = asyncio.create_task(self.crawl_page(retry_client, url, depth))
                    tasks.append(task)
                
                # Run the batch of tasks
                await asyncio.gather(*tasks)

        self.generate_report()

    def generate_report(self):
        """Prints the final summary of discovered parameters."""
        print("\n==================================================")
        print("🏁 Crawl Finished! Final Report:")
        print("==================================================")
        
        if not self.discovered_params:
            print("\nNo parameters were discovered.")
            return

        print(f"\nDiscovered {len(self.discovered_params)} unique parameter names:\n")
        for param, urls in sorted(self.discovered_params.items()):
            print(f"  - Parameter: '{param}'")
            # Print up to 3 example URLs where it was found
            example_url = next(iter(urls))
            print(f"    -> Found at: {example_url}")
            if len(urls) > 1:
                print(f"    -> ... and {len(urls) - 1} other location(s)")


async def main():
    target_url = input("Enter the full URL to start crawling (e.g., https://example.com): ")
    if target_url:
        if not urlparse(target_url).scheme:
            target_url = "https://" + target_url
        
        crawler = AsyncCrawler(start_url=target_url)
        await crawler.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[!] Crawl interrupted by user.")