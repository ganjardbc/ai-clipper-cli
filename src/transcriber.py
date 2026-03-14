import os
import json
import whisper
from rich.console import Console

console = Console()

def transcribe_video(video_path: str, workspace_dir: str = "workspace", language: str = None) -> list:
    """Transcribes the video using Whisper and returns the segments."""
    console.print(f"[yellow]Loading Whisper model and transcribing '{video_path}'...[/yellow]")
    with console.status("[bold green]Transcribing video (this might take a while)...") as status:
        model = whisper.load_model("base")
        # Enable word_timestamps to get individual word timing for better subtitles
        if language:
            result = model.transcribe(video_path, verbose=False, word_timestamps=True, language=language)
        else:
            result = model.transcribe(video_path, verbose=False, word_timestamps=True)
            
        segments = result['segments']
    
    console.print(f"[green]✓ Transcription completed! Found {len(segments)} segments.[/green]\n")

    # Save transcript for debug/workspace
    os.makedirs(workspace_dir, exist_ok=True)
    with open(os.path.join(workspace_dir, "transcript.json"), "w", encoding="utf-8") as f:
        json.dump(segments, f, indent=4)
        
    return segments
