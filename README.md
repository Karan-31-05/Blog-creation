# Local ML Video-to-Blog Generator

This is a complete Machine Learning pipeline running directly on your computer. It takes a video, uses Speech-to-Text (Whisper) to transcribe it, and uses a local Language Model (BART) to summarize the content into a readable blog post format.

No paid APIs, fully open-source models!

## ⚠️ Prerequisites (CRITICAL)
1. **Python 3.8+**
2. **FFmpeg**: You MUST have FFmpeg installed on Windows for the audio processing to work!
   - Download the essentials build from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) or use a package manager like `winget install ffmpeg`.
   - Make sure it's added to your System PATH!

## Setup Instructions

1. Open your terminal in this folder (`video_to_blog`).
2. (Optional but recommended) Create a virtual environment:
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install the dependencies:
   ```cmd
   pip install -r requirements.txt
   ```

## Running the Web Application
Start the Streamlit Web Interface:
```cmd
streamlit run app.py
```
This will open the web app in your browser!

## Evaluation Metrics (For your Professors)
Since this is an ML project, we included a script to calculate performance metrics (how ML models are graded in academia).
1. **WER** (Word Error Rate): Grades the Speech-to-Text accuracy.
2. **ROUGE**: Grades the accuracy and quality of the text summarization model.

Run it using:
```cmd
python evaluate.py
```
