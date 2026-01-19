#!/bin/bash

#############################################################
# GCP Cleanup Script for NVIDIA Translation POC
# Stops all resources and shows total cost
#############################################################

set -e

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
INSTANCE_NAME="nvidia-translation-poc"
COST_PER_HOUR=1.11

echo ""
echo -e "${RED}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${RED}║   NVIDIA Translation POC - GCP Cleanup                 ║${NC}"
echo -e "${RED}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# Load instance info
if [ -f "/tmp/instance-info.txt" ]; then
    source /tmp/instance-info.txt
    echo -e "${BLUE}📋 Instance Information:${NC}"
    echo "  Name: $INSTANCE_NAME"
    echo "  IP: $EXTERNAL_IP"
    echo "  Zone: $ZONE"
    echo "  Deployed at: $DEPLOYED_AT"
    echo ""
else
    echo -e "${YELLOW}⚠️  Instance info not found. Using defaults.${NC}"
    echo -n "Enter GCP project ID: "
    read PROJECT_ID

    echo -n "Enter zone (default: us-central1-a): "
    read ZONE
    ZONE=${ZONE:-us-central1-a}

    DEPLOYED_AT=$(date)
fi

# Set project
gcloud config set project "$PROJECT_ID" 2>/dev/null || true

# Check if instance exists
if ! gcloud compute instances describe "$INSTANCE_NAME" --zone="$ZONE" &> /dev/null; then
    echo -e "${YELLOW}⚠️  Instance '$INSTANCE_NAME' not found${NC}"
    echo "Nothing to clean up."
    exit 0
fi

# Calculate runtime
DEPLOYED_TIMESTAMP=$(date -d "$DEPLOYED_AT" +%s 2>/dev/null || date -j -f "%a %b %d %T %Z %Y" "$DEPLOYED_AT" +%s 2>/dev/null || echo "0")
CURRENT_TIMESTAMP=$(date +%s)

if [ "$DEPLOYED_TIMESTAMP" != "0" ]; then
    RUNTIME=$((CURRENT_TIMESTAMP - DEPLOYED_TIMESTAMP))
    RUNTIME_HOURS=$(echo "scale=2; $RUNTIME / 3600" | bc)
    TOTAL_COST=$(echo "scale=2; $RUNTIME_HOURS * $COST_PER_HOUR" | bc)

    echo -e "${BLUE}💰 Cost Summary:${NC}"
    echo "  Runtime: $RUNTIME_HOURS hours"
    echo "  Hourly rate: \$$COST_PER_HOUR/hour"
    echo -e "  ${RED}Total cost: \$$TOTAL_COST${NC}"
    echo ""
else
    echo -e "${YELLOW}⚠️  Could not calculate runtime${NC}"
    echo ""
fi

# Confirmation
echo -e "${YELLOW}⚠️  This will delete the following resources:${NC}"
echo "  - VM instance: $INSTANCE_NAME"
echo "  - All data on the instance"
echo ""
echo -e "${RED}This action cannot be undone!${NC}"
echo ""
echo -n "Are you sure you want to delete these resources? (yes/NO): "
read -r response

if [[ "$response" != "yes" ]]; then
    echo -e "${YELLOW}⚠️  Cleanup cancelled${NC}"
    exit 0
fi

# Delete instance
echo ""
echo -e "${BLUE}🗑️  Deleting VM instance...${NC}"

gcloud compute instances delete "$INSTANCE_NAME" \
    --zone="$ZONE" \
    --quiet

echo -e "${GREEN}✅ Instance deleted${NC}"
echo ""

# Ask about firewall rules
echo -n "Delete firewall rule 'nvidia-poc-signaling'? (y/N): "
read -r response

if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    if gcloud compute firewall-rules describe nvidia-poc-signaling &> /dev/null; then
        gcloud compute firewall-rules delete nvidia-poc-signaling --quiet
        echo -e "${GREEN}✅ Firewall rule deleted${NC}"
    else
        echo -e "${YELLOW}⚠️  Firewall rule not found${NC}"
    fi
fi

echo ""

# Final summary
echo -e "${GREEN}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║              ✅ CLEANUP COMPLETE                       ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

if [ "$DEPLOYED_TIMESTAMP" != "0" ]; then
    echo -e "${BLUE}💰 Final Cost Summary:${NC}"
    echo "  Deployed: $DEPLOYED_AT"
    echo "  Runtime: $RUNTIME_HOURS hours"
    echo -e "  ${RED}Total cost: \$$TOTAL_COST${NC}"
    echo ""
fi

echo -e "${GREEN}✅ All resources have been deleted${NC}"
echo -e "${GREEN}✅ Billing stopped${NC}"
echo ""

# Remove instance info file
rm -f /tmp/instance-info.txt

echo -e "${BLUE}Thank you for testing the NVIDIA Translation POC!${NC}"
echo ""
