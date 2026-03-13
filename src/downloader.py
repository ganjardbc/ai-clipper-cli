import os
import sys
import yt_dlp
from rich.console import Console

console = Console()

def download_youtube_video(url: str, download_dir: str = "workspace") -> str:
    """
    Downloads a YouTube video in the best format up to 1080p to the specified directory.
    Returns the absolute path to the downloaded video file.
    """
    os.makedirs(download_dir, exist_ok=True)
    
    console.print(f"[yellow]Preparing to download YouTube video from: {url}[/yellow]")
    
    # We set outtmp to control the filename structure
    output_template = os.path.join(download_dir, '%(title)s_%(id)s.%(ext)s')
    
    ydl_opts = {
        'format': 'bestvideo[ext=mp4][height<=1080]+bestaudio[ext=m4a]/best[ext=mp4][height<=1080]/best',
        'outtmpl': output_template,
        'merge_output_format': 'mp4',
        'quiet': False,
        'no_warnings': True,
    }

    try:
        with console.status("[bold green]Downloading video... (This might take a while depending on your connection)[/]") as status:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info_dict = ydl.extract_info(url, download=True)
                downloaded_file = ydl.prepare_filename(info_dict)
                # handle edge-case: if format merging occurs, the extension might change to .mp4 automatically
                base, _ = os.path.splitext(downloaded_file)
                if not os.path.exists(downloaded_file) and os.path.exists(base + ".mp4"):
                    downloaded_file = base + ".mp4"
                
        console.print(f"[green]✓ Video downloaded successfully: {downloaded_file}[/green]\n")
        return downloaded_file
    except Exception as e:
        console.print(f"[bold red]✗ Error downloading YouTube video:[/] {e}")
        sys.exit(1)
