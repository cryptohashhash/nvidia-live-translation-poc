# Complete Guide: Voice Cloning + Lip-Sync

## 🎯 Your Goal
Create a Mandarin video where:
- ✅ The person speaks in Mandarin
- ✅ Voice sounds like the original speaker
- ✅ Lip movements match Mandarin words

---

## 💰 Cost Breakdown for Testing

### FREE Option (No Voice Cloning)
**Wav2Lip on Google Colab**
- Cost: FREE
- Quality: Good lip-sync, generic Mandarin voice
- Time: 10 minutes
- Best for: Testing if lip-sync quality is acceptable

### Budget Option ($5-15)
**ElevenLabs Voice Cloning + Wav2Lip**
- Voice cloning: $5 (ElevenLabs starter credits)
- Lip-sync: FREE (Wav2Lip)
- Quality: Excellent voice clone, good lip-sync
- Time: 30 minutes total
- Best for: High quality on budget

### Premium Option ($24-60/month)
**Rask.ai or HeyGen** (All-in-one commercial service)
- Cost: $24-60/month subscription
- Free trial: 1 minute video
- Quality: Professional grade
- Time: 5 minutes
- Best for: Regular production work

---

## 🚀 Step-by-Step: Budget Option ($5-15)

This gives you the best quality for testing!

### Phase 1: Voice Cloning with ElevenLabs ($5)

1. **Sign up for ElevenLabs**
   - Go to: https://elevenlabs.io
   - Create account (get $5 free credits)
   - Or pay $5 for 30,000 characters

2. **Clone the voice**
   - Click "Voices" → "Add Voice" → "Instant Voice Cloning"
   - Upload: `/Users/vlad/Documents/claude-nvidia-transaltion-lypsync/output/russian_audio.wav`
   - Name it: "Russian Speaker"
   - Click "Add Voice"

3. **Generate Mandarin speech**
   - Select your cloned voice
   - Paste Mandarin text:
     ```
     关于俄罗斯城市与中国人民共和国之间的无需签证政策，做出这个决定是非常重要的。我们在会谈中并没有讨论这个问题，但我希望能将我对这个决定的祝贺和感谢传达给主席。这个决定对吸引数以千万的俄罗斯公民前往中国是非常有利的，这必然会导致俄罗斯城市前往中国的旅客人数大幅增加。这种情况将有助于促进商业发展和增进两国之间的文化和个人联系。请将我的祝贺和感谢传达给中国人民共和国的领导层和我们的朋友，中国人民共和国主席习近平。我们也会做出同样的回应。感谢您的支持。
     ```
   - Click "Generate"
   - Download the audio as `mandarin_cloned_voice.wav`

**Cost so far: $5**

---

### Phase 2: Lip-Sync with Wav2Lip (FREE)

**Option A: Google Colab (Easiest)**

1. Open this Colab notebook:
   https://colab.research.google.com/github/zabique/Wav2Lip/blob/master/Wav2Lip.ipynb

2. In Colab:
   - Runtime → Change runtime type → GPU
   - Run all cells (click ▶ buttons)

3. Upload files when prompted:
   - Video: `IMG_9502.MP4`
   - Audio: `mandarin_cloned_voice.wav` (from ElevenLabs)

4. Download the result

**Option B: HuggingFace Space (Even Easier!)**

1. Go to: https://huggingface.co/spaces/ThuyNT/Wav2Lip
2. Upload your video and Mandarin audio
3. Click "Submit"
4. Download result

**Total Cost: $5**
**Total Time: 30-40 minutes**
**Quality: Professional**

---

## 🎁 FREE Test Option (No Money Spent)

### Use Rask.ai Free Trial

1. **Sign up for Rask.ai**
   - Go to: https://rask.ai
   - Create free account
   - Get 1 minute free translation

2. **Upload your video**
   - Upload `IMG_9502.MP4`
   - Select: Russian → Mandarin Chinese
   - Enable: "Voice cloning" + "Lip-sync"
   - Click "Translate"

3. **Download result**
   - Wait 5-10 minutes
   - Download your 1-minute test

**Cost: FREE (1 minute)**
**Quality: Professional**
**Easiest option to test!**

If you like it:
- Pay $60/month for 200 minutes
- Or $150/month for 500 minutes

---

## 📊 Quality Comparison

| Method | Voice Quality | Lip-Sync | Accent | Cost |
|--------|---------------|----------|--------|------|
| gTTS (current) | Generic | N/A | Chinese | FREE |
| ElevenLabs + Wav2Lip | Cloned | Good | Slight accent | $5 |
| Rask.ai | Cloned | Excellent | Natural | FREE trial/$60 |
| HeyGen | Cloned | Excellent | Natural | FREE trial/$24 |

---

## 🎬 My Recommendation

**For quick test (5 minutes):**
Try Rask.ai free trial - it does everything automatically!

**For best quality on budget:**
Use ElevenLabs ($5) + Wav2Lip (free) = $5 total

**For production:**
If you're doing this regularly, get Rask.ai subscription ($60/month for 200 minutes)

---

## 📝 Files You Already Have

Located in: `/Users/vlad/Documents/claude-nvidia-transaltion-lypsync/output/`

✅ Original video: `/Users/vlad/Downloads/IMG_9502.MP4`
✅ Russian audio: `russian_audio.wav`
✅ Mandarin text: `translation.txt`
✅ Mandarin audio (generic voice): `mandarin_audio.wav`
✅ Video with Mandarin audio (no lip-sync): `IMG_9502_MANDARIN.mp4`

**Next step:**
- Use Mandarin text for ElevenLabs voice cloning
- Or upload video directly to Rask.ai

---

## ❓ Which Option Do You Want to Try?

1. **Rask.ai FREE trial** (easiest, 5 minutes)
2. **ElevenLabs + Wav2Lip** ($5, best quality/price)
3. **Local Wav2Lip setup** (free but complex)

Let me know and I'll guide you through it!
