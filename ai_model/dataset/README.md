# SOUNDORA Dataset

Do not upload image datasets to this Git repository. Keep the actual image files in private storage or a training workspace.

## Required format
For every image, create a matching text caption with the same filename:

- `train/example_0001.png`
- `train/example_0001.txt`

The text file should contain one accurate description, for example:

`A small wooden boat floating on a calm river at sunrise, realistic photography.`

## Rules
1. Use images you created yourself or have explicit permission to use for machine-learning training.
2. Record the source and license for every dataset collection in a private dataset log.
3. Do not use private photos, personal documents, or images of people without appropriate permission.
4. Remove duplicates, corrupted files, and images with misleading captions.
5. Keep training and validation images separate. Never evaluate on images used for training.
6. Do not commit actual images, captions containing personal information, or private dataset logs to GitHub.
