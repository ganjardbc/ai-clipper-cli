import os
import json
import sys
from rich.console import Console
from google import genai

console = Console()

def analyze_transcript(client: genai.Client, segments: list, model_name: str = "", workspace_dir: str = "workspace") -> list:
    """Analyzes transcripts using Gemini to find viral clips."""
    console.print(f"[yellow]Analyzing transcript with Gemini ({model_name}) to find viral segments...[/yellow]")
    
    full_transcript_with_time = ""
    for seg in segments:
        full_transcript_with_time += f"[{seg['start']:.2f}-{seg['end']:.2f}] {seg['text']}\n"
        
    prompt = f"""
Kamu adalah ahli editor video TikTok dan Reels. 
Tugasmu adalah menganalisis transkrip video di bawah ini dan temukan 2 hingga 5 bagian paling menarik (viral potential).

Kriteria:
1. Punya 'Hook' atau kalimat pembuka yang bikin orang berhenti scrolling.
2. Durasinya antara 30-60 detik.
3. Berikan output dalam format JSON murni agar bisa saya proses di coding selanjutnya.

Format JSON:
[
  {{"start": 10.5, "end": 45.2, "title": "Judul Clip", "reason": "Alasan viral"}}
]

TRANSKRIP:
{full_transcript_with_time}
"""

    with console.status("[bold cyan]Gemini is thinking...") as status:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            raw_output = response.text
            if "```json" in raw_output:
                raw_output = raw_output.split("```json")[1].split("```")[0].strip()
            elif "```" in raw_output:
                raw_output = raw_output.split("```")[1].split("```")[0].strip()
            
            best_clips = json.loads(raw_output)
        except Exception as e:
            console.print(f"[bold red]Error during Gemini analysis:[/] {e}")
            sys.exit(1)
            
    os.makedirs(workspace_dir, exist_ok=True)
    with open(os.path.join(workspace_dir, "selected_clips.json"), "w") as f:
        json.dump(best_clips, f, indent=4)

    console.print(f"[green]✓ Gemini found {len(best_clips)} viral clips![/green]")
    for clip in best_clips:
        console.print(f"  - [cyan]{clip['title']}[/cyan] ({clip['start']}s - {clip['end']}s)")
    console.print("")
    
    return best_clips
