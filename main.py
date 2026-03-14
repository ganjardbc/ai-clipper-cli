import os
import sys

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from google import genai

from src.utils import (
    prompt_video_source, prompt_video_selection, prompt_youtube_link, 
    prompt_aspect_ratio, prompt_advanced_features, prompt_language,
    prompt_bgm_genre
)
from src.downloader import download_youtube_video
from src.audio_manager import get_bgm_file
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
    
    # 3. Choose Video Language (To prevent Whisper auto-translation)
    video_language = prompt_language()
    
    # 4. Choose Advanced Features
    show_smart_crop = target_ratio != "Original" and target_ratio != "16:9 (YouTube)"
    selected_features = prompt_advanced_features(show_smart_crop_option=show_smart_crop)
    
    enable_subs = "Auto-Subtitles" in selected_features
    enable_smart_crop = "Smart Face-Tracking Crop (Better for 9:16)" in selected_features
    enable_broll = "Context-Aware B-Rolls (PEXELS API Key Required)" in selected_features
    
    # Ask for BGM
    bgm_genre = prompt_bgm_genre()
    
    # 5. Transcription using Whisper
    segments = transcribe_video(selected_video_path, workspace_dir, language=video_language)

    # 6. Generate AI Clips Script using Gemini
    best_clips = analyze_transcript(client, segments, model_name, workspace_dir, enable_broll=enable_broll)

    # 7. Download & Mix BGM (if requested)
    bgm_path = get_bgm_file(bgm_genre)

    # 8. Process and Cut Videos
    process_clips(
        video_path=selected_video_path, 
        best_clips=best_clips, 
        target_ratio=target_ratio, 
        output_dir=output_dir,
        full_segments=segments,
        enable_subs=enable_subs,
        enable_smart_crop=enable_smart_crop,
        bgm_path=bgm_path,
        enable_broll=enable_broll
    )
    
    console.print(Panel.fit("[bold green]🎉 All clips processed successfully![/bold green]"))

if __name__ == "__main__":
    main()
