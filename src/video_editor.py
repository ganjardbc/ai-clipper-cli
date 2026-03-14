import os
import sys
import cv2
import numpy as np
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeRemainingColumn
from moviepy import VideoFileClip, TextClip, CompositeVideoClip, AudioFileClip, CompositeAudioClip
from src.utils import sanitize_filename
from src.broll_manager import download_broll

console = Console()

# Pre-load OpenCV's Haar Cascade for face detection (fast and lightweight)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

console = Console()

def apply_smart_crop(clip: VideoFileClip, target_ratio: float) -> VideoFileClip:
    """
    Finds a face in the middle frame of the clip to determine the dynamic center for cropping.
    """
    w, h = clip.size
    
    # Grab a frame from the middle of the clip to detect face
    middle_time = clip.duration / 2
    frame = clip.get_frame(middle_time)
    
    gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    
    x_center, y_center = w / 2, h / 2
    
    # If faces are found, use the center of the largest face
    if len(faces) > 0:
        # Sort faces by area (w*h), descending, pick largest
        faces = sorted(faces, key=lambda f: f[2]*f[3], reverse=True)
        (x, y, fw, fh) = faces[0]
        x_center = x + fw / 2
        y_center = y + fh / 2

    # Calculate new dimensions
    new_w = int(h * target_ratio) if w/h > target_ratio else w
    new_h = int(w / target_ratio) if w/h <= target_ratio else h
    
    # Make sure crop boundaries are within the frame
    x1 = max(0, x_center - new_w / 2)
    x2 = min(w, x_center + new_w / 2)
    y1 = max(0, y_center - new_h / 2)
    y2 = min(h, y_center + new_h / 2)
    
    # Snap to the edges if too close
    if x1 == 0:
        x2 = new_w
    elif x2 == w:
        x1 = w - new_w
        
    if y1 == 0:
        y2 = new_h
    elif y2 == h:
        y1 = h - new_h
        
    return clip.cropped(x1=x1, y1=y1, x2=x2, y2=y2)


def adjust_aspect_ratio(clip: VideoFileClip, target_ratio_str: str, use_smart_crop: bool = False) -> VideoFileClip:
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

    if use_smart_crop:
        try:
            return apply_smart_crop(clip, target_ratio)
        except Exception as e:
            console.print(f"[yellow]Warning: Smart crop failed, falling back to center crop ({e})[/yellow]")

    # Standard Center Crop Fallback
    if current_ratio > target_ratio:
        new_w = int(h * target_ratio)
        x_center = w / 2
        clip = clip.cropped(x1=x_center - new_w / 2, y1=0, x2=x_center + new_w / 2, y2=h)
    else:
        new_h = int(w / target_ratio)
        y_center = h / 2
        clip = clip.cropped(x1=0, y1=y_center - new_h / 2, x2=w, y2=y_center + new_h / 2)
        
    return clip

def add_subtitles(clip: VideoFileClip, segments: list, start_time: float, end_time: float) -> CompositeVideoClip:
    """Generate and overlay text clips matching the audio timeframes."""
    try:
        w, h = clip.size
        # Limit subtitle width to 90% of screen width
        max_text_width = int(w * 0.9)
        
        subs = []
        
        # Flatten words from all segments
        all_words = []
        for segment in segments:
            if 'words' in segment:
                all_words.extend(segment['words'])
            else:
                # Fallback if no word timestamps: just use the whole segment
                all_words.append({'word': segment['text'], 'start': segment['start'], 'end': segment['end']})
                
        # Just one word per subtitle
        chunks = []
        for word_info in all_words:
            chunks.append({
                'text': word_info['word'].strip(),
                'start': word_info['start'],
                'end': word_info['end']
            })

        for chunk_info in chunks:
            seg_start = chunk_info['start']
            seg_end = chunk_info['end']
            
            # Fast check if this segment falls inside our cut clip
            # We add a small 0.5 buffer to catch overlapping text
            if seg_end < start_time or seg_start > end_time:
                continue
                
            # The text relative starting time within this subclip
            rel_start = max(0, seg_start - start_time)
            rel_end = min(clip.duration, seg_end - start_time)
            text_duration = rel_end - rel_start
            
            if text_duration <= 0:
                continue
                
            # Text and sizing
            text_str = chunk_info['text'].strip()
            if not text_str:
                continue
                
            font_size_val = int(w * 0.08) # Slightly smaller font size
            
            # Subtitle styling that works across MoviePy v1.x and v2.x
            # MoviePy v2.0 changed the signature from (txt, fontsize) to (font, text, font_size)
            try:
                # Try MoviePy v2.x style
                txt_clip = TextClip(
                    font='Arial', 
                    text=text_str.upper(),
                    font_size=font_size_val,
                    color='yellow',
                    stroke_color='black',
                    stroke_width=int(w * 0.015),
                    method='caption',
                    size=(max_text_width, None),
                    horizontal_align='center'
                )
            except (TypeError, ValueError):
                # Fallback to MoviePy v1.x style
                txt_clip = TextClip(
                    txt=text_str.upper(),
                    fontsize=font_size_val,
                    color='yellow',
                    font='Arial',
                    stroke_color='black',
                    stroke_width=int(w * 0.015),
                    method='caption',
                    size=(max_text_width, None),
                    align='center'
                )
            
            # Position it near the bottom
            txt_clip = txt_clip.with_position(('center', int(h * 0.75))) if hasattr(txt_clip, 'with_position') else txt_clip.set_position(('center', int(h * 0.75)))
            
            # Set duration and start
            if hasattr(txt_clip, 'with_start'): # v2.x
                txt_clip = txt_clip.with_start(rel_start).with_duration(text_duration)
            else: # v1.x
                txt_clip = txt_clip.set_start(rel_start).set_duration(text_duration)
            
            subs.append(txt_clip)
            
        if subs:
            return CompositeVideoClip([clip] + subs)
            
    except Exception as e:
        console.print(f"[yellow]Warning: Could not create subtitles ({e}). Proceeding without them.[/yellow]")
        
    return clip

def process_clips(video_path: str, best_clips: list, target_ratio: str, output_dir: str = "output_clips", full_segments: list = None, enable_subs: bool = False, enable_smart_crop: bool = False, bgm_path: str = None, enable_broll: bool = False):
    """Cuts and renders the selected clips from the original video."""
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(os.path.join(output_dir, ".tmp"), exist_ok=True)
    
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
                processed_clip = adjust_aspect_ratio(subclip, target_ratio, use_smart_crop=enable_smart_crop)
                
                # Apply B-rolls
                if enable_broll and clip_info.get('b_rolls'):
                    broll_clips = []
                    for idx, broll in enumerate(clip_info['b_rolls']):
                        keyword = broll.get('keyword')
                        br_start = max(0, float(broll.get('start', 0)) - start_time)
                        br_end = min(processed_clip.duration, float(broll.get('end', 0)) - start_time)
                        br_duration = br_end - br_start
                        
                        if keyword and br_duration > 0:
                            progress.console.print(f"  -> Downloading B-Roll for '{keyword}'...")
                            tmp_path = os.path.join(output_dir, ".tmp", f"broll_{i}_{idx}.mp4")
                            orientation = "portrait" if "9:16" in target_ratio else "landscape"
                            
                            if download_broll(keyword, tmp_path, orientation=orientation):
                                try:
                                    bc = VideoFileClip(tmp_path)
                                    
                                    # Mute B-Roll
                                    if hasattr(bc, 'without_audio'):
                                        bc = bc.without_audio()
                                    
                                    # Adjust aspect ratio and set the time
                                    bc = adjust_aspect_ratio(bc, target_ratio, use_smart_crop=False)
                                    
                                    # Crop/loop to match duration
                                    if bc.duration < br_duration:
                                        if hasattr(bc, 'loop'):
                                            bc = bc.loop(duration=br_duration)
                                    elif hasattr(bc, 'with_duration'):
                                        bc = bc.with_start(0).with_duration(br_duration)
                                    else:
                                        bc = bc.subclipped(0, br_duration)
                                        
                                    if hasattr(bc, 'with_start'):
                                        bc = bc.with_start(br_start)
                                    else:
                                        bc = bc.set_start(br_start)
                                        
                                    broll_clips.append(bc)
                                except Exception as e:
                                    progress.console.print(f"[yellow]  -> B-roll error: {e}[/yellow]")
                                    
                    if broll_clips:
                        processed_clip = CompositeVideoClip([processed_clip] + broll_clips)
                
                if enable_subs and full_segments:
                    processed_clip = add_subtitles(processed_clip, full_segments, start_time, end_time)
                
                # Apply BGM if provided
                if bgm_path and os.path.exists(bgm_path):
                    try:
                        bgm_clip = AudioFileClip(bgm_path)
                        
                        # Loop or cut BGM to match clip duration
                        if bgm_clip.duration < processed_clip.duration:
                            if hasattr(bgm_clip, 'loop'):
                                bgm_clip = bgm_clip.loop(duration=processed_clip.duration)
                            else:
                                from moviepy.audio.fx.all import audio_loop
                                bgm_clip = audio_loop(bgm_clip, duration=processed_clip.duration)
                        else:
                            if hasattr(bgm_clip, 'with_duration'):
                                bgm_clip = bgm_clip.with_start(0).with_duration(processed_clip.duration)
                            else:
                                bgm_clip = bgm_clip.set_start(0).set_duration(processed_clip.duration)

                        # Lower BGM volume heavily so it doesn't overpower speech (15% volume)
                        if hasattr(bgm_clip, 'with_volume_scaled'):
                            bgm_clip = bgm_clip.with_volume_scaled(0.15)
                        elif hasattr(bgm_clip, 'multiply_volume'):
                            bgm_clip = bgm_clip.multiply_volume(0.15)
                        else:
                            bgm_clip = bgm_clip.volumex(0.15)
                        
                        # Mix with original audio
                        if processed_clip.audio:
                            final_audio = CompositeAudioClip([processed_clip.audio, bgm_clip])
                            if hasattr(processed_clip, 'with_audio'):
                                processed_clip = processed_clip.with_audio(final_audio)
                            else:
                                processed_clip = processed_clip.set_audio(final_audio)
                        else:
                            if hasattr(processed_clip, 'with_audio'):
                                processed_clip = processed_clip.with_audio(bgm_clip)
                            else:
                                processed_clip = processed_clip.set_audio(bgm_clip)
                                
                    except Exception as e:
                        console.print(f"[yellow]Warning: Could not add BGM ({e})[/yellow]")

                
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
