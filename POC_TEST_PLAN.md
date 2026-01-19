# POC Test Application Plan
## Minimal Live Translation + Lip-Sync Test

---

## Overview

**Goal:** Test latency and quality with 1 streamer + 3 viewers for a few hours

**Not for production:** Just validate NVIDIA stack works as expected

**Timeline:** 3-5 days to build, test for 2-4 hours, then shut down

---

## 1. What We'll Build

### 1.1 Architecture

```
┌─────────────────────────────────────────────────────────┐
│           Local Web Page (Browser Interface)            │
│  - Streamer view: Broadcast Russian video/audio        │
│  - Viewer view: Watch translated Mandarin feed         │
└──────────────────────┬──────────────────────────────────┘
                       │ WebRTC
                       ▼
┌─────────────────────────────────────────────────────────┐
│        Simple Node.js Server (localhost:3000)           │
│  - WebRTC signaling                                     │
│  - Route streams to processing server                   │
└──────────────────────┬──────────────────────────────────┘
                       │ Forward to GCP
                       ▼
┌─────────────────────────────────────────────────────────┐
│      GCP VM with NVIDIA L4 GPU (US-Central1)            │
│                                                         │
│  Docker Containers:                                     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │
│  │ NVIDIA Riva │  │ NVIDIA NeMo │  │   Maxine    │   │
│  │ (ASR)       │  │ (TTS)       │  │ (Lip-Sync)  │   │
│  └─────────────┘  └─────────────┘  └─────────────┘   │
│                                                         │
│  Processing Pipeline:                                   │
│  Russian audio → Riva → NIM → NeMo → Maxine → Output  │
└──────────────────────┬──────────────────────────────────┘
                       │ WebRTC
                       ▼
┌─────────────────────────────────────────────────────────┐
│              3 Viewers (Browsers)                       │
│         Receive Mandarin audio + lip-synced video       │
└─────────────────────────────────────────────────────────┘
```

### 1.2 Components

**1. Local Web Interface (HTML/JavaScript)**
- Streamer page: Camera/mic access, broadcast controls
- Viewer page: Video player, quality selector
- Simple UI with latency/quality metrics

**2. Signaling Server (Node.js)**
- WebRTC connection management
- Simple room system (1 room = 1 streamer + viewers)
- Runs on your local machine

**3. GCP Processing Server**
- 1 × n1-standard-8 VM with L4 GPU
- Ubuntu 22.04 LTS
- NVIDIA GPU drivers + Docker
- Riva, NeMo, Maxine containers
- Processing script (Python)

**4. Translation Service**
- NVIDIA NIM API (free tier) for Russian → Mandarin

---

## 2. File Structure

```
/poc-test-app/
├── frontend/
│   ├── index.html              # Main page (choose streamer/viewer)
│   ├── streamer.html           # Streamer broadcast interface
│   ├── viewer.html             # Viewer watching interface
│   ├── js/
│   │   ├── webrtc.js          # WebRTC client code
│   │   └── metrics.js         # Latency/quality monitoring
│   └── css/
│       └── style.css          # Simple styling
│
├── signaling-server/
│   ├── server.js              # Node.js WebRTC signaling
│   ├── package.json
│   └── .env
│
├── gcp-processor/
│   ├── docker-compose.yml     # All NVIDIA containers
│   ├── processor.py           # Main processing pipeline
│   ├── setup.sh              # VM initialization script
│   └── requirements.txt
│
├── deployment/
│   ├── deploy-gcp.sh         # Deploy to GCP
│   └── cleanup.sh            # Shutdown and delete resources
│
└── README.md                 # Setup instructions
```

---

## 3. Implementation Plan

### Day 1: Local Development
**Tasks:**
1. Create HTML/JS frontend (streamer + viewer pages)
2. Build Node.js signaling server
3. Test WebRTC locally (no translation yet)

**Deliverables:**
- Working video call between browser tabs
- Latency measurement working

**Time:** 4-6 hours

---

### Day 2: GCP Setup
**Tasks:**
1. Create GCP VM with L4 GPU
2. Install NVIDIA drivers, Docker
3. Pull NVIDIA Riva, NeMo containers
4. Test individual components

**Deliverables:**
- Riva ASR working (Russian audio → text)
- NeMo TTS working (Mandarin text → audio)
- Maxine SDK installed

**Time:** 6-8 hours (includes waiting for downloads)

---

### Day 3: Integration
**Tasks:**
1. Build Python processing pipeline
2. Connect frontend → signaling → processor
3. Test end-to-end flow
4. Fix bugs

**Deliverables:**
- Working translation pipeline
- Streamer can broadcast, viewers receive translated feed

**Time:** 6-8 hours

---

### Day 4: Testing & Polish
**Tasks:**
1. Measure latency at each stage
2. Test with 1 streamer + 3 viewers
3. Document results
4. Take screenshots/videos

**Deliverables:**
- Test report with metrics
- Demo video
- Known issues list

**Time:** 4-6 hours

---

### Day 5: Cleanup
**Tasks:**
1. Shut down GCP VM
2. Delete all resources
3. Calculate actual costs

**Time:** 30 minutes

---

## 4. Cost Breakdown

### 4.1 Development Phase (Days 1-4)

**GCP Costs:**

| Resource | Spec | Hours | Rate | Cost |
|----------|------|-------|------|------|
| n1-standard-8 VM | 8 vCPU, 30 GB RAM | 96 hours | $0.38/hr | $36.48 |
| NVIDIA L4 GPU | 24 GB VRAM | 96 hours | $0.73/hr | $70.08 |
| Persistent disk | 100 GB SSD | 4 days | $0.17/GB/mo | $2.27 |
| External IP | Static | 4 days | $3.65/mo | $0.49 |
| Egress bandwidth | ~50 GB | | $0.12/GB | $6.00 |
| **Total GCP** | | | | **$115.32** |

**Software/API Costs:**
- NVIDIA Riva: FREE (open source)
- NVIDIA NeMo: FREE (open source)
- NVIDIA Maxine SDK: FREE (requires NGC account)
- NVIDIA NIM Translation: FREE (free tier)
- WebRTC: FREE (no TURN server needed for test)

**Total Development Cost: ~$115**

### 4.2 Testing Phase (2-4 hour live test)

**GCP Costs:**

| Resource | Hours | Rate | Cost |
|----------|-------|------|------|
| VM + GPU | 4 hours | $1.11/hr | $4.44 |
| Bandwidth | ~10 GB | $0.12/GB | $1.20 |
| **Total** | | | **$5.64** |

### 4.3 Total POC Cost

**Conservative estimate:**
- Development: $115
- Testing: $6
- Buffer (10%): $12
- **Total: $133**

**Aggressive estimate (if efficient):**
- Development: $80 (shut down VM when not actively working)
- Testing: $5
- **Total: $85**

**Expected: $85-135 for complete POC**

---

## 5. GCP Setup Commands

### 5.1 Create VM with L4 GPU

```bash
# Set project
gcloud config set project YOUR_PROJECT_ID

# Create VM with L4 GPU
gcloud compute instances create nvidia-translation-test \
  --zone=us-central1-a \
  --machine-type=n1-standard-8 \
  --accelerator=type=nvidia-l4,count=1 \
  --maintenance-policy=TERMINATE \
  --image-family=ubuntu-2204-lts \
  --image-project=ubuntu-os-cloud \
  --boot-disk-size=100GB \
  --boot-disk-type=pd-ssd \
  --metadata-from-file=startup-script=setup.sh

# Cost: ~$1.11/hour (VM + GPU)
```

### 5.2 Install NVIDIA Stack

```bash
# SSH into VM
gcloud compute ssh nvidia-translation-test --zone=us-central1-a

# Install NVIDIA drivers
sudo apt-get update
sudo apt-get install -y nvidia-driver-535 nvidia-utils-535

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# Restart Docker
sudo systemctl restart docker

# Test GPU
nvidia-smi
```

### 5.3 Deploy NVIDIA Containers

```bash
# Pull Riva ASR
docker pull nvcr.io/nvidia/riva/riva-speech:2.14.0

# Pull NeMo (for TTS)
docker pull nvcr.io/nvidia/nemo:24.01.speech

# Download Maxine SDK (requires manual download from NGC)
# https://catalog.ngc.nvidia.com/orgs/nvidia/teams/maxine/resources/maxine_audio2face_sdk
```

---

## 6. Testing Procedure

### 6.1 Pre-Test Checklist

- [ ] GCP VM is running
- [ ] All Docker containers started
- [ ] Signaling server running locally
- [ ] Opened firewall ports (3000, 8080, 50051)
- [ ] Test NVIDIA Riva: `curl localhost:50051/health`
- [ ] Test NeMo: `docker logs nemo-tts`

### 6.2 Test Scenarios

**Test 1: Latency Measurement (30 min)**
- 1 streamer speaking Russian
- Measure time from speech to viewer hearing Mandarin
- Target: <500ms

**Test 2: Quality Assessment (30 min)**
- Record 5-minute Russian broadcast
- Native Mandarin speaker evaluates translation quality
- Check lip-sync accuracy visually

**Test 3: Multi-Viewer (30 min)**
- 1 streamer + 3 viewers
- Measure if latency increases
- Check GPU utilization

**Test 4: Two-Way (30 min)**
- Streamer ↔ 1 active viewer (bidirectional)
- Measure latency in both directions
- Check GPU load

**Test 5: Stress Test (30 min)**
- Push to 6-8 simultaneous streams (if GPU allows)
- Find breaking point
- Document errors

### 6.3 Metrics to Collect

**Latency Breakdown:**
- Audio capture: __ms
- Network (client → GCP): __ms
- Riva ASR: __ms
- Translation (NIM): __ms
- NeMo TTS: __ms
- Maxine lip-sync: __ms
- Network (GCP → client): __ms
- **Total:** __ms

**Quality Metrics:**
- Transcription accuracy: __%
- Translation quality: __/10 (human eval)
- Lip-sync accuracy: __/10 (visual eval)
- Audio quality: __/10 (clarity)

**Resource Usage:**
- GPU utilization: __%
- VRAM usage: __GB / 24GB
- CPU usage: __%
- Network bandwidth: __Mbps

---

## 7. Expected Results

### 7.1 Success Criteria

- ✅ End-to-end latency: 300-600ms
- ✅ Translation quality: 7/10 or better
- ✅ Lip-sync visually acceptable
- ✅ Handles 1 streamer + 3 viewers without crash
- ✅ GPU stays under 80% utilization

### 7.2 Deliverables

1. **Test Report (PDF):**
   - Latency measurements
   - Quality assessments
   - Screenshots
   - Cost breakdown

2. **Demo Video (2-3 min):**
   - Show streamer broadcasting
   - Show viewer receiving translation
   - Highlight latency counter

3. **Code Repository:**
   - All source code
   - Deployment scripts
   - README with instructions

---

## 8. Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| NVIDIA containers won't start | Medium | High | Pre-test with smaller models |
| Latency >1 second | Medium | Medium | Acceptable for POC, document findings |
| GPU out of memory | Low | Medium | Test with 1-2 streams first |
| Translation quality poor | Low | Medium | Use NVIDIA NIM (proven quality) |
| GCP costs exceed $200 | Low | Low | Set budget alert at $150 |

---

## 9. Post-Test Actions

### 9.1 If Successful

1. Document findings in report
2. Share results with stakeholders
3. Plan Phase 2 (scale to 10 streams)
4. Keep code for reference

### 9.2 If Issues Found

1. Document all errors
2. Research solutions
3. Decide: fix and retry OR pivot to alternative stack

### 9.3 Cleanup

```bash
# Stop all containers
docker stop $(docker ps -aq)

# Delete GCP VM
gcloud compute instances delete nvidia-translation-test \
  --zone=us-central1-a

# Verify deletion
gcloud compute instances list

# Check final costs
gcloud billing accounts describe ACCOUNT_ID
```

---

## 10. Next Steps (After POC)

**If POC succeeds:**

**Phase 2: Small Deployment (Week 5-6)**
- Scale to 10 streams
- Add basic authentication
- Deploy proper signaling server
- **Cost:** ~$2,500/month

**Phase 3: MVP (Week 7-10)**
- Scale to 50 streams
- Add billing system
- Web dashboard
- **Cost:** ~$5,500/month

---

## 11. What I'll Build for You

### Day 1 Deliverables

**1. Frontend (`frontend/`)**

Files:
- `index.html` - Landing page (choose role)
- `streamer.html` - Broadcast interface
- `viewer.html` - Watch interface
- `js/webrtc.js` - WebRTC client
- `js/metrics.js` - Latency tracking

**2. Signaling Server (`signaling-server/`)**

Files:
- `server.js` - WebRTC signaling
- `package.json`

**3. Deployment Scripts (`deployment/`)**

Files:
- `setup-gcp.sh` - Create VM, install everything
- `start-test.sh` - Launch all services
- `stop-test.sh` - Shutdown
- `cleanup.sh` - Delete resources

**4. Documentation**

Files:
- `README.md` - Complete setup guide
- `TESTING.md` - Test procedures
- `TROUBLESHOOTING.md` - Common issues

---

## 12. Timeline Summary

| Day | Tasks | Deliverables | Your Time |
|-----|-------|--------------|-----------|
| 1 | Build frontend + signaling | Local video call working | 1 hr (testing) |
| 2 | Setup GCP, install NVIDIA | GPU containers running | 1 hr (testing) |
| 3 | Integrate pipeline | Translation working | 2 hr (testing) |
| 4 | Testing & measurements | Test report | 4 hr (testing) |
| 5 | Cleanup | Final costs | 30 min |

**Total development time:** 20-30 hours (me)
**Your testing time:** 8-10 hours
**Total cost:** $85-135

---

## 13. Ready to Start?

I can build this in 3-5 days. Would you like me to:

1. ✅ **Start now** - Create all the files and scripts
2. ⏸️ **Wait** - You review the plan first
3. 🔄 **Modify** - Change something in the plan

**If we start now, I'll begin with:**
- Creating the frontend HTML/JS files
- Building the Node.js signaling server
- Writing the GCP deployment script

Let me know!

---

## Cost Summary

**POC Total Cost: $85-135**

Breakdown:
- GCP VM (4 days development): $80-100
- GCP testing (4 hours): $5-10
- NVIDIA software: $0 (all free)
- Your time: ~10 hours testing

**This validates the entire NVIDIA stack before committing to production deployment.**
