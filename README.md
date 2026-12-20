# SOUNDORA — Voice Magic Studio

A responsive voice studio starter with Human Voice and Cartoon Voice style collections.

## Current features
- Responsive purple-themed interface
- Human and Cartoon voice style selection
- Text input with character count
- Browser Speech Synthesis playback, where supported
- Adjustable speech rate and pitch
- Stop playback and clear text

## Important limitation
This first version uses voices available in the user's browser/device. Voice styles are presentation presets, not separately trained voices. Browser speech synthesis does not provide a reliable MP3 export API, so MP3 download and real generated-audio files are not included yet. A dedicated TTS engine will be needed for downloadable MP3 output and consistent voice identities.

Open `index.html` in a modern browser to try the interface.