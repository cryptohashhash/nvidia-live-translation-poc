# NVIDIA Translation POC - Real-Time Streaming Test

Minimal proof-of-concept for testing **NVIDIA Riva + NeMo + Maxine** stack for real-time voice translation and lip-sync.

## 🎯 What This Tests

- **NVIDIA Riva ASR**: Russian speech recognition (streaming)
- **NVIDIA NIM Translation**: Russian → Mandarin translation
- **NVIDIA NeMo TTS**: Mandarin text-to-speech with voice cloning
- **NVIDIA Maxine**: Real-time lip-sync processing
- **WebRTC**: Low-latency video streaming

## 💰 Cost Warning

**$1.11/hour while running** (VM + GPU)

| Resource | Cost |
|----------|------|
| n1-standard-8 VM | $0.38/hour |
| NVIDIA L4 GPU | $0.73/hour |
| **Total** | **$1.11/hour** |

**Estimated test costs:**
- 1 hour: ~$1.11
- 2 hours: ~$2.22
- 4 hours: ~$4.44

**⚠️ IMPORTANT: Run `cleanup.sh` when done to stop billing!**

## 📋 Prerequisites

1. **GCP Account** with billing enabled
2. **gcloud CLI** installed ([Install guide](https://cloud.google.com/sdk/docs/install))
3. **NVIDIA API Key** ([Get it here](https://build.nvidia.com))
4. **Node.js 14+** (for local signaling server)

## 🚀 Quick Start

### 1. Deploy to GCP

```bash
cd deployment

# Set your GCP project ID
export GCP_PROJECT_ID="your-project-id"

# Deploy (takes ~10 minutes)
bash deploy-gcp.sh
```

This will:
- Create 1 VM with NVIDIA L4 GPU
- Install NVIDIA drivers
- Set up Docker + NVIDIA Container Toolkit
- Create firewall rules
- Display external IP address

**Cost starts now: $1.11/hour**

### 2. Set Up NVIDIA Containers

SSH into the instance:

```bash
gcloud compute ssh nvidia-translation-poc --zone=us-central1-a
```

Deploy NVIDIA containers:

```bash
cd /opt/nvidia-poc
bash deploy-nvidia.sh

# Set your NVIDIA API key
export NVIDIA_API_KEY='nvapi-...'

# Start containers
docker-compose up -d

# Wait for models to download (10-15 minutes)
docker-compose logs -f
```

### 3. Start Signaling Server

On the GCP instance:

```bash
cd /opt/nvidia-poc
git clone <your-repo-url>
cd poc-test-app/signaling-server

npm install
npm start
```

### 4. Open Web Interface

Open in your browser:

```
http://<EXTERNAL_IP>:3000
```

You should see:
- **Streamer** button (1 max)
- **Viewer** button (3 max)

### 5. Test the System

**As Streamer:**
1. Click "Streamer" mode
2. Allow camera/microphone access
3. Click "Start Broadcasting"
4. Speak in Russian
5. Watch metrics panel for latency

**As Viewer:**
1. Open in another browser/tab
2. Click "Viewer" mode
3. Click "Connect to Stream"
4. See translated Mandarin video with lip-sync

### 6. Monitor Costs

The web interface shows:
- Current cost per hour
- Elapsed time
- Total cost estimate

**⚠️ Remember: $1.11 every hour while running!**

### 7. Cleanup When Done

**CRITICAL:** Stop billing by running cleanup:

```bash
cd deployment
bash cleanup.sh
```

This will:
- Delete the VM instance
- Show total cost summary
- Stop all billing

## 📊 What to Look For

### ✅ Success Criteria

- **Latency:** End-to-end < 500ms (shown in metrics panel)
- **Voice quality:** Mandarin voice sounds natural
- **Lip-sync:** Mouth movements match Mandarin words
- **Stability:** No crashes during 1-hour test

### 📈 Metrics Tracked

- Audio capture: ~40ms
- ASR (Riva): 80-120ms
- Translation (NIM): 15-30ms
- TTS (NeMo): 100-180ms
- Lip-sync (Maxine): 40-60ms
- **Total:** 325-560ms (target: <500ms)

## 🏗️ Architecture

```
Streamer Browser (Russian)
    ↓ WebRTC
Signaling Server (Node.js)
    ↓
GCP VM + L4 GPU
    ↓
┌─────────────────────────┐
│ NVIDIA Riva ASR         │  Russian audio → Russian text
│ NVIDIA NIM Translation  │  Russian text → Mandarin text
│ NVIDIA NeMo TTS         │  Mandarin text → Mandarin audio
│ NVIDIA Maxine Lip-Sync  │  Mandarin audio + video → synced video
└─────────────────────────┘
    ↓ WebRTC
Viewer Browser (Mandarin)
```

## 📁 Project Structure

```
poc-test-app/
├── frontend/               # Web UI
│   ├── index.html         # Landing page
│   ├── streamer.html      # Streamer interface
│   ├── viewer.html        # Viewer interface
│   ├── css/style.css      # Styling
│   └── js/
│       ├── webrtc.js      # WebRTC client
│       └── metrics.js     # Metrics tracking
├── signaling-server/      # WebSocket server
│   ├── server.js          # Node.js signaling
│   └── package.json
├── gcp-processor/         # NVIDIA pipeline
│   ├── deploy-nvidia.sh   # Deploy containers
│   ├── docker-compose.yml # Container orchestration
│   └── processor.py       # Processing pipeline
└── deployment/            # GCP scripts
    ├── deploy-gcp.sh      # Deploy to GCP
    └── cleanup.sh         # Stop & cleanup
```

## 🔧 Troubleshooting

### "NVIDIA driver not found"

Wait 5 minutes after deployment for driver installation to complete.

```bash
# Check driver status
nvidia-smi
```

### "Docker not working with GPU"

```bash
# Test NVIDIA container toolkit
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

### "Riva models not downloading"

Models take 10-15 minutes to download on first start.

```bash
# Check download progress
docker-compose logs -f riva-asr
```

### "High latency (>1000ms)"

- Check GPU utilization: `nvidia-smi`
- Check network latency: `ping <EXTERNAL_IP>`
- Reduce video quality in browser settings

### "Connection refused on port 3000"

```bash
# Check if signaling server is running
ps aux | grep node

# Check firewall
gcloud compute firewall-rules list | grep nvidia-poc
```

## 🧪 Testing Checklist

- [ ] Deploy GCP instance successfully
- [ ] NVIDIA containers running
- [ ] Signaling server accessible
- [ ] Streamer can broadcast
- [ ] Viewer can watch stream
- [ ] Latency < 500ms
- [ ] Voice quality acceptable
- [ ] Lip-sync visually accurate
- [ ] Run cleanup.sh when done

## 💡 Next Steps After POC

If this POC succeeds:

1. **Scale test:** Test with 10 streams (requires 4 GPUs)
2. **Optimize:** Implement INT8 quantization for lower VRAM
3. **Production:** Deploy full architecture with auto-scaling
4. **Cost reduction:** Use preemptible GPUs (70% discount)

See `/TWO_WAY_STREAMING_ANALYSIS.md` for full production plan.

## 📞 Support

If you encounter issues:

1. Check container logs: `docker-compose logs -f`
2. Check GPU status: `nvidia-smi`
3. Check network: `netstat -tulpn | grep 3000`
4. Review GCP console for errors

## ⚠️ Important Notes

- **Limit:** 1 streamer + 3 viewers max (POC limit)
- **Cost:** $1.11/hour while running
- **Cleanup:** Always run `cleanup.sh` when done
- **API Key:** Keep your NVIDIA API key private
- **Network:** Requires stable internet (5+ Mbps upload)

## 📄 License

POC testing only. Not for production use.

---

**Remember: Run `cleanup.sh` to stop billing! 💰**
