import unittest
from unittest.mock import MagicMock, patch
import json
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../src'))
from naver_land_crawler import NaverLandCrawler

class TestNaverLandCrawler(unittest.TestCase):
    def setUp(self):
        self.crawler = NaverLandCrawler()

    @patch('requests.Session.get')
    def test_search_complex(self, mock_get):
        # Mock search response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "complexes": [
                {
                    "complexNo": "12345",
                    "complexName": "Test Complex",
                    "cortarAddress": "Seoul",
                    "detailAddress": "Gangnam"
                }
            ]
        }
        mock_get.return_value = mock_response

        results = self.crawler.search_complex("Test")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['complexNo'], "12345")
        self.assertEqual(results[0]['complexName'], "Test Complex")

    @patch('requests.Session.get')
    def test_get_article_list(self, mock_get):
        # Mock article list response
        mock_response = MagicMock()
        mock_response.status_code = 200
        # First call returns items, second call returns empty list to stop loop
        mock_response_1 = MagicMock()
        mock_response_1.status_code = 200
        mock_response_1.json.return_value = {
            "articleList": [
                {
                    "articleNo": "111",
                    "articleName": "Apt 101",
                    "tradePrice": 100000
                }
            ]
        }

        mock_response_2 = MagicMock()
        mock_response_2.status_code = 200
        mock_response_2.json.return_value = {
            "articleList": []
        }

        mock_get.side_effect = [mock_response_1, mock_response_2]

        articles = self.crawler.get_article_list("12345")
        self.assertEqual(len(articles), 1)
        self.assertEqual(articles[0]['articleNo'], "111")

    @patch('requests.Session.get')
    def test_pagination_limit(self, mock_get):
        # Mock response for multiple calls
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "articleList": [{"id": 1}] # Always return 1 article
        }
        mock_get.return_value = mock_response

        # Call get_article_list, it should stop after 5 pages as per our safety limit
        articles = self.crawler.get_article_list("12345")
        self.assertEqual(len(articles), 5)
        self.assertEqual(mock_get.call_count, 5)

if __name__ == '__main__':
    unittest.main()
