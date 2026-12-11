import os
import glob
from ultralytics import YOLO
from config import get_model_path

class YOLOModel:
    """Singleton class for YOLO model management"""
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(YOLOModel, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._model is None:
            model_path = get_model_path()
            print(f"[INFO] Loading YOLO model from: {model_path}")
            try:
                self._model = YOLO(model_path)
                print("[INFO] Model loaded successfully")
            except Exception as e:
                print(f"[ERROR] Failed to load model: {e}")
                # Fallback to default model
                self._model = YOLO("yolov8n.pt")
                print("[INFO] Using default yolov8n.pt model")
    
    @property
    def model(self):
        """Get the YOLO model instance"""
        return self._model
    
    def predict_image(self, image_path, conf=0.25):
        """Predict on a single image - optimized for speed"""
        import torch
        
        # Auto-detect device (GPU if available, else CPU)
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        results = self._model(
            image_path, 
            conf=conf, 
            verbose=False,
            imgsz=640,  # Fixed size for faster processing
            half=False,
            device=device  # Use GPU if available
        )
        return results[0]
    
    def predict_video(self, video_path, conf=0.25, save=False, save_dir=None):
        """Predict on a video"""
        if save_dir:
            results = self._model(video_path, conf=conf, save=save, project=save_dir, verbose=False)
        else:
            results = self._model(video_path, conf=conf, save=save, verbose=False)
        return results
    
    def predict_frame(self, frame, conf=0.25):
        """Predict on a numpy array frame - optimized for speed"""
        import cv2
        import torch
        
        # Auto-detect device (GPU if available, else CPU)
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        # Resize frame to 640x640 for faster processing if larger
        h, w = frame.shape[:2]
        if max(h, w) > 640:
            scale = 640 / max(h, w)
            new_w, new_h = int(w * scale), int(h * scale)
            frame = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        
        results = self._model(
            frame, 
            conf=conf, 
            verbose=False,
            imgsz=640,  # Fixed size for consistency
            half=False,  # Use FP32 for compatibility
            device=device  # Use GPU if available
        )
        return results[0]
    
    def get_class_names(self):
        """Get class names from the model"""
        if self._model:
            return self._model.names
        return {}

