import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


def extract_webpage_text(url):
    parsed_url = urlparse(url)

    # Accept only HTTP/HTTPS URLs with a hostname.
    if (
        parsed_url.scheme not in ("http", "https")
        or not parsed_url.hostname
        or parsed_url.username
        or parsed_url.password
    ):
        raise ValueError("Error: The URL entered was invalid, please ensure that you are entering a valid URL! ")

    response = requests.get(
        url,
        timeout=10,
        headers={"User-Agent": "WatcherPrototype/1.0"},
        allow_redirects=False
    )

    response.raise_for_status()

    # Only process HTML pages.
    content_type = response.headers.get("Content-Type", "")
    if "text/html" not in content_type.lower():
        raise ValueError("The URL did not return an HTML page.")

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove elements that usually aren't article content.
    for element in soup(["script", "style", "nav", "footer"]):
        element.decompose()

    text = soup.get_text(separator=" ", strip=True)

    word_count = len(text.split())

    print(f" Official word count extracted {word_count}")
    print("Meets min: ", word_count >= text[:20000])

    if not text:
        raise ValueError("No readable text was found.")

    return text[:20000]
