# 🎉 POC Test Link - Ready to Use!

**Status:** ✅ LIVE and RUNNING (WebRTC Fixed!)
**Date:** January 19, 2026
**Time Restarted:** ~8:00 AM ET (with WebRTC fixes)

---

## 🌐 Test Link (Share This!)

**URL:** http://34.138.147.138:3000

**⚠️ Note:** IP address changed from 34.148.114.2 to **34.138.147.138**
(This happens when stopping/starting instances)

---

## 💰 Current Cost

**Billing Status:** ✅ ACTIVE
**Cost:** $1.11/hour
**Started:** ~7:08 AM ET

**Estimated costs:**
- 1 hour: $1.11
- 2 hours: $2.22
- 4 hours: $4.44
- 8 hours: $8.88

---

## 🚀 How to Test

### Option 1: Quick Test (2 Browser Tabs)

**Tab 1 - Streamer:**
1. Open: http://34.138.147.138:3000
2. Click **"Streamer"**
3. Allow camera/microphone (click "Allow" in browser)
4. Click **"Start Broadcasting"**

**Tab 2 - Viewer:**
1. Open: http://34.138.147.138:3000 (in new tab)
2. Click **"Viewer"**
3. Click **"Connect to Stream"**
4. You should see the streamer's video!

### Option 2: Test with Friends

**Share this with testers:**
```
🎬 Test NVIDIA Translation POC

URL: http://34.138.147.138:3000

Instructions:
1. Open the link in Chrome or Safari (not Telegram browser!)
2. Choose "Streamer" or "Viewer" mode
3. For Streamer: Allow camera/mic access
4. For Viewer: Connect to watch the stream

Limits: 1 streamer + 3 viewers max (POC test)
```

---

## ✅ System Status

**All components running:**
- ✅ VM instance: nvidia-translation-poc
- ✅ NVIDIA L4 GPU (23GB)
- ✅ Signaling server (port 3000)
- ✅ Web interface
- ✅ WebSocket connections (ws://34.138.147.138:3000)

**What's working:**
- ✅ Web UI
- ✅ WebRTC video streaming (FIXED - streamer → viewer now works!)
- ✅ Signaling server (with proper peer connection routing)
- ⏳ NVIDIA translation (not deployed yet - saves costs)

**Recent fixes:**
- ✅ Fixed streamer creating peer connections for multiple viewers
- ✅ Fixed signaling server routing offers/ICE candidates to specific viewers
- ✅ Viewer should now receive video stream from streamer

---

## 🎮 For Full Translation Testing (Optional)

If you want to test the actual Russian → Mandarin translation:

```bash
# SSH into instance
gcloud compute ssh nvidia-translation-poc --zone=us-east1-c

# Deploy NVIDIA containers
cd /opt/nvidia-poc/gcp-processor
export NVIDIA_API_KEY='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'
bash deploy-nvidia.sh
docker-compose up -d
```

**Note:** This downloads ~10GB models and takes 10-15 minutes

---

## 🔧 Troubleshooting

### "Failed to access camera/microphone"

**Solution:** Use Chrome or Safari, not Telegram in-app browser

1. Copy link: http://34.138.147.138:3000
2. Open in Safari (iPhone) or Chrome (desktop/Android)
3. Allow camera/mic when prompted

### "Failed to connect to server"

**Check if signaling server is running:**
```bash
gcloud compute ssh nvidia-translation-poc --zone=us-east1-c \
  --command="tail -20 /tmp/signaling-server.log"
```

**Restart signaling server if needed:**
```bash
gcloud compute ssh nvidia-translation-poc --zone=us-east1-c \
  --command="pkill -f 'node server.js' && cd /opt/nvidia-poc/signaling-server && nohup node server.js > /tmp/signaling-server.log 2>&1 &"
```

### Can't connect as viewer

1. Make sure streamer started broadcasting first
2. Hard refresh the page (Cmd+Shift+R or Ctrl+Shift+R)
3. Check browser console for errors

---

## 🛑 Stop Billing When Done Testing

### Option 1: Stop Instance (Save for Later)
```bash
gcloud compute instances stop nvidia-translation-poc --zone=us-east1-c
```
**Cost:** ~$0.03/hour (storage only)
**Can restart later:** Yes

### Option 2: Delete Everything (Completely Done)
```bash
cd /Users/vlad/Documents/claude-nvidia-transaltion-lypsync/poc-test-app/deployment
bash cleanup.sh
```
**Cost:** $0/hour
**Can restart later:** No (need full redeployment)

---

## 📊 System Info

**Instance Details:**
- Name: nvidia-translation-poc
- Zone: us-east1-c
- Machine: g2-standard-8
- GPU: NVIDIA L4 (23GB VRAM)
- External IP: **34.138.147.138**
- Internal IP: 10.142.0.2

**Software:**
- NVIDIA Driver: 550.127.05
- CUDA: 12.4
- Docker: 29.1.5
- Node.js: v18.20.8

---

## 📱 Share This Link

**For testers, just share:**

```
Test link: http://34.138.147.138:3000

Use Chrome or Safari (not Telegram browser)
Choose Streamer or Viewer mode
```

---

## ⚠️ Important Notes

1. **Browser compatibility:** Works best in Chrome/Safari
2. **Camera/mic permissions:** Must click "Allow"
3. **HTTPS warning:** Ignore "Not Secure" - this is expected for HTTP
4. **Capacity limits:** 1 streamer + 3 viewers (POC limits)
5. **Cost awareness:** $1.11/hour while running

---

**🎬 Your POC is live and ready for testing!**

**Test link:** http://34.138.147.138:3000
