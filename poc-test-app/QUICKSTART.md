# Quick Start Guide - 5 Steps to Test

**Cost: $1.11/hour while running**

## Prerequisites

- GCP account with billing
- gcloud CLI installed
- NVIDIA API key from https://build.nvidia.com

## Step 1: Deploy (10 minutes)

```bash
cd /Users/vlad/Documents/claude-nvidia-transaltion-lypsync/poc-test-app/deployment

export GCP_PROJECT_ID="your-project-id"
bash deploy-gcp.sh
```

**Cost starts: $1.11/hour** ⏰

Save the EXTERNAL_IP shown at the end.

## Step 2: Set Up NVIDIA (15 minutes)

SSH into instance:

```bash
gcloud compute ssh nvidia-translation-poc --zone=us-central1-a
```

Deploy NVIDIA containers:

```bash
cd /opt/nvidia-poc
bash deploy-nvidia.sh

export NVIDIA_API_KEY='nvapi-YOUR-KEY-HERE'
docker-compose up -d
```

Wait for models to download (check with `docker-compose logs -f`).

## Step 3: Start Server (2 minutes)

Install and start signaling server:

```bash
cd /opt/nvidia-poc
npm install
cd signaling-server
npm install
npm start
```

## Step 4: Test (1-2 hours)

Open in browser: `http://EXTERNAL_IP:3000`

**Streamer:**
1. Click "Streamer"
2. Allow camera/mic
3. Start broadcasting
4. Speak in Russian

**Viewer (another tab/browser):**
1. Click "Viewer"
2. Connect to stream
3. Watch Mandarin translation

**Check metrics:**
- Total latency should be < 500ms
- Green = excellent (<500ms)
- Yellow = good (<1000ms)
- Red = poor (>1000ms)

## Step 5: Cleanup (CRITICAL!)

**When done testing:**

```bash
cd /Users/vlad/Documents/claude-nvidia-transaltion-lypsync/poc-test-app/deployment
bash cleanup.sh
```

**This stops billing!** ✅

## Cost Summary

After cleanup, the script will show:
- Runtime hours
- Total cost (e.g., 2 hours = $2.22)

## Troubleshooting

**Container not starting?**
```bash
docker-compose logs -f riva-asr
```

**Can't connect to server?**
```bash
# Check firewall
gcloud compute firewall-rules list | grep nvidia-poc
```

**High latency?**
- Check GPU: `nvidia-smi`
- Reduce video quality
- Check network speed

## What Success Looks Like

✅ End-to-end latency < 500ms
✅ Mandarin voice sounds natural
✅ Lip movements match Mandarin words
✅ No crashes during test
✅ Total cost < $5 for 4-hour test

---

**Don't forget to run cleanup.sh!** 🚨
