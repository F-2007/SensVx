"""
SensVX - YOLOv8 Cable Defect Detection Training Script

Supports automatic hardware detection (CUDA/CPU), label validation,
memory cleanup between epochs, and resuming from existing checkpoints.
"""

import argparse
import gc
import os
import platform
from multiprocessing import freeze_support
from pathlib import Path

import psutil
import torch
import ultralytics
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def clear_memory() -> None:
    """Release Python and CUDA memory caches after each epoch."""
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
    print("[INFO] Memory cleaned after epoch")


def fix_labels(label_dir: Path, image_dir: Path) -> None:
    """Validate YOLO label files and clamp out-of-range coordinates."""
    if not label_dir.exists():
        print(f"[WARN] Label directory not found, skipping validation: {label_dir}")
        return

    for label_path in label_dir.glob("*.txt"):
        if label_path.stat().st_size == 0:
            image_path = image_dir / f"{label_path.stem}.jpg"
            if image_path.exists():
                label_path.write_text("0 0.5 0.5 1 1\n", encoding="utf-8")
            continue

        new_lines = []
        changed = False
        for line in label_path.read_text(encoding="utf-8").splitlines():
            parts = line.strip().split()
            if len(parts) == 5:
                cls_id = parts[0]
                x, y, w, h = map(float, parts[1:])
                if not all(0.0 <= val <= 1.0 for val in (x, y, w, h)):
                    x, y, w, h = 0.5, 0.5, 1.0, 1.0
                    changed = True
                new_lines.append(f"{cls_id} {x} {y} {w} {h}\n")

        if changed:
            label_path.write_text("".join(new_lines), encoding="utf-8")


def auto_settings():
    """Choose sensible training hyperparameters based on available RAM/VRAM."""
    ram_gb = round(psutil.virtual_memory().total / (1024 ** 3), 2)

    if torch.cuda.is_available():
        gpu_mem = round(torch.cuda.get_device_properties(0).total_memory / (1024 ** 3), 2)
        if gpu_mem < 2:
            return "cuda", 2, 416, False, 2
        if gpu_mem < 4:
            return "cuda", 4, 512, True, 2
        return "cuda", 8, 640, True, 4

    batch = 2 if ram_gb < 16 else 4
    imgsz = 416 if ram_gb < 8 else 512
    return "cpu", batch, imgsz, False, 2


def print_system_info() -> None:
    """Display CPU, RAM, and GPU specifications."""
    ram_gb = round(psutil.virtual_memory().total / (1024 ** 3), 2)
    print("\n===== System Info =====")
    print(f"CPU: {platform.processor()} | Cores: {psutil.cpu_count(logical=False)}, Threads: {psutil.cpu_count(logical=True)}")
    print(f"RAM: {ram_gb} GB")

    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        gpu_mem = round(torch.cuda.get_device_properties(0).total_memory / (1024 ** 3), 2)
        print(f"GPU: {gpu_name} ({gpu_mem} GB VRAM)")
    else:
        print("GPU: None detected (using CPU)")


def resolve_weights(explicit_weights: str | None) -> tuple[str, bool]:
    """Select starting weights or latest checkpoint."""
    if explicit_weights:
        return explicit_weights, explicit_weights.endswith(("last.pt", "best.pt"))

    candidates = [
        PROJECT_ROOT / "runs" / "detect" / "train" / "weights" / "last.pt",
        PROJECT_ROOT / "runs" / "detect" / "train" / "weights" / "best.pt",
        PROJECT_ROOT / "model" / "last.pt",
    ]
    for path in candidates:
        if path.exists():
            print(f"[INFO] Resuming from checkpoint: {path}")
            return str(path), True

    print("[INFO] No checkpoint found, starting from yolov8n.pt")
    return "yolov8n.pt", False


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train SensVX YOLOv8 cable defect detector")
    parser.add_argument("--data", type=Path, default=PROJECT_ROOT / "model" / "data.yaml", help="Path to data.yaml")
    parser.add_argument("--weights", type=str, default=None, help="Path to initial weights or checkpoint")
    parser.add_argument("--epochs", type=int, default=100, help="Number of training epochs")
    parser.add_argument("--batch", type=int, default=None, help="Batch size (auto-detected if omitted)")
    parser.add_argument("--imgsz", type=int, default=None, help="Input image size (auto-detected if omitted)")
    parser.add_argument("--workers", type=int, default=None, help="Dataloader workers (auto-detected if omitted)")
    parser.add_argument("--resume", action="store_true", help="Resume training from checkpoint")
    parser.add_argument("--validate-labels", action="store_true", help="Validate train labels before training")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    print(f"Using Ultralytics v{ultralytics.__version__}")
    print_system_info()

    device, auto_batch, auto_imgsz, use_half, auto_workers = auto_settings()
    batch = args.batch or auto_batch
    imgsz = args.imgsz or auto_imgsz
    workers = args.workers if args.workers is not None else auto_workers

    weights, auto_resume = resolve_weights(args.weights)
    resume_flag = args.resume or auto_resume

    if args.validate_labels:
        fix_labels(PROJECT_ROOT / "train" / "labels", PROJECT_ROOT / "train" / "images")

    model = YOLO(weights)
    model.add_callback("on_train_epoch_end", lambda trainer: clear_memory())

    print("\n===== Training Configuration =====")
    print(f"Data: {args.data}")
    print(f"Weights: {weights} (resume={resume_flag})")
    print(f"Device: {device} | Batch: {batch} | Image Size: {imgsz} | Half: {use_half} | Workers: {workers}")

    model.train(
        data=str(args.data),
        epochs=args.epochs,
        resume=resume_flag,
        imgsz=imgsz,
        batch=batch,
        workers=workers,
        device=device,
        half=use_half,
        augment=True,
        mosaic=1.0,
        mixup=0.5,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        fliplr=0.5,
        flipud=0.0,
        translate=0.1,
        save=True,
        save_period=1,
        project=str(PROJECT_ROOT / "runs" / "detect"),
    )


if __name__ == "__main__":
    freeze_support()
    main()
