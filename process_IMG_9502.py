#!/usr/bin/env python3
"""
Fully Automated Video Translation: IMG_9502.MP4
Russian → Mandarin with Audio Replacement
Uses: Local Whisper + NVIDIA Translation + gTTS
"""

import os
import subprocess
import requests
import whisper

# Configuration
NVIDIA_API_KEY = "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"
VIDEO_PATH = "/Users/vlad/Downloads/IMG_9502.MP4"
OUTPUT_DIR = "/Users/vlad/Documents/claude-nvidia-transaltion-lypsync/output"

print("="*70)
print(" AUTOMATED RUSSIAN → MANDARIN VIDEO TRANSLATION")
print("="*70)
print(f"\nInput:  {VIDEO_PATH}")
print(f"Output: {OUTPUT_DIR}\n")

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# STEP 1: Extract Audio
# ============================================================
print("="*70)
print("STEP 1: Extracting Audio")
print("="*70)

audio_path = os.path.join(OUTPUT_DIR, "russian_audio.wav")

subprocess.run([
    'ffmpeg', '-i', VIDEO_PATH,
    '-vn', '-acodec', 'pcm_s16le',
    '-ar', '16000', '-ac', '1',
    '-y', audio_path
], capture_output=True, check=True)

print(f"✅ Audio extracted: {audio_path}\n")

# ============================================================
# STEP 2: Transcribe Russian Audio (Whisper)
# ============================================================
print("="*70)
print("STEP 2: Transcribing Russian Audio")
print("="*70)
print("Loading Whisper model (this may take a moment)...")

model = whisper.load_model("base")  # base model is fast and accurate enough
result = model.transcribe(audio_path, language="ru")
russian_text = result["text"].strip()

print(f"✅ Russian transcription:")
print(f"   \"{russian_text}\"\n")

# ============================================================
# STEP 3: Translate to Mandarin (NVIDIA API)
# ============================================================
print("="*70)
print("STEP 3: Translating to Mandarin Chinese")
print("="*70)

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

print(f"✅ Mandarin translation:")
print(f"   \"{mandarin_text}\"\n")

# Save translation
translation_file = os.path.join(OUTPUT_DIR, "translation.txt")
with open(translation_file, 'w', encoding='utf-8') as f:
    f.write(f"Russian:\n{russian_text}\n\nMandarin:\n{mandarin_text}\n")

# ============================================================
# STEP 4: Generate Mandarin Speech (gTTS)
# ============================================================
print("="*70)
print("STEP 4: Generating Mandarin Speech")
print("="*70)

from gtts import gTTS

audio_mp3 = os.path.join(OUTPUT_DIR, "mandarin_audio.mp3")
audio_wav = os.path.join(OUTPUT_DIR, "mandarin_audio.wav")

tts = gTTS(text=mandarin_text, lang='zh-CN', slow=False)
tts.save(audio_mp3)

# Convert to WAV for video processing
subprocess.run([
    'ffmpeg', '-i', audio_mp3,
    '-acodec', 'pcm_s16le',
    '-ar', '16000', '-ac', '1',
    '-y', audio_wav
], capture_output=True, check=True)

print(f"✅ Mandarin audio generated: {audio_wav}\n")

# ============================================================
# STEP 5: Create Final Video (Audio Replacement)
# ============================================================
print("="*70)
print("STEP 5: Creating Final Video")
print("="*70)

final_video = os.path.join(OUTPUT_DIR, "IMG_9502_MANDARIN.mp4")

subprocess.run([
    'ffmpeg', '-i', VIDEO_PATH,
    '-i', audio_wav,
    '-c:v', 'copy',
    '-map', '0:v:0',
    '-map', '1:a:0',
    '-shortest',
    '-y',
    final_video
], capture_output=True, check=True)

print(f"✅ Final video created: {final_video}\n")

# ============================================================
# SUMMARY
# ============================================================
print("="*70)
print("✨ PROCESSING COMPLETE!")
print("="*70)
print(f"\n📝 Translation:")
print(f"   Russian:  {russian_text}")
print(f"   Mandarin: {mandarin_text}")
print(f"\n📁 Output Files:")
print(f"   - Translation:    {translation_file}")
print(f"   - Mandarin Audio: {audio_wav}")
print(f"   - Final Video:    {final_video}")
print(f"\n🎬 Open your Mandarin video:")
print(f"   open '{final_video}'")
print(f"\n⚠️  Note: This uses audio replacement, not lip-sync.")
print(f"   For true lip-sync, additional GPU processing is required.\n")
