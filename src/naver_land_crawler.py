import requests
import time
import json
import logging
from typing import List, Dict, Optional

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class NaverLandCrawler:
    # Using new.land.naver.com API endpoints
    BASE_URL = "https://new.land.naver.com/api"
    SEARCH_URL = "https://new.land.naver.com/api/search"

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Referer": "https://new.land.naver.com/",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def _make_request(self, url: str, params: Optional[Dict] = None) -> Optional[Dict]:
        try:
            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                try:
                    return response.json()
                except json.JSONDecodeError:
                    logger.error(f"Failed to decode JSON from {url}")
                    logger.debug(f"Response text snippet: {response.text[:200]}")
                    return None
            elif response.status_code == 429:
                logger.warning("Rate limit exceeded (429). Waiting for 60 seconds...")
                time.sleep(60)
                return self._make_request(url, params)
            else:
                logger.error(f"Request failed with status code {response.status_code}: {url}")
                return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Request exception: {e}")
            return None

    def search_complex(self, keyword: str) -> List[Dict]:
        """
        Searches for a complex by keyword.
        Returns a list of dictionaries with 'complexNo' and 'complexName'.
        """
        params = {"keyword": keyword}
        data = self._make_request(self.SEARCH_URL, params)
        if not data:
             return []

        results = []
        # Attempt to parse known structures
        if 'complexes' in data:
            for item in data['complexes']:
                results.append({
                    'complexNo': item.get('complexNo'),
                    'complexName': item.get('complexName'),
                    'address': item.get('cortarAddress', '') + ' ' + item.get('detailAddress', ''),
                })
        else:
             logger.warning(f"Unknown search response structure. Keys: {list(data.keys())}")
             # If strict parsing fails, return raw data if it looks like a list
             if isinstance(data, list):
                 return data

        return results

    def get_complex_info(self, complex_no: str) -> Optional[Dict]:
        url = f"{self.BASE_URL}/complexes/{complex_no}"
        return self._make_request(url)

    def get_article_list(self, complex_no: str, trade_type: str = 'A1') -> List[Dict]:
        """
        Fetches the list of articles for a given complex.
        trade_type: 'A1' (Sale), 'B1' (Jeonse), 'B2' (Monthly Rent)
        """
        url = f"{self.BASE_URL}/articles/complex/{complex_no}"
        params = {
            "realEstateType": "APT",
            "tradeType": trade_type,
            "tag": "COMPLEX",
            "rentPriceMin": 0,
            "rentPriceMax": 900000000,
            "priceMin": 0,
            "priceMax": 900000000,
            "areaMin": 0,
            "areaMax": 900000000,
            "oldBuildYears": "",
            "recentlyBuildYears": "",
            "minHouseHoldCount": "",
            "maxHouseHoldCount": "",
            "showArticle": "false",
            "sameAddressGroup": "false",
            "minMaintenanceCost": "",
            "maxMaintenanceCost": "",
            "priceType": "RETAIL",
            "from": "complex",
            "page": 1
        }

        all_articles = []
        max_pages = 5 # Safety limit

        while params['page'] <= max_pages:
            data = self._make_request(url, params)
            if not data:
                break

            # Check for article list
            articles = []
            if isinstance(data, list):
                articles = data
            elif isinstance(data, dict):
                if 'articleList' in data:
                    articles = data['articleList']
                elif 'articles' in data:
                    articles = data['articles']
                elif 'body' in data: # Some APIs wrap in body
                    articles = data['body']

            if not articles:
                break

            all_articles.extend(articles)
            logger.info(f"Fetched page {params['page']} with {len(articles)} articles.")

            params['page'] += 1
            time.sleep(1) # Be nice

        return all_articles
