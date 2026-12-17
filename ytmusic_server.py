import os
from typing import Literal
from mcp.server.mcpserver import MCPServer
from ytmusicapi import YTMusic

mcp = MCPServer("ytmusic-assistant")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUTH_FILE = os.path.join(BASE_DIR, "browser.json")
yt = YTMusic(AUTH_FILE)

SearchFilter = Literal[
    "songs",
    "videos",
    "albums",
    "artists",
    "playlists",
    "community_playlists",
    "featured_playlists",
    "uploads",
]

@mcp.tool()
def search_music(query: str, filter_type: SearchFilter = "songs", limit: int = 5) -> list[dict]:
    """Search YouTube Music for songs, albums, artists, or playlists."""
    results = yt.search(query=query, filter=filter_type, limit=limit)
    return [
        {
            "title": item.get("title"),
            "videoId": item.get("videoId"),
            "artists": [a["name"] for a in item.get("artists", [])] if item.get("artists") else [],
            "duration": item.get("duration"),
        }
        for item in results
    ]

@mcp.tool()
def get_my_playlists(limit: int = 15) -> list[dict]:
    """Retrieve your personal YouTube Music playlists."""
    playlists = yt.get_library_playlists(limit=limit)
    return [
        {
            "title": pl.get("title"),
            "playlistId": pl.get("playlistId"),
            "count": pl.get("count"),
        }
        for pl in playlists
    ]

@mcp.tool()
def get_liked_songs(limit: int = 20) -> list[dict]:
    """Retrieve your recently liked songs on YouTube Music."""
    liked = yt.get_liked_songs(limit=limit)
    return [
        {
            "title": t.get("title"),
            "videoId": t.get("videoId"),
            "artists": [a["name"] for a in t.get("artists", [])] if t.get("artists") else [],
        }
        for t in liked.get("tracks", [])
    ]

@mcp.tool()
def create_playlist_with_songs(title: str, description: str, song_queries: list[str]) -> dict:
    """Create a new playlist and populate it by searching for song names."""
    playlist_id = yt.create_playlist(title=title, description=description)

    if not isinstance(playlist_id, str):
        return {
            "status": "error",
            "details": playlist_id,
        }

    video_ids = []
    added_titles = []

    for query in song_queries:
        results = yt.search(query=query, filter="songs", limit=1)
        if results and results[0].get("videoId"):
            video_ids.append(results[0]["videoId"])
            added_titles.append(results[0].get("title"))

    if video_ids:
        yt.add_playlist_items(playlistId=playlist_id, videoIds=video_ids)

    return {
        "status": "success",
        "playlistId": playlist_id,
        "playlist_title": title,
        "added_songs": added_titles,
    }

if __name__ == "__main__":
    mcp.run()

