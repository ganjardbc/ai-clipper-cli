# 🎬 AI Video Clipper (Hormozi-Style Content Factory)

A powerful, command-line Python tool that automates the process of finding the most viral segments in long-form videos (like podcasts) and converting them into highly engaging short original clips (TikTok, YouTube Shorts, Instagram Reels).

Leveraging the power of **Whisper** (Transcription), **Google Gemini AI** (Viral Script Detection), and **MoviePy/OpenCV** (Video Editing), this tool serves as a fully automated content factory.

---

## ✨ Features

- **📺 YouTube Link Integration:** Input a YouTube URL and the tool will automatically download the best 1080p MP4 version using `yt-dlp`.
- **⏱️ Auto-Segmentation:** Uses OpenAI's `whisper` to analyze audio and generate highly accurate, word-level timestamps.
- **🧠 AI Viral Script Detector:** Powered by Gemini AI, it analyzes the transcript to find 2-5 segments with the highest viral potential (strong hooks, high emotional value, coherent message).
- **🎭 Smart Face-Tracking Crop:** Automatically detects the speaker's face using `opencv-python` to ensure they remain perfectly centered when cropping landscape (16:9) video to portrait (9:16).
- **💬 Hormozi-Style Auto Subtitles:** Generates large, dynamic, 1-word-per-frame yellow subtitles with heavy black strokes perfectly synced to the speaker's voice.
- **🎵 BGM Generator:** Automatically downloads and mixes Royalty-Free Background Music (Chill, Epic, Upbeat) from YouTube to make the clips more engaging at a subdued 15% volume.
- **🎞️ Context-Aware B-Rolls:** Gemini AI recommends visual keywords based on the spoken context. The tool automatically fetches related stock footage via the **Pexels API** and overlays it on the video.
- **🌐 Multi-Language Support:** Force Whisper to focus on specific languages (e.g., Indonesian, English) to prevent unwanted auto-translation.

---

## 🛠️ Installation

### 1. Prerequisites
You must have the following installed on your system:
- **Python 3.8+**
- **FFmpeg:** Required by `moviepy` for video rendering.
  - Windows: Download from the official site.
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`
- **ImageMagick:** Strictly required by `moviepy` to generate the `TextClip` subtitles.
  - macOS: `brew install imagemagick`
  - Linux: `sudo apt install imagemagick`

### 2. Install Python Dependencies
Clone the repository and install the required packages:
```bash
pip install -r requirements.txt
```

### 3. Setup Environment Variables
Copy the template environment file:
```bash
cp .env.example .env
```
Fill in the API keys in your `.env` file:
- `GEMINI_API_KEY`: Get it from [Google AI Studio](https://aistudio.google.com/).
- `GEMINI_MODEL`: Default is `gemini-2.5-flash`.
- `PEXELS_API_KEY`: Get it for free at [Pexels API](https://www.pexels.com/api/). Required only for the B-Roll feature.

---

## 🚀 Usage

Run the main orchestrator script:

```bash
python main.py
```

The CLI will guide you through an interactive menu:

1. **Select Video Source:** Choose between a "Local File" or a "YouTube Link".
2. **Select Target Aspect Ratio:** Choose Original, 16:9 (YouTube), 9:16 (TikTok/Reels), or 1:1 (Instagram).
3. **Select Spoken Language:** Helps the AI transcribe accurately (Auto-Detect, Indonesian, English, etc).
4. **Choose Advanced Features:**
   - *Auto-Subtitles*
   - *Smart Face-Tracking Crop* (Available for 9:16 crops)
   - *Context-Aware B-Rolls*
5. **Select Background Music Genre:** (None, Chill/Lofi, Epic/Motivation, Upbeat/Funny).

### Output
The final processed, subtitled, and scored clips will be saved in the `output_clips/` directory. 
Any temporary downloads/JSONs will be securely stored in the `workspace/` and `assets/` folders.

---

## 📁 Project Structure

```text
.
├── main.py                     # Main orchestrator script and CLI entry point
├── requirements.txt            # Python dependencies
├── .env                        # API Keys (Git Ignored)
├── src/
│   ├── analyzer.py             # Gemini API logic for detecting viral clips & B-Roll cues
│   ├── audio_manager.py        # yt-dlp logic for grabbing Royalty-Free BGM
│   ├── broll_manager.py        # Pexels API logic for fetching stock footage overlays
│   ├── downloader.py           # yt-dlp logic for downloading main YouTube videos
│   ├── transcriber.py          # Whisper model execution and word-level timing
│   ├── utils.py                # Inquirer CLI menus and helper formulas
│   └── video_editor.py         # MoviePy / OpenCV logic for cutting, cropping, scaling, and mixing
├── workspace/                  # Original downloaded videos and transcript JSONs
└── output_clips/               # The final generated videos ready for upload
```

---
*Disclaimer: Make sure you have the appropriate rights to download and edit the source videos.*
