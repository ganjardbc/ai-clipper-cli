import os
import subprocess
from rich.console import Console

console = Console()

def get_bgm_file(genre: str, assets_dir: str = "assets/bgm") -> str:
    """Gets or downloads a background music track based on the genre."""
    if not genre or genre == "None":
        return None
        
    os.makedirs(assets_dir, exist_ok=True)
    
    # Map genres to YouTube search queries for royalty-free music
    search_queries = {
        "Chill/Lofi": "ytsearch1: lofi hip hop background music no copyright",
        "Epic/Motivation": "ytsearch1: epic orchestral background music no copyright",
        "Upbeat/Funny": "ytsearch1: upbeat vlog background music no copyright happy"
    }
    
    query = search_queries.get(genre)
    if not query:
        return None
        
    safe_genre = genre.replace("/", "_").replace(" ", "")
    output_filename = os.path.join(assets_dir, f"{safe_genre}.mp3")
    
    # If we already downloaded a track for this genre, reuse it to save time
    if os.path.exists(output_filename):
        console.print(f"[green]Using cached BGM for '{genre}' from {output_filename}[/green]")
        return output_filename
        
    console.print(f"[yellow]Downloading '{genre}' Background Music (No Copyright)...[/yellow]")
    
    command = [
        "yt-dlp",
        "-x", "--audio-format", "mp3",
        "-o", output_filename,
        query
    ]
    
    try:
        subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        console.print(f"[green]✓ BGM downloaded successfully![/green]")
        return output_filename
    except subprocess.CalledProcessError as e:
        console.print(f"[bold red]Failed to download BGM:[/] {e}")
        return None
