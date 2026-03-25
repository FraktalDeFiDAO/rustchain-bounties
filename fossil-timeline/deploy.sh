#!/bin/bash
# deploy.sh — Deploy Fossil Record Timeline to rustchain.org/fossils
#
# Usage:
#   ./deploy.sh [destination]
#
# Examples:
#   ./deploy.sh                          # Deploy to rustchain.org
#   ./deploy.sh user@server:/var/www     # Custom destination

set -e

DESTINATION="${1:-user@rustchain.org:/var/www/html/fossils}"

echo "🦕 Deploying Fossil Record Timeline..."
echo ""

# Check if files exist
if [ ! -f "index.html" ]; then
    echo "❌ Error: index.html not found. Run this script from fossil-timeline directory."
    exit 1
fi

if [ ! -f "attestations.json" ]; then
    echo "⚠️  attestations.json not found. Generating sample data..."
    python3 export_attestations.py
fi

# Create deployment package
echo "📦 Creating deployment package..."
tar -czf fossil-timeline-deploy.tar.gz \
    index.html \
    fossil-timeline.js \
    style.css \
    attestations.json \
    README.md

echo "✅ Deployment package created: fossil-timeline-deploy.tar.gz"
echo ""

# Deploy via SCP
echo "🚀 Deploying to $DESTINATION..."
scp fossil-timeline-deploy.tar.gz "$DESTINATION/"

# SSH to remote and extract
if [[ "$DESTINATION" == *"@"* ]]; then
    USER_HOST=$(echo "$DESTINATION" | cut -d':' -f1)
    REMOTE_PATH=$(echo "$DESTINATION" | cut -d':' -f2)
    
    ssh "$USER_HOST" << EOF
        echo "📥 Extracting files..."
        tar -xzf $REMOTE_PATH/fossil-timeline-deploy.tar.gz -C $REMOTE_PATH
        rm $REMOTE_PATH/fossil-timeline-deploy.tar.gz
        echo "✅ Deployment complete!"
EOF
fi

echo ""
echo "🎉 Deployment successful!"
echo ""
echo "Live URL: https://rustchain.org/fossils"
echo ""

# Cleanup
rm fossil-timeline-deploy.tar.gz
