# Naver Real Estate Crawler

A Python tool to crawl real estate listing information from Naver Land (new.land.naver.com / fin.land.naver.com).

## Features

-   **Search Complexes**: Find apartment complexes by name (e.g., "잠실 엘스").
-   **Fetch Listings**: Get current listings (sales, jeonse, monthly rent) for a specific complex.
-   **CSV Export**: Save the data to a CSV file for analysis.

## Prerequisites

-   Python 3.8+
-   `pip` package manager

## Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/your-username/naver-land-crawler.git
    cd naver-land-crawler
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

### Command Line Interface

Run the tool using `src/main.py`.

**Search for a complex and fetch listings:**

```bash
python src/main.py --keyword "잠실 엘스"
```

This will search for "잠실 엘스", list matching complexes, and ask you to select one. Then it will fetch the listings and save them to `result.csv`.

**Fetch listings directly by Complex ID:**

If you already know the Complex ID (e.g., `12345`):

```bash
python src/main.py --complex-id 12345
```

**Specify output file:**

```bash
python src/main.py --complex-id 12345 --output my_data.csv
```

**Specify trade type:**

-   `A1`: Sale (매매) - Default
-   `B1`: Jeonse (전세)
-   `B2`: Monthly Rent (월세)

```bash
python src/main.py --keyword "반포 자이" --trade-type B1
```

## Troubleshooting

### Rate Limiting (429 Errors) or Blocking

Naver Real Estate has strict bot protection. If you encounter errors or get blocked:

1.  **Run Locally**: This script is best run on your local machine with a residential IP. Cloud environments (like AWS, GCP, or online IDEs) are often blocked.
2.  **Slow Down**: The script has built-in delays, but you might need to increase them if you are making many requests.
3.  **VPN/Proxy**: If your IP is blocked, try using a VPN or a proxy service.
4.  **Browser Automation**: If the API approach fails completely, you might need to switch to a browser automation tool like Playwright (partially implemented but not fully utilized in this version) to mimic a real user more closely.

## Disclaimer

This tool is for educational purposes only. Crawling data from Naver Real Estate may violate their Terms of Service. Use it responsibly and at your own risk.
