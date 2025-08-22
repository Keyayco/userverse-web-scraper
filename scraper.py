import os
import requests
import sqlite3
from bs4 import BeautifulSoup

# Get your Genius API token from environment variable
GENIUS_API_TOKEN = os.getenv("GENIUS_API_TOKEN")

BASE_URL = "https://api.genius.com"
HEADERS = {"Authorization": f"Bearer {GENIUS_API_TOKEN}"}

# Add browser headers to avoid 403 on lyric pages
BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/115.0 Safari/537.36"
    )
}

# ---------- NEW: Setup SQLite ----------
DB_FILE = "scraped_data.db"
conn = sqlite3.connect(DB_FILE)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS lyrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    artist TEXT,
    title TEXT,
    url TEXT,
    lyrics TEXT
)
""")
conn.commit()
# ---------------------------------------


def fetch_lyrics_from_api(artist, title):
    search_url = BASE_URL + "/search"
    params = {"q": f"{artist} {title}"}
    response = requests.get(search_url, headers=HEADERS, params=params)
    response.raise_for_status()

    data = response.json()
    hits = data["response"]["hits"]

    if not hits:
        print(f"No results found for {artist} - {title}")
        return None, None

    # Try each hit until valid lyrics found
    for hit in hits:
        song_info = hit["result"]
        song_url = song_info["url"]

        # Check if primary artist matches the one we want
        primary_artist = song_info["primary_artist"]["name"].lower()
        if artist.lower() not in primary_artist:
            continue  # skip if not the right artist

        # Scrape lyrics from the page
        lyrics = scrape_lyrics_from_page(song_url)

        if lyrics and lyrics.strip():
            return lyrics, song_url

    print(f"No valid lyrics found for {artist} - {title}")
    return None, None


def scrape_lyrics_from_page(url):
    page = requests.get(url, headers=BROWSER_HEADERS)
    page.raise_for_status()

    soup = BeautifulSoup(page.text, "html.parser")
    lyrics_divs = soup.find_all("div", {"data-lyrics-container": "true"})
    lyrics = "\n".join([div.get_text(separator="\n") for div in lyrics_divs])

    return lyrics


def save_lyrics(artist, title):
    lyrics, url = fetch_lyrics_from_api(artist, title)
    if not lyrics:
        return

    # Save to TXT file
    filename = f"{artist}-{title}.txt".replace(" ", "_").lower()
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"{artist} - {title}\n")
        f.write(f"Source: {url}\n\n")
        f.write(lyrics)

    # ---------- NEW: Save to DB ----------
    cur.execute(
        "INSERT INTO lyrics (artist, title, url, lyrics) VALUES (?, ?, ?, ?)",
        (artist, title, url, lyrics)
    )
    conn.commit()
    # -------------------------------------

    print(f"✅ Saved lyrics to {filename} and database")


if __name__ == "__main__":
    songs = [
        {"artist": "Dreamville", "title": "Costa Rica"},
        {"artist": "Eminem", "title": "Lose Yourself"},
    ]

    for song in songs:
        save_lyrics(song["artist"], song["title"])

    conn.close()