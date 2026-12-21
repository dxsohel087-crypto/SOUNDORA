# SOUNDORA — Text to Image

SOUNDORA is a minimal, mobile-first white-and-black creative app interface.

## Current first version
- Minimal Home page with a text prompt box and Generate button
- Store drawer with Gallery and Prompt History tabs
- Bottom navigation for Home and Settings
- Settings page with app rules, privacy information, and model status
- Prompt history saved locally in the current browser using localStorage
- Responsive layout for Android phones and desktop browsers

## Important: model status
The Generate button currently validates and saves the prompt to local history. It does **not** generate an image yet. SOUNDORA's own text-to-image model has not been trained or connected. The model will be developed separately and integrated after the app foundation is ready.

## Run
Open `index.html` in a modern browser or publish the repository with GitHub Pages.

No external AI API or pretrained model is connected.


## Image downloads
When a real generated image is displayed in Preview, the Download button becomes available. It stays hidden when no image is present. The app does not create placeholder images or pretend generation is active.
