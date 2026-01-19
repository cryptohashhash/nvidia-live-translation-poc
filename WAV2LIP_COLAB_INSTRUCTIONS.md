# Wav2Lip Lip-Sync Instructions (FREE)

## Option 1: Use Existing Colab Notebook (Easiest)

1. Go to this Google Colab notebook:
   https://colab.research.google.com/github/yoyo-nb/thin-plate-spline-motion-model/blob/main/demo.ipynb

2. Or use this popular Wav2Lip Colab:
   https://colab.research.google.com/github/zabique/Wav2Lip/blob/master/Wav2Lip.ipynb

3. Upload your files:
   - Video: `/Users/vlad/Downloads/IMG_9502.MP4`
   - Audio: `/Users/vlad/Documents/claude-nvidia-transaltion-lypsync/output/mandarin_audio.wav`

4. Run the notebook cells

5. Download the output video

**Cost:** FREE (Google Colab free tier)
**Time:** 5-10 minutes

---

## Option 2: Run Locally with GPU

If you have a Mac with M1/M2/M3 chip, I can set up Wav2Lip to run locally.

**Requirements:**
- Mac with Apple Silicon (M1/M2/M3)
- ~5GB disk space
- ~15 minutes setup

---

## For Voice Cloning + Lip Sync

To keep the SAME voice but speaking Mandarin, you need:

### Best Option: **ElevenLabs + Wav2Lip**

**Step 1: Clone voice with ElevenLabs**
- Cost: ~$5 for voice cloning + generation
- Quality: Excellent
- Process:
  1. Upload Russian audio sample
  2. Generate Mandarin speech in cloned voice
  3. Use Wav2Lip for lip-sync (free)

**Step 2: Apply lip-sync**
- Use Wav2Lip (free) as shown above

**Total Cost:** ~$5-10 for testing
**Total Time:** 20-30 minutes

---

## Alternative: Commercial All-in-One Solutions

### 1. **Rask.ai** (Recommended)
- **What it does:** Translation + Voice Cloning + Lip-Sync all in one
- **Cost:** $60/month (includes 200 minutes)
- **Free Trial:** 1 minute free
- **Quality:** Excellent
- **Link:** https://rask.ai

### 2. **HeyGen**
- **Cost:** $24/month (includes 5 minutes)
- **Free Trial:** 1 minute free
- **Quality:** Very good
- **Link:** https://heygen.com

### 3. **Synthesia**
- **Cost:** $30/month
- **Free Trial:** Demo only
- **Link:** https://synthesia.io

---

## Comparison Table

| Solution | Voice Clone | Lip-Sync | Cost | Time | Quality |
|----------|-------------|----------|------|------|---------|
| Wav2Lip (Colab) | ❌ | ✅ | FREE | 10 min | Good |
| ElevenLabs + Wav2Lip | ✅ | ✅ | $5-10 | 30 min | Excellent |
| Rask.ai | ✅ | ✅ | $60/mo | 5 min | Excellent |
| HeyGen | ✅ | ✅ | $24/mo | 5 min | Very Good |

---

## My Recommendation for Testing

**For FREE testing:**
Use Wav2Lip on Google Colab (free) to see if you like the lip-sync quality.

**For voice cloning test ($5-10):**
1. Use ElevenLabs to clone voice and generate Mandarin speech ($5)
2. Use Wav2Lip (free) for lip-sync

**For production ($24-60/month):**
- If doing this regularly: Subscribe to Rask.ai or HeyGen
- If one-time: Use ElevenLabs + Wav2Lip

---

## Google Cloud Costs (For Reference)

If you wanted to host your own solution on Google Cloud:

**Google Cloud TTS (Text-to-Speech):**
- Mandarin synthesis: $16 per 1 million characters
- Your video (~1000 characters): **~$0.02**

**Google Cloud Compute (for Wav2Lip GPU processing):**
- T4 GPU instance: ~$0.35/hour
- Processing time: ~5 minutes
- Cost: **~$0.03**

**Total Google Cloud cost per video: ~$0.05**

BUT you still need voice cloning, which Google doesn't offer.

---

## Next Steps

Would you like me to:

1. ✅ Set up the FREE Wav2Lip solution (Google Colab)?
2. ✅ Create a script to use ElevenLabs voice cloning ($5 test)?
3. ✅ Guide you through Rask.ai free trial (easiest all-in-one)?

Let me know which option you prefer!
