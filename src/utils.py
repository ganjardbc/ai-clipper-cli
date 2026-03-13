import os
import re
import sys
import inquirer
from typing import List, Dict, Any
from rich.console import Console

console = Console()

def get_video_files(directories: List[str] = None) -> List[str]:
    """Find all potential video files in the given directories."""
    if directories is None:
        directories = [".", "workspace", "output_clips"]
        
    video_extensions = ('.mp4', '.mov', '.mkv', '.avi')
    found_files = []
    
    for directory in directories:
        if not os.path.isdir(directory):
            continue
        for f in os.listdir(directory):
            if f.lower().endswith(video_extensions) and os.path.isfile(os.path.join(directory, f)):
                found_files.append(os.path.join(directory, f))
                
    return found_files

def sanitize_filename(title: str) -> str:
    """Sanitize clip title to be an acceptable file name."""
    title = re.sub(r'[^\w\s-]', '', title)
    return re.sub(r'[-\s]+', '_', title).strip('_').lower()

def prompt_video_source() -> str:
    """Prompt user to choose whether to use a local file or download from YouTube."""
    questions = [
        inquirer.List('video_source',
                      message="Select the source of the video",
                      choices=['Local File', 'YouTube Link'],
                  ),
    ]
    answers = inquirer.prompt(questions)
    if not answers:
        sys.exit(0)
    return answers['video_source']

def prompt_youtube_link() -> str:
    """Prompt user to input a YouTube link."""
    questions = [
        inquirer.Text('youtube_url',
                      message="Paste the YouTube URL here",
                  ),
    ]
    answers = inquirer.prompt(questions)
    if not answers or not answers['youtube_url'].strip():
        console.print("[bold red]Invalid or empty URL provided![/]")
        sys.exit(1)
    return answers['youtube_url'].strip()

def prompt_video_selection() -> str:
    """Prompt user to select a video file."""
    console.print("[yellow]Scanning for video files in the current directory...[/yellow]")
    video_files = get_video_files()
    
    if not video_files:
        console.print("[bold red]No video files (.mp4, .mkv, .mov, etc.) found in the current directory![/]")
        sys.exit(1)
        
    questions = [
        inquirer.List('video_file',
                      message="Select the source video file",
                      choices=video_files,
                  ),
    ]
    answers = inquirer.prompt(questions)
    if not answers:
        sys.exit(0)
        
    return answers['video_file']

def prompt_aspect_ratio() -> str:
    """Prompt user to select an aspect ratio."""
    ratio_choices = [
        "Original",
        "16:9 (YouTube)",
        "9:16 (TikTok/Reels/Shorts)",
        "1:1 (Instagram Square)"
    ]
    ratio_question = [
        inquirer.List('aspect_ratio',
                      message="Select the target export aspect ratio",
                      choices=ratio_choices,
                  ),
    ]
    ratio_answer = inquirer.prompt(ratio_question)
    if not ratio_answer:
        sys.exit(0)
        
    return ratio_answer['aspect_ratio']

def prompt_enable_subtitles() -> bool:
    """Ask user if they want auto-subtitles on the video."""
    questions = [
        inquirer.Confirm('subtitles',
                         message="Do you want to add Auto-Subtitles to the clips?",
                         default=True),
    ]
    answers = inquirer.prompt(questions)
    return answers['subtitles'] if answers else False

def prompt_enable_smart_crop() -> bool:
    """Ask user if they want to use AI face tracking for cropping."""
    questions = [
        inquirer.Confirm('smart_crop',
                         message="Do you want to use Smart Face-Tracking Crop? (Better for 9:16)",
                         default=True),
    ]
    answers = inquirer.prompt(questions)
    return answers['smart_crop'] if answers else False
