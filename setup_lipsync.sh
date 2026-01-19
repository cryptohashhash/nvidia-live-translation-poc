#!/bin/bash

# Setup Wav2Lip for Lip-Sync on Mac
# This will take 10-15 minutes to download and set up

set -e

OUTPUT_DIR="/Users/vlad/Documents/claude-nvidia-transaltion-lypsync"
WAV2LIP_DIR="$OUTPUT_DIR/Wav2Lip"

cd "$OUTPUT_DIR"

echo "============================================================"
echo "Setting up Wav2Lip for Lip-Sync"
echo "============================================================"

# Clone Wav2Lip
if [ ! -d "$WAV2LIP_DIR" ]; then
    echo "📦 Cloning Wav2Lip repository..."
    git clone https://github.com/Rudrabha/Wav2Lip.git
else
    echo "✅ Wav2Lip already cloned"
fi

cd "$WAV2LIP_DIR"

# Install dependencies
echo "📦 Installing Python dependencies..."
pip3 install -q torch torchvision torchaudio
pip3 install -q opencv-python librosa numba==0.48.0 resampy pydub

# Download pretrained models
echo "📥 Downloading pretrained models (this may take a few minutes)..."

mkdir -p checkpoints
cd checkpoints

if [ ! -f "wav2lip.pth" ]; then
    echo "Downloading Wav2Lip model..."
    curl -L -o wav2lip.pth "https://github.com/Rudrabha/Wav2Lip/releases/download/models/wav2lip.pth"
fi

if [ ! -f "wav2lip_gan.pth" ]; then
    echo "Downloading Wav2Lip GAN model (better quality)..."
    curl -L -o wav2lip_gan.pth "https://github.com/Rudrabha/Wav2Lip/releases/download/models/wav2lip_gan.pth"
fi

cd ..

# Download face detection model
mkdir -p face_detection/detection/sfd
cd face_detection/detection/sfd

if [ ! -f "s3fd.pth" ]; then
    echo "Downloading face detection model..."
    curl -L -o s3fd.pth "https://www.adrianbulat.com/downloads/python-fan/s3fd-619a316812.pth"
fi

echo ""
echo "============================================================"
echo "✅ Setup Complete!"
echo "============================================================"
echo ""
echo "To generate lip-synced video, run:"
echo ""
echo "  cd $WAV2LIP_DIR"
echo "  python3 inference.py \\"
echo "    --checkpoint_path checkpoints/wav2lip_gan.pth \\"
echo "    --face /Users/vlad/Downloads/IMG_9502.MP4 \\"
echo "    --audio $OUTPUT_DIR/output/mandarin_audio.wav \\"
echo "    --outfile $OUTPUT_DIR/output/IMG_9502_LIPSYNC.mp4"
echo ""
