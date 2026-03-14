import os
import json
import sys
from rich.console import Console
from google import genai

console = Console()

def analyze_transcript(client: genai.Client, segments: list, model_name: str = "", workspace_dir: str = "workspace", enable_broll: bool = False) -> list:
    """Analyzes transcripts using Gemini to find viral clips and optionally B-Roll points."""
    feature_msg = " and B-Roll cues" if enable_broll else ""
    console.print(f"[yellow]Analyzing transcript with Gemini ({model_name}) to find viral segments{feature_msg}...[/yellow]")
    
    full_transcript_with_time = ""
    for seg in segments:
        full_transcript_with_time += f"[{seg['start']:.2f}-{seg['end']:.2f}] {seg['text']}\n"
        
    broll_json_example = ',\n    "b_rolls": [\n      {"keyword": "stressful person", "start": 15.0, "end": 18.0},\n      {"keyword": "happy ending", "start": 30.0, "end": 33.0}\n    ]' if enable_broll else ""
    
    broll_rules = "Aturan `b_rolls` (Hanya wajib jika diminta):\\nCari 2 hingga 5 titik momen (3-5 detik) di mana video stok tambahan bisa dimasukkan berdasarkan kata kunci visual pembicaraan. Gunakan SATU/DUA kata kunci bahasa inggris untuk 'keyword' (contoh: 'money', 'crying man', 'running', 'coding', 'investing graph').\n\n" if enable_broll else ""

    prompt = f"""
Kamu adalah ahli editor video TikTok dan Reels. 
Tugasmu adalah menganalisis transkrip video di bawah ini dan temukan 2 hingga 5 bagian paling menarik (viral potential).

Kriteria:
1. Punya 'Hook' atau kalimat pembuka yang bikin orang berhenti scrolling.
2. Durasi tiap klip idealnya antara 15 hingga 60 detik.
3. Pesannya utuh dan jelas, tidak terpotong di tengah kalimat.
4. Pilih momen-momen paling 'daging' atau penuh emosi/nilai.

KEMBALIKAN HANYA FORMAT JSON BERIKUT, TANPA PENJELASAN LAIN:
[
  {{
    "start": 12.5,
    "end": 45.0,
    "title": "Judul Menarik Singkat untuk Klip Ini",
    "reason": "Alasan kenapa klip ini viral"
    {broll_json_example}
  }}
]

{broll_rules}Transkrip beserta waktu (detik):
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
