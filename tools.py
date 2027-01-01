from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv
from rich import print

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str) -> str:
    """
    Search the web for relevant information based on the given query.

    Returns:
        str: A list of search results, where each result contains:
            - title: The title of the webpage.
            - url: The direct URL of the webpage.
            - snippet: A short description or summary of the webpage content.

    Use this tool to find relevant sources and information for research.
    """
    results = tavily.search(query=query, max_results=5)

    out = []

    for r in results['results']:
        out.append(f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'] [:300]}\n")

    return "\n----\n".join(out)
    
@tool
def scrape_url(url: str) -> str:
    """
    Scrape a webpage from the given URL and extract its clean,
    readable text content for in-depth research and analysis.

    Args:
        url (str): The URL of the webpage to scrape.

    Returns:
        str: Cleaned webpage text content (up to 3000 characters),
        with unnecessary elements such as scripts, styles, navigation
        menus, and footers removed.

    Use this tool when you need to read and analyze the full content
    of a webpage returned by the web_search tool.

    If scraping fails, returns an error message describing the issue.
    """
    try:
        resp = requests.get(url, timeout=8, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        return soup.get_text(separator=" ", strip=True)[:3000]
    except Exception as e:
        return f"Could not scrape URL: {str(e)}"

