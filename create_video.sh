#!/bin/bash
#
# Indian History YouTube Automation - Complete Pipeline
# This script runs the entire video creation and upload process
#
# Usage:
#   ./create_video.sh [options]
#
# Options:
#   --topic-id <id>       Generate for specific topic ID
#   --num-images <n>      Number of images to generate (default: 10)
#   --voice <name>        Voice to use (default: onyx)
#   --privacy <status>    YouTube privacy: public, private, unlisted (default: private)
#   --skip-upload         Generate video but don't upload to YouTube
#   --help                Show this help message
#

set -e  # Exit on error

# Default values
TOPIC_ID=""
NUM_IMAGES=10
VOICE="onyx"
PRIVACY="private"
SKIP_UPLOAD=false

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --topic-id)
            TOPIC_ID="$2"
            shift 2
            ;;
        --num-images)
            NUM_IMAGES="$2"
            shift 2
            ;;
        --voice)
            VOICE="$2"
            shift 2
            ;;
        --privacy)
            PRIVACY="$2"
            shift 2
            ;;
        --skip-upload)
            SKIP_UPLOAD=true
            shift
            ;;
        --help)
            head -n 20 "$0" | tail -n 17
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Run with --help for usage information"
            exit 1
            ;;
    esac
done

echo ""
echo "================================================================================"
echo "  Indian History YouTube Automation - Complete Pipeline"
echo "================================================================================"
echo ""
echo "Configuration:"
echo "  Images: $NUM_IMAGES"
echo "  Voice: $VOICE"
echo "  Privacy: $PRIVACY"
echo "  Skip Upload: $SKIP_UPLOAD"
echo ""
echo "================================================================================"
echo ""

# Function to print step headers
print_step() {
    echo ""
    echo -e "${BLUE}================================================================================${NC}"
    echo -e "${BLUE}STEP $1: $2${NC}"
    echo -e "${BLUE}================================================================================${NC}"
    echo ""
}

# Function to print success
print_success() {
    echo ""
    echo -e "${GREEN}✓ $1${NC}"
    echo ""
}

# Function to print error
print_error() {
    echo ""
    echo -e "${RED}✗ Error: $1${NC}"
    echo ""
    exit 1
}

# Check if we're in the right directory
if [ ! -f "main.py" ]; then
    print_error "main.py not found. Please run this script from the project root directory."
fi

# Step 1: Generate Script
print_step "1/4" "Generating Script"

if [ -n "$TOPIC_ID" ]; then
    python3 main.py generate --topic-id "$TOPIC_ID" || print_error "Script generation failed"
else
    python3 main.py generate || print_error "Script generation failed"
fi

print_success "Script generated successfully"

# Get the most recent script path
SCRIPT_PATH=$(ls -t data/scripts/*.md 2>/dev/null | head -1)
if [ -z "$SCRIPT_PATH" ]; then
    print_error "No script found in data/scripts/"
fi

echo "Script: $SCRIPT_PATH"

# Step 2: Generate Audio
print_step "2/4" "Generating Audio (Voice: $VOICE)"

python3 main.py generate-audio --voice "$VOICE" || print_error "Audio generation failed"

print_success "Audio generated successfully"

# Step 3: Generate Video
print_step "3/4" "Generating Video with $NUM_IMAGES Images"

echo "NOTE: This step will:"
echo "  1. Generate $NUM_IMAGES images using DALL-E (~\$$(echo "scale=2; $NUM_IMAGES * 0.04" | bc))"
echo "  2. Assemble video with audio"
echo "  3. May take 5-10 minutes"
echo ""

python3 main.py generate-video --num-images "$NUM_IMAGES" || print_error "Video generation failed"

print_success "Video generated successfully"

# Get the most recent video path
VIDEO_PATH=$(ls -t data/videos/*.mp4 2>/dev/null | head -1)
if [ -z "$VIDEO_PATH" ]; then
    print_error "No video found in data/videos/"
fi

echo "Video: $VIDEO_PATH"

# Step 4: Upload to YouTube (optional)
if [ "$SKIP_UPLOAD" = false ]; then
    print_step "4/4" "Uploading to YouTube (Privacy: $PRIVACY)"

    python3 main.py upload-video --privacy "$PRIVACY" || print_error "YouTube upload failed"

    print_success "Video uploaded to YouTube!"
else
    echo ""
    echo -e "${YELLOW}Skipping YouTube upload (--skip-upload flag)${NC}"
    echo ""
fi

# Final summary
echo ""
echo "================================================================================"
echo -e "${GREEN}                    PIPELINE COMPLETED SUCCESSFULLY!${NC}"
echo "================================================================================"
echo ""
echo "Generated Files:"
echo "  Script: $SCRIPT_PATH"
echo "  Video:  $VIDEO_PATH"
echo ""

if [ "$SKIP_UPLOAD" = false ]; then
    echo "Your video has been uploaded to YouTube!"
    echo "Check your YouTube Studio: https://studio.youtube.com"
else
    echo "To upload manually:"
    echo "  python3 main.py upload-video --privacy $PRIVACY"
fi

echo ""
echo "To create another video, run:"
echo "  ./create_video.sh"
echo ""
echo "================================================================================"
echo ""
