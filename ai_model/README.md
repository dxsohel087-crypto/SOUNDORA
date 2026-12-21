# SOUNDORA AI Model

This folder is the research workspace for SOUNDORA's own text-to-image model.

## Ownership and model policy
- The goal is to develop SOUNDORA's model and training code from scratch.
- Do not download, copy, or load pretrained model weights.
- Use only images and captions that we created or have clear permission to use.
- Keep datasets, checkpoints, and private credentials out of the public Git repository.
- The web app must call a protected backend; never put private model files or API secrets in browser JavaScript.

## First milestone
Build and verify a clean image-caption dataset. The first experiments will use a tiny 64x64 research model so that the training pipeline can be tested before attempting larger models. This is a learning prototype, not yet a high-quality image generator.

## Dataset layout
```
ai_model/dataset/
  train/
    image_0001.png
    image_0001.txt
  validation/
    image_1001.png
    image_1001.txt
```

Each image must have a matching UTF-8 .txt file containing a clear description of that image.

## Phone-friendly development
The repository can be managed from GitHub on Android. Actual model training will need a suitable Python environment and GPU access; a phone browser alone is not enough for serious training.

## Current status
- [x] Create a separate model workspace without changing the SOUNDORA website.
- [x] Define dataset rules and privacy safeguards.
- [ ] Collect and verify a small licensed dataset.
- [ ] Implement the first from-scratch training model.
- [ ] Train a tiny prototype and evaluate its outputs.
- [ ] Connect a protected inference backend to SOUNDORA.
