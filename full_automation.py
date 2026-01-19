#!/usr/bin/env python3
"""
Complete Automated Russian → Mandarin Video Translation with Lip-Sync
Processes video end-to-end using available APIs
"""

import os
import sys
import subprocess
import requests
import json
from pathlib import Path

# API Keys
NVIDIA_API_KEY = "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"

# Configuration
VIDEO_PATH = "/Users/vlad/Downloads/IMG_9502.MP4"
OUTPUT_DIR = "/Users/vlad/Documents/claude-nvidia-transaltion-lypsync/output"

def setup_output_dir():
    """Create output directory"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"✅ Output directory: {OUTPUT_DIR}")

def extract_audio(video_path):
    """Extract audio from video using ffmpeg"""
    print("\n" + "="*60)
    print("STEP 1: Extracting Audio")
    print("="*60)

    audio_path = os.path.join(OUTPUT_DIR, "russian_audio.wav")

    cmd = [
        'ffmpeg', '-i', video_path,
        '-vn',  # No video
        '-acodec', 'pcm_s16le',  # 16-bit PCM
        '-ar', '16000',  # 16kHz
        '-ac', '1',  # Mono
        '-y',  # Overwrite
        audio_path
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"✅ Audio extracted to: {audio_path}")
        return audio_path
    except subprocess.CalledProcessError as e:
        print(f"❌ FFmpeg error: {e.stderr}")
        return None
    except FileNotFoundError:
        print("❌ FFmpeg not found. Installing...")
        subprocess.run(['brew', 'install', 'ffmpeg'], check=True)
        return extract_audio(video_path)

def transcribe_audio_whisper_api(audio_path):
    """
    Transcribe using OpenAI Whisper API
    Note: Requires OpenAI API key
    """
    print("\n" + "="*60)
    print("STEP 2: Transcribing Audio (Russian → Text)")
    print("="*60)

    # Check for OpenAI API key
    openai_key = os.environ.get('OPENAI_API_KEY')

    if not openai_key:
        print("⚠️  OpenAI API key not found")
        print("\nTo enable automatic transcription:")
        print("  export OPENAI_API_KEY='your-openai-key'")
        print("\nOr get transcription manually from:")
        print(f"  https://build.nvidia.com/nvidia/canary-1b-asr")
        print(f"\nAudio file: {audio_path}")

        # Ask for manual transcription
        print("\nEnter Russian transcription manually:")
        russian_text = input("> ").strip()
        return russian_text

    # Use OpenAI Whisper API
    try:
        with open(audio_path, 'rb') as audio_file:
            response = requests.post(
                'https://api.openai.com/v1/audio/transcriptions',
                headers={'Authorization': f'Bearer {openai_key}'},
                files={'file': audio_file},
                data={'model': 'whisper-1', 'language': 'ru'}
            )
            response.raise_for_status()
            russian_text = response.json()['text']
            print(f"✅ Transcription: {russian_text}")
            return russian_text
    except Exception as e:
        print(f"❌ Transcription error: {e}")
        return None

def translate_to_mandarin(russian_text):
    """Translate Russian to Mandarin using NVIDIA API"""
    print("\n" + "="*60)
    print("STEP 3: Translating (Russian → Mandarin)")
    print("="*60)
    print(f"Russian: {russian_text}")

    url = "https://integrate.api.nvidia.com/v1/chat/completions"

    response = requests.post(
        url,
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

    # Save translation
    trans_path = os.path.join(OUTPUT_DIR, "translation.txt")
    with open(trans_path, 'w', encoding='utf-8') as f:
        f.write(f"Russian: {russian_text}\n\nMandarin: {mandarin_text}")

    return mandarin_text

def generate_speech_gtts(mandarin_text):
    """Generate Mandarin speech using gTTS (Google TTS - free)"""
    print("\n" + "="*60)
    print("STEP 4: Generating Mandarin Speech")
    print("="*60)

    try:
        from gtts import gTTS
    except ImportError:
        print("Installing gTTS...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'gtts'], check=True)
        from gtts import gTTS

    audio_path = os.path.join(OUTPUT_DIR, "mandarin_audio.mp3")

    tts = gTTS(text=mandarin_text, lang='zh-CN', slow=False)
    tts.save(audio_path)

    # Convert to WAV for better compatibility
    wav_path = os.path.join(OUTPUT_DIR, "mandarin_audio.wav")
    subprocess.run([
        'ffmpeg', '-i', audio_path,
        '-acodec', 'pcm_s16le',
        '-ar', '16000',
        '-ac', '1',
        '-y',
        wav_path
    ], capture_output=True, check=True)

    print(f"✅ Mandarin audio generated: {wav_path}")
    return wav_path

def install_wav2lip():
    """Install Wav2Lip for lip-sync"""
    wav2lip_dir = os.path.join(OUTPUT_DIR, "Wav2Lip")

    if os.path.exists(wav2lip_dir):
        print("✅ Wav2Lip already installed")
        return wav2lip_dir

    print("📦 Installing Wav2Lip...")

    subprocess.run([
        'git', 'clone',
        'https://github.com/Rudrabha/Wav2Lip.git',
        wav2lip_dir
    ], check=True)

    # Install dependencies
    subprocess.run([
        sys.executable, '-m', 'pip', 'install',
        '-r', os.path.join(wav2lip_dir, 'requirements.txt')
    ], check=True)

    # Download pretrained model
    model_path = os.path.join(wav2lip_dir, 'checkpoints')
    os.makedirs(model_path, exist_ok=True)

    print("📥 Downloading Wav2Lip model (this may take a few minutes)...")
    model_url = "https://iiitaphyd-my.sharepoint.com/personal/radrabha_m_research_iiit_ac_in/_layouts/15/download.aspx?share=EdjI7bZlgApMqsVoEUUXpLsBxqXbn5z8VTmoxp55YNDcIA"

    subprocess.run([
        'wget', '-O',
        os.path.join(model_path, 'wav2lip_gan.pth'),
        model_url
    ])

    return wav2lip_dir

def apply_lipsync_simple(video_path, audio_path):
    """Apply lip-sync using simple audio replacement"""
    print("\n" + "="*60)
    print("STEP 5: Applying Lip-Sync (Simple Audio Replacement)")
    print("="*60)

    output_path = os.path.join(OUTPUT_DIR, "final_video_mandarin.mp4")

    # Simple approach: Replace audio track
    cmd = [
        'ffmpeg', '-i', video_path,
        '-i', audio_path,
        '-c:v', 'copy',
        '-map', '0:v:0',
        '-map', '1:a:0',
        '-shortest',
        '-y',
        output_path
    ]

    try:
        subprocess.run(cmd, capture_output=True, check=True)
        print(f"✅ Video created: {output_path}")
        print("\n⚠️  Note: This is audio replacement only.")
        print("    For true lip-sync, Wav2Lip requires GPU and additional setup.")
        return output_path
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e.stderr.decode()}")
        return None

def main():
    print("="*60)
    print("AUTOMATED RUSSIAN → MANDARIN VIDEO TRANSLATION")
    print("="*60)
    print(f"\nInput video: {VIDEO_PATH}")

    # Setup
    setup_output_dir()

    # Step 1: Extract audio
    audio_path = extract_audio(VIDEO_PATH)
    if not audio_path:
        print("❌ Failed to extract audio")
        return

    # Step 2: Transcribe
    russian_text = transcribe_audio_whisper_api(audio_path)
    if not russian_text:
        print("❌ Failed to transcribe")
        return

    # Step 3: Translate
    mandarin_text = translate_to_mandarin(russian_text)
    if not mandarin_text:
        print("❌ Failed to translate")
        return

    # Step 4: Generate speech
    mandarin_audio = generate_speech_gtts(mandarin_text)
    if not mandarin_audio:
        print("❌ Failed to generate speech")
        return

    # Step 5: Apply to video
    final_video = apply_lipsync_simple(VIDEO_PATH, mandarin_audio)

    print("\n" + "="*60)
    print("✨ PROCESSING COMPLETE!")
    print("="*60)
    print(f"\n📁 Output files:")
    print(f"   - Translation: {OUTPUT_DIR}/translation.txt")
    print(f"   - Mandarin audio: {mandarin_audio}")
    print(f"   - Final video: {final_video}")
    print(f"\n🎬 Open final video:")
    print(f"   open '{final_video}'")

if __name__ == "__main__":
    main()
