# SOUNDORA — 3D Story Video Studio

SOUNDORA is being rebuilt as a private, personal Android 3D story-to-video studio. The previous text-to-image interface and audio-model direction are not part of the new product.

## User workflow
1. The user describes a short story.
2. Story text is converted into a structured scene script (characters, actions, camera, environment, duration, sound cues).
3. The 3D scene renderer plays a preview.
4. The app renders/records a short MP4 and saves it to the phone.

## First milestone
- Establish a consistent hero character design.
- Build a lightweight 3D character preview that runs on Android.
- Keep the first test short (15 seconds), with no dialogue. Sound effects and background music are separate from dialogue.
- Validate playback and device performance before adding more scenes or longer exports.

## Important constraints
- A story-to-video engine is not created by a prompt box alone. It needs scene parsing, 3D assets/rigs, animation clips, camera control, rendering, audio mixing, and MP4 encoding.
- The first character preview is a procedural prototype, not a photorealistic final character.
- Do not claim MP4 export is ready until it has been tested on an Android phone.
- Avoid paid APIs and do not collect personal information.
- The Android app should work locally where practical; internet may be needed for any remotely hosted 3D library/assets until bundled locally.

## Repository layout
- `android/`: Android application source and assets.
- `docs/`: product and scene-script documentation.
