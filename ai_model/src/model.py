"""Tiny text-conditioned diffusion model for SOUNDORA research.

This is a newly defined architecture. It loads no pretrained weights.
It is a low-resolution research baseline, not a production image model.
"""
import math
import torch
from torch import nn
import torch.nn.functional as F


def sinusoidal_embedding(values: torch.Tensor, dim: int) -> torch.Tensor:
    half = dim // 2
    scale = math.log(10000) / max(half - 1, 1)
    frequencies = torch.exp(torch.arange(half, device=values.device) * -scale)
    angles = values.float().unsqueeze(1) * frequencies.unsqueeze(0)
    result = torch.cat([angles.sin(), angles.cos()], dim=1)
    if dim % 2:
        result = F.pad(result, (0, 1))
    return result


class ResidualBlock(nn.Module):
    def __init__(self, in_channels: int, out_channels: int, condition_dim: int):
        super().__init__()
        self.norm1 = nn.GroupNorm(8, in_channels)
        self.conv1 = nn.Conv2d(in_channels, out_channels, 3, padding=1)
        self.condition = nn.Linear(condition_dim, out_channels)
        self.norm2 = nn.GroupNorm(8, out_channels)
        self.conv2 = nn.Conv2d(out_channels, out_channels, 3, padding=1)
        self.skip = nn.Conv2d(in_channels, out_channels, 1) if in_channels != out_channels else nn.Identity()

    def forward(self, x: torch.Tensor, condition: torch.Tensor) -> torch.Tensor:
        h = self.conv1(F.silu(self.norm1(x)))
        h = h + self.condition(F.silu(condition)).unsqueeze(-1).unsqueeze(-1)
        h = self.conv2(F.silu(self.norm2(h)))
        return (h + self.skip(x)) / math.sqrt(2.0)


class SOUNDORADiffusion(nn.Module):
    """64x64 noise-prediction U-Net conditioned on UTF-8 caption bytes."""

    def __init__(self, image_channels: int = 3, base_channels: int = 64,
                 condition_dim: int = 256, vocab_size: int = 257):
        super().__init__()
        self.condition_dim = condition_dim
        self.token_embedding = nn.Embedding(vocab_size, condition_dim, padding_idx=0)
        self.text_projection = nn.Sequential(
            nn.Linear(condition_dim, condition_dim), nn.SiLU(),
            nn.Linear(condition_dim, condition_dim)
        )
        self.time_projection = nn.Sequential(
            nn.Linear(condition_dim, condition_dim * 4), nn.SiLU(),
            nn.Linear(condition_dim * 4, condition_dim)
        )
        c = base_channels
        self.input = nn.Conv2d(image_channels, c, 3, padding=1)
        self.down1 = ResidualBlock(c, c, condition_dim)
        self.downsample1 = nn.Conv2d(c, c * 2, 4, stride=2, padding=1)
        self.down2 = ResidualBlock(c * 2, c * 2, condition_dim)
        self.downsample2 = nn.Conv2d(c * 2, c * 4, 4, stride=2, padding=1)
        self.middle1 = ResidualBlock(c * 4, c * 4, condition_dim)
        self.middle2 = ResidualBlock(c * 4, c * 4, condition_dim)
        self.upsample1 = nn.ConvTranspose2d(c * 4, c * 2, 4, stride=2, padding=1)
        self.up1 = ResidualBlock(c * 4, c * 2, condition_dim)
        self.upsample2 = nn.ConvTranspose2d(c * 2, c, 4, stride=2, padding=1)
        self.up2 = ResidualBlock(c * 2, c, condition_dim)
        self.output_norm = nn.GroupNorm(8, c)
        self.output = nn.Conv2d(c, image_channels, 3, padding=1)

    def forward(self, noisy_images: torch.Tensor, timesteps: torch.Tensor,
                tokens: torch.Tensor) -> torch.Tensor:
        embedded = self.token_embedding(tokens)
        mask = (tokens != 0).float().unsqueeze(-1)
        pooled = (embedded * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1.0)
        text_condition = self.text_projection(pooled)
        time_condition = self.time_projection(
            sinusoidal_embedding(timesteps, self.condition_dim)
        )
        condition = text_condition + time_condition

        x0 = self.input(noisy_images)
        x1 = self.down1(x0, condition)
        x2 = self.down2(self.downsample1(x1), condition)
        middle = self.downsample2(x2)
        middle = self.middle2(self.middle1(middle, condition), condition)
        u1 = self.upsample1(middle)
        u1 = self.up1(torch.cat([u1, x2], dim=1), condition)
        u2 = self.upsample2(u1)
        u2 = self.up2(torch.cat([u2, x1], dim=1), condition)
        return self.output(F.silu(self.output_norm(u2)))
