from scraper import scrape_genius

urls_to_scrape = [
    {"url": "https://genius.com/Example-song-lyrics", "artist": "Example Artist", "title": "Example Song"}
]

for u in urls_to_scrape:
    scrape_genius(u["url"], artist=u["artist"], title=u["title"])