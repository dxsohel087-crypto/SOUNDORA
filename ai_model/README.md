# SOUNDORA AI Model

This folder is the research workspace for SOUNDORA's own text-to-image model.

## Ownership and model policy
- The first architecture is newly defined in `src/model.py` and starts from random initialization.
- No pretrained model weights or external image-generation API are used.
- Use only images and captions we created or have clear permission to use.
- Keep datasets, checkpoints, and private credentials out of the public Git repository.
- The web app must call a protected backend; never put private model files or API secrets in browser JavaScript.

## First model milestone
A tiny 64x64 text-conditioned diffusion research prototype is implemented:
- UTF-8 byte caption encoder (supports Bangla and English bytes)
- Custom residual U-Net noise predictor
- Diffusion noise schedule and training loop
- Random initialization; no pretrained model is loaded

This is an experimental foundation. It will not produce useful high-quality images until trained on a large, clean, legally usable dataset with substantial compute. A small dataset can only test the pipeline.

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
Each image needs a matching UTF-8 .txt description. See `dataset/README.md`.

## Next steps
1. Collect and verify a small licensed dataset across varied categories.
2. Run `python src/check_dataset.py` after installing Pillow.
3. Install PyTorch for the training machine from the official PyTorch installer.
4. Run `python src/train.py --epochs 1 --batch-size 2` for a smoke test.
5. Add validation metrics and a sampler before connecting inference to SOUNDORA.

## Phone-friendly development
The repository can be managed from Android. Actual model training needs a suitable Python environment and GPU access; a phone browser alone is not enough for serious training. Cloud GPU access may have limits or costs.

## Status
- [x] Separate model workspace created without changing the SOUNDORA website.
- [x] Dataset rules and privacy safeguards defined.
- [x] Tiny from-scratch conditional diffusion baseline implemented.
- [ ] Collect and verify a small licensed dataset.
- [ ] Run a training smoke test.
- [ ] Add validation and image sampling.
- [ ] Connect a protected inference backend to SOUNDORA.
