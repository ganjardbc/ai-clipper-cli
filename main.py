import os
import sys

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from google import genai

from src.utils import (
    prompt_video_source, prompt_video_selection, prompt_youtube_link, 
    prompt_aspect_ratio, prompt_enable_subtitles, prompt_enable_smart_crop
)
from src.downloader import download_youtube_video
from src.transcriber import transcribe_video
from src.analyzer import analyze_transcript
from src.video_editor import process_clips

load_dotenv()
console = Console()

def main():
    console.print(Panel.fit("[bold cyan]🎬 AI Video Clipper & Processor[/bold cyan]\n[dim]Terminal Edition[/dim]"))

    # 0. Check API Key
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        console.print("[bold red]Error:[/] GEMINI_API_KEY environment variable not found. Please set it in .env file.")
        sys.exit(1)
        
    model_name = os.environ.get("GEMINI_MODEL")
    if not model_name:
        console.print("[bold red]Error:[/] GEMINI_MODEL environment variable not found. Please set it in .env file.")
        sys.exit(1)

    client = genai.Client(api_key=api_key)
    workspace_dir = "workspace"
    output_dir = "output_clips"

    # 1. Choose Video Source
    video_source = prompt_video_source()
    if video_source == 'YouTube Link':
        youtube_url = prompt_youtube_link()
        selected_video_path = download_youtube_video(youtube_url, workspace_dir)
    else:
        selected_video_path = prompt_video_selection()
        
    # 2. Choose Aspect Ratio
    target_ratio = prompt_aspect_ratio()
    
    # 3. Choose Advanced Features
    enable_subs = prompt_enable_subtitles()
    enable_smart_crop = False
    if target_ratio != "Original" and target_ratio != "16:9 (YouTube)":
        enable_smart_crop = prompt_enable_smart_crop()
    
    # 4. Transcription using Whisper
    segments = transcribe_video(selected_video_path, workspace_dir)

    # 5. Generate AI Clips Script using Gemini
    best_clips = analyze_transcript(client, segments, model_name, workspace_dir)

    # 6. Process and Cut Videos
    process_clips(
        video_path=selected_video_path, 
        best_clips=best_clips, 
        target_ratio=target_ratio, 
        output_dir=output_dir,
        full_segments=segments,
        enable_subs=enable_subs,
        enable_smart_crop=enable_smart_crop
    )
    
    console.print(Panel.fit("[bold green]🎉 All clips processed successfully![/bold green]"))

if __name__ == "__main__":
    main()
