# 🚀 Restart Instructions (After Stop)

**Instance:** nvidia-translation-poc
**IP Address:** 34.148.114.2
**Cost when running:** $1.11/hour

---

## Quick Restart (5 minutes)

### Step 1: Start VM
```bash
gcloud compute instances start nvidia-translation-poc \
  --zone=us-east1-c \
  --project=tiktok-via-antigravity
```
⏱️ Wait 2 minutes for boot

### Step 2: Restart Signaling Server
```bash
gcloud compute ssh nvidia-translation-poc \
  --zone=us-east1-c \
  --project=tiktok-via-antigravity \
  --command="cd /opt/nvidia-poc/signaling-server && nohup node server.js > /tmp/signaling-server.log 2>&1 &"
```
⏱️ Takes 10 seconds

### Step 3: Test
Open in browser: **http://34.148.114.2:3000**

---

## Verify Everything Works

### Check if server is running:
```bash
gcloud compute ssh nvidia-translation-poc --zone=us-east1-c \
  --command="ps aux | grep 'node server.js' | grep -v grep"
```

### Check server logs:
```bash
gcloud compute ssh nvidia-translation-poc --zone=us-east1-c \
  --command="tail -20 /tmp/signaling-server.log"
```

### Check if GPU is detected:
```bash
gcloud compute ssh nvidia-translation-poc --zone=us-east1-c \
  --command="nvidia-smi"
```

---

## If IP Address Changed (Rare)

If the IP changed, you'll need to update WebSocket URLs:

```bash
# Get new IP
NEW_IP=$(gcloud compute instances describe nvidia-translation-poc \
  --zone=us-east1-c \
  --format='get(networkInterfaces[0].accessConfigs[0].natIP)')

echo "New IP: $NEW_IP"

# Update frontend files
gcloud compute ssh nvidia-translation-poc --zone=us-east1-c \
  --command="cd /opt/nvidia-poc/frontend && \
  find . -type f \( -name '*.html' -o -name '*.js' \) \
  -exec sed -i 's|ws://[0-9.]*:3000|ws://$NEW_IP:3000|g' {} \;"
```

---

## Stop Again When Done Testing

```bash
gcloud compute instances stop nvidia-translation-poc --zone=us-east1-c
```

---

## Delete Everything (When Completely Done)

```bash
cd /Users/vlad/Documents/claude-nvidia-transaltion-lypsync/poc-test-app/deployment
bash cleanup.sh
```

---

## Cost Tracking

- **Running:** $1.11/hour
- **Stopped:** $0.03/hour (storage only)
- **Deleted:** $0/hour

**Current status:** Stopped (saving $1.08/hour)
