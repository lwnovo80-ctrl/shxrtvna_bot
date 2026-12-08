#!/usr/bin/env bash
# Render build script

# Install ffmpeg system package
apt-get update && apt-get install -y ffmpeg

# Install Python dependencies
pip install -r requirements.txt
