#!/bin/bash

# Simple script to process the video with manual transcription input

VIDEO="/Users/vlad/Downloads/IMG_9502.MP4"
OUTPUT_DIR="/Users/vlad/Documents/claude-nvidia-transaltion-lypsync/output"
AUDIO="$OUTPUT_DIR/russian_audio.wav"

echo "============================================================"
echo "Step 1: Extract Audio"
echo "============================================================"

mkdir -p "$OUTPUT_DIR"

ffmpeg -i "$VIDEO" \
    -vn \
    -acodec pcm_s16le \
    -ar 16000 \
    -ac 1 \
    -y \
    "$AUDIO"

echo "✅ Audio extracted: $AUDIO"
echo ""
echo "============================================================"
echo "Step 2: Transcribe Audio"
echo "============================================================"
echo ""
echo "Please transcribe the audio using one of these options:"
echo ""
echo "Option 1 - NVIDIA Canary (Recommended):"
echo "  1. Go to: https://build.nvidia.com/nvidia/canary-1b-asr"
echo "  2. Upload: $AUDIO"
echo "  3. Select language: Russian"
echo "  4. Copy the transcription"
echo ""
echo "Option 2 - Play audio and listen:"
echo "  afplay '$AUDIO'"
echo ""
echo -n "Enter the Russian transcription: "
read RUSSIAN_TEXT

if [ -z "$RUSSIAN_TEXT" ]; then
    echo "❌ No transcription provided"
    exit 1
fi

echo ""
echo "============================================================"
echo "Step 3-5: Translate and Generate Video"
echo "============================================================"

python3 - <<END
import subprocess
import requests
import sys
import os

NVIDIA_API_KEY = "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"
OUTPUT_DIR = "$OUTPUT_DIR"
VIDEO = "$VIDEO"
RUSSIAN_TEXT = """$RUSSIAN_TEXT"""

print(f"Russian: {RUSSIAN_TEXT}")
print("\\nTranslating to Mandarin...")

# Translate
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
                "content": RUSSIAN_TEXT
            }
        ],
        "temperature": 0.2,
        "max_tokens": 1024
    }
)

mandarin_text = response.json()['choices'][0]['message']['content'].strip()
print(f"✅ Mandarin: {mandarin_text}")

# Save translation
with open(f"{OUTPUT_DIR}/translation.txt", 'w', encoding='utf-8') as f:
    f.write(f"Russian: {RUSSIAN_TEXT}\\n\\nMandarin: {mandarin_text}")

# Generate speech using gTTS
print("\\nGenerating Mandarin speech...")
try:
    from gtts import gTTS
except ImportError:
    print("Installing gTTS...")
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'gtts'], check=True)
    from gtts import gTTS

audio_mp3 = f"{OUTPUT_DIR}/mandarin_audio.mp3"
audio_wav = f"{OUTPUT_DIR}/mandarin_audio.wav"

tts = gTTS(text=mandarin_text, lang='zh-CN', slow=False)
tts.save(audio_mp3)

# Convert to WAV
subprocess.run([
    'ffmpeg', '-i', audio_mp3,
    '-acodec', 'pcm_s16le',
    '-ar', '16000',
    '-ac', '1',
    '-y',
    audio_wav
], capture_output=True, check=True)

print(f"✅ Mandarin audio: {audio_wav}")

# Replace audio in video
print("\\nCreating final video...")
final_video = f"{OUTPUT_DIR}/final_video_mandarin.mp4"

subprocess.run([
    'ffmpeg', '-i', VIDEO,
    '-i', audio_wav,
    '-c:v', 'copy',
    '-map', '0:v:0',
    '-map', '1:a:0',
    '-shortest',
    '-y',
    final_video
], capture_output=True, check=True)

print(f"✅ Final video: {final_video}")
print("\\n" + "="*60)
print("✨ DONE!")
print("="*60)
print(f"\\nOpen your video:")
print(f"  open '{final_video}'")
END
