import os
import requests
import urllib.request
from rich.console import Console

console = Console()

def download_broll(keyword: str, output_path: str, orientation: str = "portrait"):
    """
    Search and download a free stock video from Pexels based on the keyword.
    Orientation can be 'portrait' (9:16) or 'landscape' (16:9).
    """
    api_key = os.environ.get("PEXELS_API_KEY")
    if not api_key:
        console.print("[yellow]Warning: PEXELS_API_KEY not found. Skipping B-Roll generation.[/yellow]")
        return False
        
    url = f"https://api.pexels.com/videos/search?query={keyword}&per_page=1&orientation={orientation}"
    headers = {"Authorization": api_key}
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        if not data.get('videos'):
            console.print(f"[yellow]No B-Roll found for keyword: '{keyword}'[/yellow]")
            return False
            
        video_data = data['videos'][0]
        video_files = video_data.get('video_files', [])
        
        if not video_files:
            return False
            
        # Get the highest quality HD mp4 file
        target_file = None
        for vf in video_files:
            if vf['file_type'] == 'video/mp4' and vf['quality'] == 'hd':
                target_file = vf
                break
                
        # Fallback to any mp4
        if not target_file:
            target_file = video_files[0]
            
        video_url = target_file['link']
        
        # Download the file using requests with the same headers to prevent 403 Forbidden
        with requests.get(video_url, headers=headers, stream=True) as r:
            r.raise_for_status()
            with open(output_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
                    
        return True
        
    except requests.exceptions.RequestException as e:
        console.print(f"[bold red]Pexels API Error:[/] {e}")
        return False
    except Exception as e:
        console.print(f"[bold red]Failed to download B-Roll:[/] {e}")
        return False
