
# Advanced Web Crawler & Parameter Finder

This script is an enhanced web crawler that uses **Breadth-First Search (BFS)** to map out a web application. It performs URL normalization and employs several methods to discover potential URL parameters for security testing.

The parameter discovery techniques include:

  * **HTML Parsing**: Extracts parameters from `<a>`, `<form>`, and other relevant tags.
  * **Basic JavaScript Analysis**: Uses regular expressions to find potential endpoints and parameters within client-side code.
  * **Wayback Machine Integration**: Queries the Wayback Machine for historical URLs associated with the target domain to find legacy parameters.
  * **Parameter Fuzzing**: Actively tests the server with a list of common parameter names to discover hidden or unlinked parameters.

<br>

## ⚠️ Important Disclaimer

This is a powerful script intended strictly for **educational purposes** and **authorized security testing** on systems you own or have explicit permission to test. Unauthorized scanning of websites is illegal and unethical. The authors are not responsible for any misuse or damage caused by this script.

### Active Scanning

The "fuzzing" feature actively sends a large number of requests to the server with guessed parameters. This activity is considered **active scanning**, which can be noisy and may be flagged by Web Application Firewalls (WAFs) or Intrusion Detection Systems (IDS).

### Server Load

This script can place a significant load on a web server, potentially impacting its performance. Use the `crawl_limit` and `max_depth` settings responsibly to avoid causing a Denial of Service (DoS) condition.

### Respect `robots.txt`

This script does not parse or respect `robots.txt` files. For real-world, non-security-testing applications, you should always respect the website's crawling policies.

-----

## 🚀 Getting Started

Follow these steps to set up and run the script.

### Prerequisites

  * Python 3.8+
  * `pip` package manager

### Installation & Usage

1.  **Clone the repository**

    ```bash
    git clone https://github.com/anandumdas/async-crawler.git
    cd async-crawler
    ```

2.  **Install dependencies**

    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the script**
    Provide a target URL to begin the scan.

    ```bash
    python3 async_crawler.py --url https://example.com
    ```

-----

## 🛠️ Configuration

You can modify the script's behavior by adjusting the following parameters within `async_crawler.py`:

  * `max_depth`: The maximum depth the crawler will go from the starting URL.
  * `crawl_limit`: The total number of unique URLs to crawl.
  * `FUZZ_WORDLIST`: The path to the wordlist file used for parameter fuzzing.
