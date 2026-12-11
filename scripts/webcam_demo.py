"""
SensVX - Minimal OpenCV Webcam Inference Demo
"""

import argparse
from pathlib import Path

import cv2
import torch
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Run real-time SensVX YOLO webcam inference")
    parser.add_argument("--camera", type=int, default=0, help="Webcam device index")
    parser.add_argument("--conf", type=float, default=0.25, help="Confidence threshold")
    parser.add_argument(
        "--weights",
        type=Path,
        default=PROJECT_ROOT / "model" / "last.pt",
        help="Path to YOLO model weights",
    )
    args = parser.parse_args()

    weights_path = str(args.weights) if args.weights.exists() else "yolov8n.pt"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = YOLO(weights_path)

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open camera index {args.camera}")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            results = model(frame, conf=args.conf, device=device, verbose=False)
            annotated = results[0].plot()
            cv2.imshow("SensVX Webcam Detection (Press Q to quit)", annotated)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
