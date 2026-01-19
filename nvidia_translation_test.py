#!/usr/bin/env python3
"""
NVIDIA Translation API Test
Tests the NVIDIA Riva Translate model with your API key
"""

import requests
import json

# Your NVIDIA API credentials
API_KEY = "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"
BASE_URL = "https://integrate.api.nvidia.com/v1"

def test_text_translation(russian_text):
    """
    Test NVIDIA Riva Translate model
    """
    print("🌐 Testing NVIDIA Riva Translate (Russian → Chinese)...")
    print(f"Input: {russian_text}\n")

    url = f"{BASE_URL}/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    # Using Llama 3.1 for better translation quality
    payload = {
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

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()

        result = response.json()
        translation = result['choices'][0]['message']['content']

        print("✅ Translation successful!")
        print(f"Mandarin output: {translation}\n")

        return translation

    except requests.exceptions.RequestException as e:
        print(f"❌ Error: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return None

def main():
    print("="*60)
    print("NVIDIA Translation API Test")
    print("="*60)
    print()

    # Test with sample Russian text
    test_texts = [
        "Привет, как дела?",  # Hello, how are you?
        "Добро пожаловать в наш магазин",  # Welcome to our store
        "Я люблю программировать",  # I love programming
    ]

    for i, russian_text in enumerate(test_texts, 1):
        print(f"\n--- Test {i}/{len(test_texts)} ---")
        test_text_translation(russian_text)

    print("\n" + "="*60)
    print("Test completed!")
    print("="*60)

if __name__ == "__main__":
    main()
