#!/bin/bash
# Start LightRAG with NeuroMentor customizations in Docker

echo "🧠 Starting NeuroMentor LightRAG in Docker..."

# Ensure we're on the right branch
current_branch=$(git branch --show-current)
if [ "$current_branch" != "neuromentor-customizations" ]; then
    echo "⚠️  Warning: Not on neuromentor-customizations branch"
    echo "   Current branch: $current_branch"
    echo "   Run: git checkout neuromentor-customizations"
fi

# Apply neuromentor config
echo "🔧 Applying NeuroMentor configuration..."
python apply_neuromentor_config.py

# Build and start Docker container
echo "🐳 Building Docker image with customizations..."
docker-compose -f docker-compose-neuromentor.yml build

echo "🚀 Starting container..."
docker-compose -f docker-compose-neuromentor.yml up -d

echo "✅ NeuroMentor LightRAG is running at http://localhost:9621"
echo "📊 View logs: docker logs -f lightrag-neuromentor"