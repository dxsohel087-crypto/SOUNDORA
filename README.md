---
title: Action Cinema Renderer
emoji: 🎬
colorFrom: purple
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
---

# ACTION CINEMA

A mobile-friendly 3D action short-film renderer powered by Blender.

## Current demo
- One-click render for a 12-second vertical action sequence.
- Blender renders the 3D scene.
- FFmpeg combines the rendered MP4 with a generated cinematic sound bed.
- Preview and MP4 download are provided in the interface.

## Important limitations
- The current characters are procedural 3D models, not photorealistic scanned humans.
- Free CPU Space hardware may render slowly or hit runtime/resource limits.
- The first Space launch must build the Docker image and may take several minutes.

## Run locally
Install Blender and FFmpeg, then run:
`pip install -r requirements.txt`
`python app.py`
