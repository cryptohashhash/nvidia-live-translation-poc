# Quick Start Guide: Russian → Mandarin Video Translation

## ✅ Your NVIDIA API Key is Working!

**Status:** Your API key works with NVIDIA's translation models.

**What Works:**
- ✅ NVIDIA Riva Translate (text translation)
- ✅ NVIDIA Canary ASR (speech recognition for Russian)

**What Doesn't Have REST API:**
- ❌ Canary ASR (requires gRPC setup, not simple web API)
- ❌ Mandarin TTS (not available in NVIDIA NIM)

---

## 🚀 Simplest Workflow (No Coding Required)

### Step 1: Extract Audio from Video
Open `test-page.html` in your browser:
```bash
open test-page.html
```

1. Upload your Russian video
2. Click "Extract Audio"
3. Download the Russian audio file

### Step 2: Transcribe Russian Audio
Go to: https://build.nvidia.com/nvidia/canary-1b-asr

1. Sign in with your NVIDIA account (lucasnfreddie@gmail.com)
2. Upload the Russian audio file
3. Select language: **Russian**
4. Copy the transcription text

### Step 3: Translate to Mandarin (Using Python)
```bash
python3 complete_pipeline.py skip "YOUR_RUSSIAN_TEXT_HERE"
```

This will output Mandarin Chinese text.

### Step 4: Generate Mandarin Speech

**Option A - Google Cloud TTS (Free Trial):**
1. Go to: https://cloud.google.com/text-to-speech
2. Paste Mandarin text
3. Select voice: `zh-CN-Wavenet-A` (female) or `zh-CN-Wavenet-C` (male)
4. Download audio

**Option B - Azure TTS (Free Tier):**
1. Go to: https://azure.microsoft.com/en-us/products/ai-services/text-to-speech
2. Try the demo
3. Select language: `Chinese (Mandarin, Simplified)`
4. Download audio

### Step 5: Lip-Sync (If Available)
Currently, NVIDIA Maxine Audio2Face requires desktop SDK installation.

**Alternative:** Use Wav2Lip (free, open-source)
- GitHub: https://github.com/Rudrabha/Wav2Lip
- Web demo: https://huggingface.co/spaces/helloworld/Wav2Lip

---

## 💻 Alternative: Fully Automated Script

If you have additional API keys (OpenAI, Google, Azure), I can create a fully automated script that:

1. Extracts audio from video
2. Transcribes Russian using Whisper API
3. Translates using NVIDIA API
4. Generates Mandarin speech using Google/Azure TTS
5. Syncs lips using Wav2Lip

Let me know if you want this!

---

## 📊 Test Results

Your NVIDIA API key was tested successfully:

```
✅ API Key Valid
✅ Translation Model: nvidia/riva-translate-4b-instruct-v1.1
✅ Test Translations:
   - "Привет, как дела?" → "你好，一切都好吗？"
   - "Я люблю программировать" → "我喜欢编程"
```

---

## 🔧 Files in This Project

- `test-page.html` - Web interface for file handling
- `complete_pipeline.py` - Python script for translation
- `nvidia_translation_test.py` - API test script
- `translate_audio.py` - Original audio translation script

---

## 💡 Recommendation

For the fastest test of "end result quality":

1. **Use the web workflow above** (no complex setup)
2. **Manual steps are fine** for testing quality
3. **Once you like the quality**, we can automate everything

This lets you see if NVIDIA's translation quality + external TTS quality meets your needs before investing time in automation.

---

## Sources:
- [NVIDIA Canary ASR Model](https://build.nvidia.com/nvidia/canary-1b-asr/api)
- [NVIDIA Canary Technical Blog](https://developer.nvidia.com/blog/new-standard-for-speech-recognition-and-translation-from-the-nvidia-nemo-canary-model/)
- [NVIDIA Build Speech Models](https://build.nvidia.com/explore/speech)
