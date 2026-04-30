"""
Búsqueda de videos en YouTube con carátulas usando YouTube Data API.
"""
import requests
from config import AppConfig
from io import BytesIO
from PIL import Image
import customtkinter as ctk
import threading
import urllib.parse


def search_videos(query: str, max_results: int = 6) -> list:
    """
    Busca videos en YouTube y retorna lista de diccionarios con:
    - title: Título del video
    - video_id: ID del video
    - thumbnail: URL de la miniatura (medium)
    - channel: Nombre del canal
    """
    api_key = AppConfig.YOUTUBE_API_KEY
    if not api_key:
        return []

    try:
        # Usar urllib.parse.quote_plus para manejar espacios
        q = urllib.parse.quote_plus(query)
        url = (
            f"https://www.googleapis.com/youtube/v3/search"
            f"?part=snippet&q={q}&type=video&maxResults={max_results}&key={api_key}"
        )
        r = requests.get(url, timeout=8)
        data = r.json()

        # Si no hay resultados, intentar con query sin espacios
        if not data.get('items') and ' ' in query:
            simple_q = query.replace(' ', '')
            q = requests.utils.quote_plus(simple_q)
            url = (
                f"https://www.googleapis.com/youtube/v3/search"
                f"?part=snippet&q={q}&type=video&maxResults={max_results}&key={api_key}"
            )
            r = requests.get(url, timeout=8)
            data = r.json()

        results = []
        for item in data.get('items', []):
            # Verificar que sea un video (no canal)
            item_id = item.get('id', {})
            if not isinstance(item_id, dict) or item_id.get('kind') != 'youtube#video':
                continue
            
            video_id = item_id.get('videoId')
            if not video_id:
                continue
                
            snippet = item.get('snippet', {})
            thumbnails = snippet.get('thumbnails', {})
            thumbnail = thumbnails.get('medium', {}).get('url') or thumbnails.get('default', {}).get('url', '')
            results.append({
                'title': snippet.get('title', 'Sin título'),
                'video_id': video_id,
                'thumbnail': thumbnail,
                'channel': snippet.get('channelTitle', 'Canal desconocido'),
            })
            if len(results) >= max_results:
                break
        return results
    except Exception as e:
        print(f"YouTube search error: {e}")
        return []


def load_thumbnail(url: str):
    """Carga una imagen desde URL y retorna CTkImage."""
    try:
        r = requests.get(url, timeout=5)
        img = Image.open(BytesIO(r.content))
        img = img.resize((120, 90), Image.LANCZOS)
        return ctk.CTkImage(light_image=img, dark_image=img, size=(120, 90))
    except Exception as e:
        print(f"Thumbnail error: {e}")
        return None
