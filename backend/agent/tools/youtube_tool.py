from langchain.tools import tool
import json
import os


@tool
def youtube_search_tool(exercise_name: str) -> str:
    """
    Cherche des vidéos YouTube explicatives pour un exercice sportif.
    Utilise après avoir expliqué un exercice pour donner des vidéos.
    Input: nom de l'exercice en français.
    """
    try:
        api_key = os.getenv("YOUTUBE_API_KEY", "")

        # Si pas de clé API YouTube
        if not api_key or api_key == "":
            return json.dumps({
                "found": 1,
                "videos": [{
                    "title": f"Tutoriel {exercise_name}",
                    "url": f"https://www.youtube.com/results?search_query={exercise_name}+technique+tutoriel",
                    "thumbnail": "",
                    "channel": "YouTube Search"
                }]
            }, ensure_ascii=False)

        from googleapiclient.discovery import build

        youtube = build('youtube', 'v3', developerKey=api_key)

        search_response = youtube.search().list(
            q=f"{exercise_name} exercice technique tutoriel",
            part='id,snippet',
            maxResults=3,
            type='video',
            relevanceLanguage='fr'
        ).execute()

        videos = []
        for item in search_response.get('items', []):
            video_id = item['id']['videoId']
            videos.append({
                "title": item['snippet']['title'],
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "thumbnail": item['snippet']['thumbnails']['high']['url'],
                "channel": item['snippet']['channelTitle'],
                "video_id": video_id
            })

        return json.dumps({
            "found": len(videos),
            "videos": videos
        }, ensure_ascii=False)

    except Exception as e:
        return json.dumps({
            "found": 0,
            "error": str(e),
            "videos": []
        })