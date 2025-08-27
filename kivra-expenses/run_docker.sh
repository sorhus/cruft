#!/bin/bash

# Create output directory if it doesn't exist
mkdir -p output

echo "Building and running expense analyzer in Docker..."
echo "=================================================="

# Build and run the container
docker-compose up --build

echo ""
echo "Analysis complete! Check the output directory for generated plots."
echo "You can also view the console output above."
