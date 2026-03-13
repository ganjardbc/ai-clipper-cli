import os
import sys
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeRemainingColumn
from moviepy import VideoFileClip
from src.utils import sanitize_filename

console = Console()

def adjust_aspect_ratio(clip: VideoFileClip, target_ratio_str: str) -> VideoFileClip:
    """Adjust the aspect ratio of the clip by cropping or padding."""
    if target_ratio_str == "Original":
        return clip

    w, h = clip.size
    current_ratio = w / h
    
    if target_ratio_str == "16:9 (YouTube)":
        target_ratio = 16 / 9
    elif target_ratio_str == "9:16 (TikTok/Reels/Shorts)":
        target_ratio = 9 / 16
    elif target_ratio_str == "1:1 (Instagram Square)":
        target_ratio = 1 / 1
    else:
        return clip

    if abs(current_ratio - target_ratio) < 0.01:
        return clip

    if current_ratio > target_ratio:
        new_w = int(h * target_ratio)
        x_center = w / 2
        clip = clip.cropped(x1=x_center - new_w / 2, y1=0, x2=x_center + new_w / 2, y2=h)
    else:
        new_h = int(w / target_ratio)
        y_center = h / 2
        clip = clip.cropped(x1=0, y1=y_center - new_h / 2, x2=w, y2=y_center + new_h / 2)
        
    return clip

def process_clips(video_path: str, best_clips: list, target_ratio: str, output_dir: str = "output_clips"):
    """Cuts and renders the selected clips from the original video."""
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        console.print(f"[yellow]Opening video file '{video_path}'...[/yellow]")
        video = VideoFileClip(video_path)
    except Exception as e:
        console.print(f"[bold red]Error opening video:[/] {e}")
        sys.exit(1)

    console.print(f"[bold blue]Starting render process for {len(best_clips)} clips...[/bold blue]\n")
    
    progress_ui = Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        "[progress.percentage]{task.percentage:>3.0f}%",
        TimeRemainingColumn(),
        console=console
    )
    
    with progress_ui as progress:
        main_task = progress.add_task("[cyan]Overall Progress...", total=len(best_clips))
        
        for i, clip_info in enumerate(best_clips):
            start_time = float(clip_info.get('start', 0))
            end_time = float(clip_info.get('end', 0))
            raw_title = clip_info.get('title', f"clip_{i}")
            safe_title = sanitize_filename(raw_title)
            
            output_filename = os.path.join(output_dir, f"clip_{i+1}_{safe_title}.mp4")
            
            progress.console.print(f"🎬 Processing clip {i+1}: '{raw_title}' [{start_time}s - {end_time}s]")
            
            try:
                subclip = video.subclipped(start_time, end_time)
                processed_clip = adjust_aspect_ratio(subclip, target_ratio)
                
                processed_clip.write_videofile(
                    output_filename, 
                    codec="libx264", 
                    audio_codec="aac",
                    logger=None 
                )
                
                progress.console.print(f"[green]✓ Successfully rendered 'Clip {i+1}' -> {output_filename}[/green]")
                
            except Exception as e:
                progress.console.print(f"[bold red]✗ Failed to render 'Clip {i+1}':[/bold red] {e}")
            
            progress.update(main_task, advance=1)
            
    video.close()
