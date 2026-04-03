# 🎤 Video to Blog Generator — Presentation Script (8 Speakers)

---

## 🧑‍💼 Speaker 1: Introduction & Problem Statement
> **"Good morning/afternoon, ma'am and everyone."**
>
> "Our project is called **Video to Blog Generator** — a machine learning application that
> automatically converts any video into a well-structured blog post."
>
> "The **problem** we're solving is simple: there are millions of hours of video content
> on YouTube, but not everyone has time to watch full videos. Reading is faster than
> watching. So we built a system that takes a video URL or file as input and generates
> a readable blog post as output — entirely using **local machine learning models**,
> with no paid APIs like ChatGPT or Google Gemini."
>
> "Our pipeline has 3 stages: **Download → Transcribe → Generate**. Let me hand it
> over to [Speaker 2] to explain the architecture."

---

## 🧑‍💼 Speaker 2: System Architecture & Tech Stack
> "Thank you. Let me walk you through our **system architecture**."
>
> "The application is built using **Python** with a **Streamlit** web interface.
> The ML pipeline has two core models:"
>
> "**Model 1: Faster-Whisper** — an optimized version of OpenAI's Whisper model,
> used for **Automatic Speech Recognition** (ASR). It converts audio into text."
>
> "**Model 2: DistilBART-CNN** — a distilled BART transformer model that was
> fine-tuned on the **CNN/DailyMail dataset** containing over 300,000 news articles
> and their summaries. This model performs **abstractive summarization** — meaning
> it doesn't just extract sentences, it generates new, concise text."
>
> "For video downloading, we use **yt-dlp** with cookie-based YouTube authentication,
> and **FFmpeg** for audio format conversion."
>
> "Here's the flow: `Video URL → yt-dlp downloads audio → Whisper transcribes →
> Text is chunked → BART summarizes each chunk → Blog is assembled`"

---

## 🧑‍💼 Speaker 3: Whisper Model — Speech-to-Text
> "I'll explain our first model — **Faster-Whisper**."
>
> "Whisper is a **Transformer-based encoder-decoder model** developed by OpenAI.
> It was trained on **680,000 hours** of multilingual and multitask supervised data
> collected from the web."
>
> "The process works like this:"
> 1. "Audio is converted to a **Mel spectrogram** — a visual representation of
>    sound frequencies over time"
> 2. "The **Encoder** (a stack of Transformer blocks with self-attention) processes
>    these spectrograms and extracts acoustic features"
> 3. "The **Decoder** generates text tokens one by one, autoregressively —
>    each token is predicted based on the previous tokens and the encoder output"
>
> "We used the **tiny** variant with approximately **39 million parameters**.
> It supports **99 languages**. We chose 'tiny' because it runs efficiently on
> CPU without requiring a GPU."
>
> "We use the **CTranslate2** optimized runtime via the `faster-whisper` library,
> which gives us **4x faster inference** compared to the original Whisper
> implementation — transcribing a 5-minute video in about 30-40 seconds on CPU."

---

## 🧑‍💼 Speaker 4: BART Model — Summarization & Blog Generation
> "Now I'll cover our second model — **DistilBART-CNN-12-6**."
>
> "BART stands for **Bidirectional and Auto-Regressive Transformers**. It was
> developed by Facebook AI Research. It's a **sequence-to-sequence model** that
> combines a **bidirectional encoder** (like BERT) with an **autoregressive decoder**
> (like GPT)."
>
> "The specific model we use — `distilbart-cnn-12-6` — has:"
> - "**12 encoder layers** that understand the input text"
> - "**6 decoder layers** that generate the summary (distilled from the original 12)"
> - "Approximately **306 million parameters**"
>
> "This model was **fine-tuned on the CNN/DailyMail dataset**, which contains
> **312,000+ news articles** paired with human-written summaries. The fine-tuning
> process taught the model to take long text and produce concise, coherent summaries."
>
> "For generation, we use **beam search** with `num_beams=4` and
> `length_penalty=2.0` to produce higher-quality, longer outputs rather than
> the most probable short outputs."

---

## 🧑‍💼 Speaker 5: Data Processing Pipeline & Chunking Strategy
> "One challenge we faced is that BART has a **maximum input length of 1024 tokens**
> — roughly 750 words. But video transcripts can be thousands of words long."
>
> "To solve this, we implemented a **chunking strategy**:"
> 1. "The full transcript is split into sections of approximately **450 words each**"
> 2. "We split at **sentence boundaries** (using regex on punctuation like `.`, `!`, `?`)
>    so that no sentence is cut in half"
> 3. "Each chunk is summarized **independently** by BART"
> 4. "If there are multiple chunks, we do an additional **meta-summarization** step —
>    all section summaries are combined and summarized again to create a cohesive
>    conclusion"
>
> "The final blog is assembled programmatically with:"
> - "An **auto-generated title** extracted from the first section's summary"
> - "An **introduction**"
> - "**Body sections** — one per chunk"
> - "**Bullet-point key takeaways** — extracted from all summaries"
> - "A **conclusion** — generated by re-summarizing all section summaries"
>
> "This multi-stage approach ensures we handle videos of **any length**, not just
> short clips."

---

## 🧑‍💼 Speaker 6: Frontend / User Interface (Streamlit)
> "Our application has a clean web interface built with **Streamlit**."
>
> "The UI provides two input methods:"
> 1. "**YouTube URL** — paste any YouTube video link, and the system downloads
>    the audio automatically using yt-dlp with cookie-based authentication"
> 2. "**Local file upload** — users can upload MP4, MP3, WAV, or M4A files directly"
>
> "The interface shows a **real-time pipeline progress display**:"
> - "Step 1 shows transcription progress with elapsed time"
> - "Step 2 shows blog generation progress"
> - "Users can expand a 'View Raw Transcript' section to see the full transcription"
>
> "The final blog is rendered as formatted **Markdown** directly in the browser,
> with proper headings, bullet points, and styling."
>
> "We also handle errors gracefully — if YouTube blocks a download, we show clear
> instructions for cookie-based authentication."

---

## 🧑‍💼 Speaker 7: Evaluation Metrics & Results
> "For evaluation, we implemented two standard NLP metrics:"
>
> "**1. WER — Word Error Rate** (for Speech-to-Text)"
> - "This measures how many words the transcription got wrong compared to a reference"
> - "Formula: `WER = (Substitutions + Insertions + Deletions) / Total Reference Words`"
> - "**Lower is better**. Our Whisper tiny model achieved a WER of approximately
>   **0.15 (15%)** on test samples"
> - "We use the `jiwer` library for WER calculation"
>
> "**2. ROUGE Scores** (for Summarization)"
> - "**ROUGE-1**: Measures overlap of individual words (unigrams)"
> - "**ROUGE-2**: Measures overlap of word pairs (bigrams)"
> - "**ROUGE-L**: Measures the longest common subsequence"
> - "**Higher is better**. We achieved ROUGE-1 F1 of approximately **0.50**"
> - "We use the `rouge_score` library by Google for this"
>
> "These metrics confirm that both our STT and summarization pipelines produce
> reasonable quality output, especially considering we're running entirely on CPU."

---

## 🧑‍💼 Speaker 8: Conclusion, Challenges & Future Scope
> "To wrap up, let me share some **challenges we faced** and our **future scope**."
>
> "**Challenges:**"
> 1. "YouTube recently added bot detection, requiring cookie-based authentication —
>    we solved this with multi-strategy download fallbacks"
> 2. "The `transformers` library v5 removed the `summarization` pipeline task —
>    we adapted by using the model and tokenizer directly"
> 3. "BART's 1024-token limit required us to design a smart chunking strategy"
> 4. "Running on CPU means slower inference — we chose the `tiny` Whisper model
>    for practical speed"
>
> "**Future Scope:**"
> 1. "Fine-tuning BART on a custom video-transcript-to-blog dataset for better
>    blog-style output instead of news-style summaries"
> 2. "Adding GPU support for faster processing"
> 3. "Supporting multi-language video transcription and blog generation"
> 4. "Adding keyword extraction and automatic tagging"
> 5. "Integrating a larger model like BART-Large or T5 for higher quality output"
>
> "In conclusion, our project demonstrates a complete **end-to-end ML pipeline**
> that takes raw video and produces a structured blog post using **local models
> running entirely on CPU** — no cloud APIs, no paid services. Thank you!"

---

## 📋 Speaker Assignment Summary

| Speaker | Topic | Duration |
|---------|-------|----------|
| 1 | Introduction & Problem Statement | ~1.5 min |
| 2 | System Architecture & Tech Stack | ~2 min |
| 3 | Whisper Model (STT) | ~2 min |
| 4 | BART Model (Summarization) | ~2 min |
| 5 | Data Processing & Chunking | ~2 min |
| 6 | Frontend / UI (Streamlit) | ~1.5 min |
| 7 | Evaluation Metrics & Results | ~2 min |
| 8 | Conclusion, Challenges & Future Scope | ~2 min |

**Total: ~15 minutes**

---

## 🎯 Potential Viva Questions & Answers

**Q: Why Whisper over other STT models?**
> Whisper is multilingual, open-source, and the faster-whisper variant runs
> efficiently on CPU. It was trained on 680K hours making it robust to accents and noise.

**Q: Why BART instead of GPT for summarization?**
> BART is specifically designed for sequence-to-sequence tasks like summarization.
> GPT is autoregressive only. BART's encoder-decoder architecture understands the
> full context before generating output, making it better for summarization.

**Q: What is abstractive vs extractive summarization?**
> Extractive picks existing sentences from the text. Abstractive (what BART does)
> generates new sentences that capture the meaning — like how a human would summarize.

**Q: What is beam search?**
> Instead of picking the most probable next word at each step (greedy), beam search
> keeps track of the top-K (K=4 in our case) most probable sequences and picks the
> best overall sequence. This produces higher quality output.

**Q: How do you handle long transcripts?**
> We chunk the transcript into ~450-word segments at sentence boundaries, summarize
> each independently, then re-summarize all summaries for the conclusion.

**Q: What is distillation (in DistilBART)?**
> Knowledge distillation trains a smaller "student" model to mimic a larger "teacher"
> model. DistilBART has 6 decoder layers instead of 12, making it ~2x faster with
> minimal quality loss.

**Q: Could this work with other languages?**
> Yes! Whisper supports 99 languages. BART would need a multilingual variant like
> mBART for non-English summarization.

**Q: What is WER and how is it calculated?**
> Word Error Rate = (Substitutions + Insertions + Deletions) / Total Reference Words.
> A WER of 0.15 means 15% of words were incorrect. Lower is better.
