import os
import requests
import pathlib
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("API_KEY")


# The data fetcher
def fetch_news(company: str, api_key: str):
    # We create a local save file for our data
    cache_file = pathlib.Path(f"{company}_cache.json")

    # If a file exists, we use it
    if cache_file.exists():
        print(f"Loading {company} from our cache")
        return json.loads(cache_file.read_text(encoding="utf-8"))

    print(f"Fetching {company} from the internet...")
    # Next we use the /everything endpoint and sort by popularity
    url = f"https://newsapi.org/v2/everything?q={company}&sortBy=popularity&language=en&apiKey={api_key}"
    response = requests.get(url)
    data = response.json()

    if data.get("status") == "ok":
        articles = data.get("articles", [])
        # save the data in to our cache file for next time
        cache_file.write_text(json.dumps(articles, indent=2), encoding="utf-8")
        return articles
    else:
        print(f"Opps! Something went wrong with {company}: {data.get('message')}")
        return []


# Markdown Creator
def create_markdown(company: str, articles: list):
    md_file = pathlib.Path(f"{company}_articles.md")
    content = f"# Popular Articles for {company}\n\n"

    for article in articles:
        title = article.get("title", "No Title")
        source = article.get("source", "No Source")
        published_at = article.get("publishedAt", "Unknown Source")
        body = article.get("content", "No Content available")

        # Making computer's date format readable for humans
        if published_at:
            date_object = datetime.strptime(published_at, "%Y-%m-%dT%H:%M:%SZ")
            formatted_date = date_object.strftime("%B %d, %Y at %I:%M%p")
        else:
            formatted_date = "Unknown Date"

        # Assembling the makedown text
        content += f"## {title}\n"
        content += f"**Source:** {source} | **Published:** {formatted_date}\n\n"
        content += f"{body}\n\n"
        content += "---\n\n"

    md_file.write_text(content, encoding="utf-8")
    print(f"Created {md_file} successfully")

if __name__ == "__main__":
    API_KEY = API_KEY
    companies = ["Apple", "Microsoft", "Exxon", "Shell", "Walmart"]

    for company in companies:
        articles = fetch_news(company, API_KEY)
        # We slice the list to just get the top 10 articles so that the file isn't massive
        create_markdown(company, articles[:10])
