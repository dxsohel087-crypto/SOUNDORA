"""Train SOUNDORA's tiny diffusion model from random initialization.

No pretrained weights or external inference APIs are used.
Dataset images need matching .txt captions; see dataset/README.md.
"""
import argparse
import random
from pathlib import Path

import torch
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from PIL import Image
from tqdm import tqdm

from model import SOUNDORADiffusion

ROOT = Path(__file__).resolve().parents[1]
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
IMAGE_SIZE = 64
MAX_CAPTION_BYTES = 128
TIMESTEPS = 300


def encode_caption(text: str) -> torch.Tensor:
    raw = text.strip().encode("utf-8")[:MAX_CAPTION_BYTES]
    values = [byte + 1 for byte in raw]
    values += [0] * (MAX_CAPTION_BYTES - len(values))
    return torch.tensor(values, dtype=torch.long)


class CaptionImageDataset(Dataset):
    def __init__(self, split: str):
        self.folder = ROOT / "dataset" / split
        if not self.folder.exists():
            raise FileNotFoundError(f"Dataset folder not found: {self.folder}")
        self.images = sorted(
            p for p in self.folder.iterdir()
            if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
            and p.with_suffix(".txt").exists()
        )
        if not self.images:
            raise RuntimeError(f"No image-caption pairs found in {self.folder}")

    def __len__(self):
        return len(self.images)

    def __getitem__(self, index):
        path = self.images[index]
        with Image.open(path) as source:
            image = source.convert("RGB").resize((IMAGE_SIZE, IMAGE_SIZE), Image.Resampling.LANCZOS)
        pixels = torch.tensor(list(image.getdata()), dtype=torch.float32)
        pixels = pixels.view(IMAGE_SIZE, IMAGE_SIZE, 3).permute(2, 0, 1)
        pixels = pixels / 127.5 - 1.0
        caption = path.with_suffix(".txt").read_text(encoding="utf-8")
        return pixels, encode_caption(caption)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    parser.add_argument("--workers", type=int, default=0)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Training device: {device}")
    if device.type == "cpu":
        print("CPU mode is for tiny tests and will be slow.")

    train_data = CaptionImageDataset("train")
    loader = DataLoader(train_data, batch_size=args.batch_size, shuffle=True,
                        num_workers=args.workers, pin_memory=(device.type == "cuda"))
    model = SOUNDORADiffusion().to(device)  # random initialization: no pretrained weights
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)
    betas = torch.linspace(1e-4, 0.02, TIMESTEPS, device=device)
    alphas = 1.0 - betas
    alpha_bars = torch.cumprod(alphas, dim=0)

    output_dir = ROOT / "checkpoints"
    output_dir.mkdir(parents=True, exist_ok=True)

    for epoch in range(1, args.epochs + 1):
        model.train()
        total_loss = 0.0
        progress = tqdm(loader, desc=f"Epoch {epoch}/{args.epochs}")
        for images, tokens in progress:
            images = images.to(device)
            tokens = tokens.to(device)
            batch = images.shape[0]
            t = torch.randint(0, TIMESTEPS, (batch,), device=device)
            noise = torch.randn_like(images)
            alpha_bar = alpha_bars[t].view(batch, 1, 1, 1)
            noisy = alpha_bar.sqrt() * images + (1.0 - alpha_bar).sqrt() * noise

            predicted_noise = model(noisy, t, tokens)
            loss = F.mse_loss(predicted_noise, noise)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()

            total_loss += loss.item()
            progress.set_postfix(loss=f"{loss.item():.4f}")

        average = total_loss / max(len(loader), 1)
        checkpoint = {
            "epoch": epoch,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "loss": average,
            "timesteps": TIMESTEPS,
            "image_size": IMAGE_SIZE,
            "model_type": "SOUNDORADiffusion-random-init-v1",
        }
        torch.save(checkpoint, output_dir / f"soundora_epoch_{epoch:03d}.pt")
        print(f"Epoch {epoch}: average loss={average:.5f}")

    print("Training finished. This checkpoint is an early research prototype, not a quality guarantee.")


if __name__ == "__main__":
    main()
