# Model

YOLO model files for cable defect detection.

## Files

- `last.pt` - Trained YOLO model weights
- `data.yaml` - Model configuration

## Model Location Priority

The system looks for models in this order:
1. `model/last.pt`
2. `Project Training/last.pt` (fallback)
3. `runs/detect/train/weights/last.pt` (fallback)
