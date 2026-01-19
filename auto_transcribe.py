#!/usr/bin/env python3
"""
Automatic transcription using AssemblyAI free tier
Then complete the pipeline
"""

import os
import sys
import time
import subprocess
import requests
from pathlib import Path

# Configuration
NVIDIA_API_KEY = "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"
VIDEO_PATH = "/Users/vlad/Downloads/IMG_9502.MP4"
OUTPUT_DIR = "/Users/vlad/Documents/claude-nvidia-transaltion-lypsync/output"

# AssemblyAI API (Free tier available - needs API key)
# Sign up at: https://www.assemblyai.com/
ASSEMBLYAI_API_KEY = os.environ.get('ASSEMBLYAI_API_KEY', '')

def extract_audio():
    """Extract audio from video"""
    print("🎬 Extracting audio from video...")
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    audio_path = os.path.join(OUTPUT_DIR, "russian_audio.wav")

    subprocess.run([
        'ffmpeg', '-i', VIDEO_PATH,
        '-vn', '-acodec', 'pcm_s16le',
        '-ar', '16000', '-ac', '1',
        '-y', audio_path
    ], capture_output=True, check=True)

    print(f"✅ Audio extracted: {audio_path}")
    return audio_path

def transcribe_with_assemblyai(audio_path):
    """Transcribe using AssemblyAI"""

    if not ASSEMBLYAI_API_KEY:
        print("\n⚠️  AssemblyAI API key not set")
        print("To get automatic transcription:")
        print("1. Sign up (free): https://www.assemblyai.com/")
        print("2. Get your API key")
        print("3. Run: export ASSEMBLYAI_API_KEY='your-key'")
        print("\nFor now, please enter transcription manually:")
        return input("Russian text: ").strip()

    print("🎤 Transcribing with AssemblyAI...")

    headers = {"authorization": ASSEMBLYAI_API_KEY}

    # Upload audio
    with open(audio_path, 'rb') as f:
        response = requests.post(
            'https://api.assemblyai.com/v2/upload',
            headers=headers,
            data=f
        )
    audio_url = response.json()['upload_url']

    # Request transcription
    response = requests.post(
        'https://api.assemblyai.com/v2/transcript',
        headers=headers,
        json={
            'audio_url': audio_url,
            'language_code': 'ru'  # Russian
        }
    )
    transcript_id = response.json()['id']

    # Poll for completion
    while True:
        response = requests.get(
            f'https://api.assemblyai.com/v2/transcript/{transcript_id}',
            headers=headers
        )
        status = response.json()['status']

        if status == 'completed':
            russian_text = response.json()['text']
            print(f"✅ Transcription: {russian_text}")
            return russian_text
        elif status == 'error':
            print("❌ Transcription failed")
            return None

        time.sleep(3)

def translate_to_mandarin(russian_text):
    """Translate using NVIDIA API"""
    print(f"\n🌐 Translating to Mandarin...")

    response = requests.post(
        "https://integrate.api.nvidia.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {NVIDIA_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "meta/llama-3.1-8b-instruct",
            "messages": [
                {
                    "role": "system",
                    "content": "You are a professional translator. Translate Russian text to Mandarin Chinese (simplified Chinese characters). Output ONLY the Chinese translation, nothing else."
                },
                {
                    "role": "user",
                    "content": russian_text
                }
            ],
            "temperature": 0.2,
            "max_tokens": 1024
        }
    )

    mandarin_text = response.json()['choices'][0]['message']['content'].strip()
    print(f"✅ Mandarin: {mandarin_text}")
    return mandarin_text

def generate_speech(mandarin_text):
    """Generate Mandarin speech"""
    print("\n🔊 Generating Mandarin speech...")

    try:
        from gtts import gTTS
    except ImportError:
        print("Installing gTTS...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'gtts'], check=True)
        from gtts import gTTS

    audio_mp3 = os.path.join(OUTPUT_DIR, "mandarin_audio.mp3")
    audio_wav = os.path.join(OUTPUT_DIR, "mandarin_audio.wav")

    tts = gTTS(text=mandarin_text, lang='zh-CN', slow=False)
    tts.save(audio_mp3)

    # Convert to WAV
    subprocess.run([
        'ffmpeg', '-i', audio_mp3,
        '-acodec', 'pcm_s16le',
        '-ar', '16000', '-ac', '1',
        '-y', audio_wav
    ], capture_output=True, check=True)

    print(f"✅ Audio generated: {audio_wav}")
    return audio_wav

def create_final_video(mandarin_audio):
    """Replace audio in video"""
    print("\n🎬 Creating final video...")

    final_video = os.path.join(OUTPUT_DIR, "final_video_mandarin.mp4")

    subprocess.run([
        'ffmpeg', '-i', VIDEO_PATH,
        '-i', mandarin_audio,
        '-c:v', 'copy',
        '-map', '0:v:0',
        '-map', '1:a:0',
        '-shortest',
        '-y',
        final_video
    ], capture_output=True, check=True)

    print(f"✅ Final video created: {final_video}")
    return final_video

def main():
    print("="*60)
    print("AUTOMATED VIDEO TRANSLATION")
    print("Russian → Mandarin")
    print("="*60)

    # Process
    audio = extract_audio()
    russian_text = transcribe_with_assemblyai(audio)

    if not russian_text:
        return

    mandarin_text = translate_to_mandarin(russian_text)
    mandarin_audio = generate_speech(mandarin_text)
    final_video = create_final_video(mandarin_audio)

    print("\n" + "="*60)
    print("✨ COMPLETE!")
    print("="*60)
    print(f"\nRussian:  {russian_text}")
    print(f"Mandarin: {mandarin_text}")
    print(f"\n🎬 Final video: {final_video}")
    print(f"\nOpen it:")
    print(f"  open '{final_video}'")

if __name__ == "__main__":
    main()
