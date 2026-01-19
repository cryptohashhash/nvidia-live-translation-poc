#!/bin/bash

#############################################################
# GCP Deployment Script for NVIDIA Translation POC
# Cost: $1.11/hour ($0.38 VM + $0.73 GPU)
# Resources: 1 × n1-standard-8 + 1 × NVIDIA L4 GPU
#############################################################

set -e

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ID="${GCP_PROJECT_ID:-}"
REGION="${GCP_REGION:-us-central1}"
ZONE="${GCP_ZONE:-us-central1-a}"
INSTANCE_NAME="nvidia-translation-poc"
MACHINE_TYPE="n1-standard-8"
GPU_TYPE="nvidia-l4"
GPU_COUNT="1"
DISK_SIZE="100"

# Cost tracking
COST_PER_HOUR=1.11
START_TIME=$(date +%s)

echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   NVIDIA Translation POC - GCP Deployment             ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}❌ Error: gcloud CLI not found${NC}"
    echo "Please install: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check if project ID is set
if [ -z "$PROJECT_ID" ]; then
    echo -e "${YELLOW}⚠️  GCP_PROJECT_ID not set${NC}"
    echo -n "Enter your GCP project ID: "
    read PROJECT_ID

    if [ -z "$PROJECT_ID" ]; then
        echo -e "${RED}❌ Error: Project ID is required${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}✅ Using GCP project: $PROJECT_ID${NC}"
echo ""

# Set project
gcloud config set project "$PROJECT_ID"

# Enable required APIs
echo -e "${BLUE}📦 Enabling required APIs...${NC}"
gcloud services enable compute.googleapis.com --project="$PROJECT_ID"
echo -e "${GREEN}✅ APIs enabled${NC}"
echo ""

# Check if instance already exists
if gcloud compute instances describe "$INSTANCE_NAME" --zone="$ZONE" &> /dev/null; then
    echo -e "${YELLOW}⚠️  Instance '$INSTANCE_NAME' already exists${NC}"
    echo -n "Do you want to delete it and create a new one? (y/N): "
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        echo -e "${BLUE}🗑️  Deleting existing instance...${NC}"
        gcloud compute instances delete "$INSTANCE_NAME" --zone="$ZONE" --quiet
        echo -e "${GREEN}✅ Instance deleted${NC}"
    else
        echo -e "${YELLOW}⚠️  Exiting without changes${NC}"
        exit 0
    fi
fi

# Display cost warning
echo ""
echo -e "${YELLOW}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${YELLOW}║                  💰 COST WARNING                       ║${NC}"
echo -e "${YELLOW}╚════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}  This deployment will cost: ${RED}\$${COST_PER_HOUR}/hour${NC}"
echo ""
echo "  Resources:"
echo "  - 1 × n1-standard-8 VM:     \$0.38/hour"
echo "  - 1 × NVIDIA L4 GPU:        \$0.73/hour"
echo "  - Total:                    \$1.11/hour"
echo ""
echo "  Estimated costs:"
echo "  - 1 hour test:   ~\$1.11"
echo "  - 2 hour test:   ~\$2.22"
echo "  - 24 hours:      ~\$26.64"
echo ""
echo -e "${RED}  ⚠️  Remember to run cleanup.sh when done!${NC}"
echo ""
echo -n "Continue with deployment? (y/N): "
read -r response

if [[ ! "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo -e "${YELLOW}⚠️  Deployment cancelled${NC}"
    exit 0
fi

# Create instance with GPU
echo ""
echo -e "${BLUE}🚀 Creating VM instance with GPU...${NC}"
echo "  Region: $REGION"
echo "  Zone: $ZONE"
echo "  Machine: $MACHINE_TYPE"
echo "  GPU: $GPU_TYPE × $GPU_COUNT"
echo ""

gcloud compute instances create "$INSTANCE_NAME" \
    --project="$PROJECT_ID" \
    --zone="$ZONE" \
    --machine-type="$MACHINE_TYPE" \
    --accelerator="type=$GPU_TYPE,count=$GPU_COUNT" \
    --maintenance-policy=TERMINATE \
    --boot-disk-size="${DISK_SIZE}GB" \
    --boot-disk-type=pd-balanced \
    --image-family=ubuntu-2004-lts \
    --image-project=ubuntu-os-cloud \
    --metadata=install-nvidia-driver=True \
    --scopes=cloud-platform \
    --tags=http-server,https-server

echo -e "${GREEN}✅ Instance created${NC}"
echo ""

# Wait for instance to be ready
echo -e "${BLUE}⏳ Waiting for instance to be ready...${NC}"
sleep 30
echo -e "${GREEN}✅ Instance ready${NC}"
echo ""

# Get external IP
EXTERNAL_IP=$(gcloud compute instances describe "$INSTANCE_NAME" \
    --zone="$ZONE" \
    --format='get(networkInterfaces[0].accessConfigs[0].natIP)')

echo -e "${GREEN}✅ External IP: $EXTERNAL_IP${NC}"
echo ""

# Create firewall rule for signaling server
echo -e "${BLUE}🔥 Creating firewall rules...${NC}"

# Check if firewall rule exists
if ! gcloud compute firewall-rules describe nvidia-poc-signaling &> /dev/null; then
    gcloud compute firewall-rules create nvidia-poc-signaling \
        --project="$PROJECT_ID" \
        --allow=tcp:3000 \
        --source-ranges=0.0.0.0/0 \
        --target-tags=http-server \
        --description="Allow signaling server (port 3000) for NVIDIA Translation POC"
    echo -e "${GREEN}✅ Firewall rule created${NC}"
else
    echo -e "${YELLOW}⚠️  Firewall rule already exists${NC}"
fi

echo ""

# Create startup script
echo -e "${BLUE}📝 Creating startup script...${NC}"

cat > /tmp/setup-nvidia-poc.sh << 'EOF'
#!/bin/bash

# Install NVIDIA drivers
echo "Installing NVIDIA drivers..."
/opt/deeplearning/install-driver.sh

# Install Docker
echo "Installing Docker..."
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
usermod -aG docker $USER

# Install NVIDIA Container Toolkit
echo "Installing NVIDIA Container Toolkit..."
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
    sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
    tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

apt-get update
apt-get install -y nvidia-container-toolkit
systemctl restart docker

# Install Node.js
echo "Installing Node.js..."
curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
apt-get install -y nodejs

# Install Python 3.9
echo "Installing Python..."
apt-get install -y python3.9 python3.9-venv python3-pip

# Create directories
mkdir -p /opt/nvidia-poc
cd /opt/nvidia-poc

echo "✅ Setup complete"
echo ""
echo "Next steps:"
echo "1. SSH into the instance"
echo "2. Deploy NVIDIA containers (Riva, NeMo, Maxine)"
echo "3. Start signaling server"
EOF

chmod +x /tmp/setup-nvidia-poc.sh

# Upload and run setup script
echo -e "${BLUE}📤 Uploading setup script...${NC}"

gcloud compute scp /tmp/setup-nvidia-poc.sh \
    "$INSTANCE_NAME:/tmp/setup-nvidia-poc.sh" \
    --zone="$ZONE"

echo -e "${BLUE}🔧 Running setup script (this will take 5-10 minutes)...${NC}"

gcloud compute ssh "$INSTANCE_NAME" \
    --zone="$ZONE" \
    --command="sudo bash /tmp/setup-nvidia-poc.sh"

echo -e "${GREEN}✅ Setup complete${NC}"
echo ""

# Calculate elapsed time
END_TIME=$(date +%s)
ELAPSED=$((END_TIME - START_TIME))
ELAPSED_MIN=$((ELAPSED / 60))
ELAPSED_SEC=$((ELAPSED % 60))

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║              ✅ DEPLOYMENT COMPLETE                    ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${BLUE}📊 Instance Details:${NC}"
echo "  Name:        $INSTANCE_NAME"
echo "  External IP: $EXTERNAL_IP"
echo "  Zone:        $ZONE"
echo "  Machine:     $MACHINE_TYPE"
echo "  GPU:         $GPU_TYPE × $GPU_COUNT"
echo ""
echo -e "${BLUE}💰 Cost Information:${NC}"
echo "  Hourly rate: \$$COST_PER_HOUR/hour"
echo "  Deployment time: ${ELAPSED_MIN}m ${ELAPSED_SEC}s"
echo ""
echo -e "${BLUE}🔗 Access:${NC}"
echo "  SSH:     gcloud compute ssh $INSTANCE_NAME --zone=$ZONE"
echo "  Web UI:  http://$EXTERNAL_IP:3000"
echo ""
echo -e "${BLUE}📝 Next Steps:${NC}"
echo "  1. SSH into instance: gcloud compute ssh $INSTANCE_NAME --zone=$ZONE"
echo "  2. Deploy NVIDIA containers (see gcp-processor/deploy-nvidia.sh)"
echo "  3. Start signaling server"
echo "  4. Open http://$EXTERNAL_IP:3000 in browser"
echo ""
echo -e "${RED}⚠️  IMPORTANT: Run cleanup.sh when done to stop billing!${NC}"
echo ""

# Save instance info
cat > /tmp/instance-info.txt << EOF
INSTANCE_NAME=$INSTANCE_NAME
EXTERNAL_IP=$EXTERNAL_IP
ZONE=$ZONE
PROJECT_ID=$PROJECT_ID
DEPLOYED_AT=$(date)
COST_PER_HOUR=$COST_PER_HOUR
EOF

echo -e "${GREEN}✅ Instance info saved to /tmp/instance-info.txt${NC}"
echo ""
