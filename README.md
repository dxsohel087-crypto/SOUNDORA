# ACTION CINEMA

A mobile-friendly 3D action short-film project powered by Blender and GitHub Actions.

## Render a video
1. Open the [Render workflow](../../actions/workflows/render-video.yml).
2. Press **Run workflow**.
3. Wait for the workflow to finish.
4. Open the successful run and download **ACTION-CINEMA-MP4** under Artifacts.

The workflow uses GitHub-hosted standard runners. Standard runners are free for public repositories. Renders may take time.

## Current scene
- 12-second vertical (9:16) action sequence.
- Blender procedural 3D characters and warehouse scene.
- FFmpeg combines the rendered MP4 with generated cinematic sound effects.
- Current characters are procedural 3D models, not photorealistic scanned humans.

## Project UI
The GitHub Pages interface links to the Render workflow. GitHub requires the user to confirm **Run workflow** on its Actions page; the webpage does not contain a private GitHub token.
