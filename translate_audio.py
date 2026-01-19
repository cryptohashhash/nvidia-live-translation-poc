#!/usr/bin/env python3
"""
NVIDIA API Audio Translation Script
Translates Russian audio to Mandarin Chinese using NVIDIA NIM APIs
"""

import os
import sys
import requests
import json
from pathlib import Path

# NVIDIA API Configuration
API_KEY = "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"
BASE_URL = "https://integrate.api.nvidia.com/v1"

def transcribe_audio(audio_file_path):
    """
    Step 1: Transcribe Russian audio to text using NVIDIA ASR
    Using Canary model for multilingual ASR
    """
    print("🎤 Step 1: Transcribing Russian audio to text...")

    # NVIDIA Canary ASR endpoint
    asr_url = f"{BASE_URL}/audio/transcriptions"

    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }

    with open(audio_file_path, 'rb') as audio_file:
        files = {
            'file': audio_file
        }
        data = {
            'model': 'nvidia/canary-1b',
            'language': 'ru'  # Russian
        }

        try:
            response = requests.post(asr_url, headers=headers, files=files, data=data)
            response.raise_for_status()

            result = response.json()
            russian_text = result.get('text', '')

            print(f"✅ Russian transcription: {russian_text}")
            return russian_text

        except requests.exceptions.RequestException as e:
            print(f"❌ ASR Error: {e}")
            if hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}")
            return None

def translate_text(russian_text):
    """
    Step 2: Translate Russian text to Mandarin using NVIDIA NMT
    """
    print("\n🌐 Step 2: Translating Russian → Mandarin...")

    # NVIDIA NMT endpoint (using LLM for translation as fallback)
    translate_url = f"{BASE_URL}/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "meta/llama-3.1-8b-instruct",  # Using LLM for translation
        "messages": [
            {
                "role": "system",
                "content": "You are a professional translator. Translate the following Russian text to Mandarin Chinese. Only output the translated text, nothing else."
            },
            {
                "role": "user",
                "content": russian_text
            }
        ],
        "temperature": 0.2,
        "max_tokens": 1024
    }

    try:
        response = requests.post(translate_url, headers=headers, json=payload)
        response.raise_for_status()

        result = response.json()
        mandarin_text = result['choices'][0]['message']['content'].strip()

        print(f"✅ Mandarin translation: {mandarin_text}")
        return mandarin_text

    except requests.exceptions.RequestException as e:
        print(f"❌ Translation Error: {e}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def synthesize_speech(mandarin_text, output_path):
    """
    Step 3: Convert Mandarin text to speech using NVIDIA TTS
    """
    print("\n🔊 Step 3: Generating Mandarin speech...")

    # Note: NVIDIA doesn't have direct TTS API in NIM yet
    # This is a placeholder - you'll need to use alternative TTS
    print("⚠️  NVIDIA NIM doesn't currently support Chinese TTS directly.")
    print("💡 Alternative options:")
    print("   1. Use Azure TTS (supports Mandarin)")
    print("   2. Use Google Cloud TTS")
    print("   3. Use local TTS like pyttsx3 or coqui-tts")

    # Save the translated text for manual TTS
    text_output = output_path.replace('.wav', '.txt')
    with open(text_output, 'w', encoding='utf-8') as f:
        f.write(mandarin_text)

    print(f"✅ Mandarin text saved to: {text_output}")
    print("   You can use this text with any TTS service")

    return text_output

def main():
    if len(sys.argv) < 2:
        print("Usage: python translate_audio.py <russian_audio_file>")
        print("Example: python translate_audio.py russian_audio.webm")
        sys.exit(1)

    input_file = sys.argv[1]

    if not os.path.exists(input_file):
        print(f"❌ Error: File '{input_file}' not found")
        sys.exit(1)

    print("="*60)
    print("NVIDIA Audio Translation Pipeline")
    print("Russian → Mandarin")
    print("="*60)
    print(f"\n📁 Input file: {input_file}\n")

    # Step 1: Transcribe Russian audio
    russian_text = transcribe_audio(input_file)
    if not russian_text:
        print("\n❌ Failed to transcribe audio")
        sys.exit(1)

    # Step 2: Translate to Mandarin
    mandarin_text = translate_text(russian_text)
    if not mandarin_text:
        print("\n❌ Failed to translate text")
        sys.exit(1)

    # Step 3: Generate Mandarin speech
    output_file = "mandarin_output.wav"
    result = synthesize_speech(mandarin_text, output_file)

    print("\n" + "="*60)
    print("✨ Translation Complete!")
    print("="*60)
    print(f"\n📝 Russian text: {russian_text}")
    print(f"📝 Mandarin text: {mandarin_text}")
    print(f"\n💾 Next step: Use the Mandarin text with a TTS service")
    print(f"   Or upload to: https://cloud.google.com/text-to-speech")

if __name__ == "__main__":
    main()
