import argparse
import sys
import os
import pandas as pd

# Ensure we can import naver_land_crawler
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from naver_land_crawler import NaverLandCrawler

def main():
    parser = argparse.ArgumentParser(description="Naver Real Estate Crawler")
    parser.add_argument("--keyword", type=str, help="Search keyword (e.g., '잠실 엘스')")
    parser.add_argument("--complex-id", type=str, help="Complex ID (e.g., '12345')")
    parser.add_argument("--trade-type", type=str, default="A1", help="Trade type (A1: Sale, B1: Jeonse, B2: Monthly)")
    parser.add_argument("--output", type=str, default="result.csv", help="Output CSV file path")

    args = parser.parse_args()

    crawler = NaverLandCrawler()

    complex_no = args.complex_id

    if args.keyword and not complex_no:
        print(f"Searching for '{args.keyword}'...")
        results = crawler.search_complex(args.keyword)

        if not results:
            print("No complex found.")
            sys.exit(1)

        print(f"Found {len(results)} complexes:")
        for i, res in enumerate(results):
             name = res.get('complexName', 'Unknown')
             cid = res.get('complexNo', 'Unknown')
             addr = res.get('address', '')
             print(f"{i+1}. {name} (ID: {cid}) - {addr}")

        try:
            choice = input("Select a complex by number (0 to cancel): ")
            if not choice.isdigit():
                 print("Invalid input.")
                 sys.exit(1)
            choice = int(choice)
            if choice > 0 and choice <= len(results):
                complex_no = results[choice-1].get('complexNo')
            else:
                print("Cancelled.")
                sys.exit(0)
        except ValueError:
            print("Invalid input.")
            sys.exit(1)

    if not complex_no:
        print("Please provide --complex-id or use --keyword to search.")
        sys.exit(1)

    print(f"Fetching articles for Complex ID: {complex_no} (Type: {args.trade_type})")
    try:
        articles = crawler.get_article_list(complex_no, args.trade_type)

        if articles:
            print(f"Found {len(articles)} articles.")
            df = pd.DataFrame(articles)
            # Select useful columns if possible, but dumping all is safer for now
            # Common columns: articleNo, articleName, tradePrice, areaName, floorInfo
            columns_to_save = [col for col in ['articleNo', 'articleName', 'tradePrice', 'rentPrice', 'areaName', 'floorInfo', 'direction', 'confirmYmd'] if col in df.columns]
            if columns_to_save:
                df = df[columns_to_save]

            df.to_csv(args.output, index=False, encoding='utf-8-sig')
            print(f"Saved to {args.output}")
        else:
            print("No articles found.")
    except Exception as e:
        print(f"Error fetching articles: {e}")

if __name__ == "__main__":
    main()
