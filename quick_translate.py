#!/usr/bin/env python3
"""
Quick Russian → Mandarin Translation
Paste Russian text, get Mandarin output instantly
"""

import requests

API_KEY = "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"

def translate(russian_text):
    url = "https://integrate.api.nvidia.com/v1/chat/completions"

    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "meta/llama-3.1-8b-instruct",  # Using general LLM for better translation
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

    return response.json()['choices'][0]['message']['content'].strip()

if __name__ == "__main__":
    import sys

    print("="*50)
    print("Russian → Mandarin Quick Translator")
    print("="*50)

    # Accept text as command line argument or interactive input
    if len(sys.argv) > 1:
        russian_text = " ".join(sys.argv[1:])
    else:
        print("\nPaste Russian text (press Enter twice to translate):\n")

        lines = []
        try:
            while True:
                line = input()
                if line == "":
                    if lines:
                        break
                else:
                    lines.append(line)
        except EOFError:
            pass

        russian_text = "\n".join(lines)

    if not russian_text.strip():
        print("❌ No text provided")
        exit(1)

    print("\n🌐 Translating...")

    try:
        mandarin = translate(russian_text)
        print("\n✅ Mandarin Translation:")
        print("-"*50)
        print(mandarin)
        print("-"*50)

        # Save to file
        with open("translation_output.txt", "w", encoding="utf-8") as f:
            f.write(f"Russian:\n{russian_text}\n\n")
            f.write(f"Mandarin:\n{mandarin}\n")

        print("\n💾 Saved to: translation_output.txt")

    except Exception as e:
        print(f"\n❌ Error: {e}")
