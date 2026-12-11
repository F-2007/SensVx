"""
SensVX - Desktop Tkinter UI for YOLOv8 Cable Defect Detection

Supports image inspection, video playback with scrubbing and recording,
and live webcam inference using the trained SensVX model.
"""

import glob
import os
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, simpledialog, ttk

import cv2
from PIL import Image, ImageTk
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def get_best_model() -> str:
    """Resolve the best available SensVX YOLO model weights."""
    preferred = [
        PROJECT_ROOT / "model" / "last.pt",
        PROJECT_ROOT / "model" / "best.pt",
    ]
    for path in preferred:
        if path.exists():
            print(f"[INFO] Using trained model: {path}")
            return str(path)

    runs_path = PROJECT_ROOT / "runs" / "detect"
    if runs_path.exists():
        best_files = glob.glob(str(runs_path / "**" / "weights" / "last.pt"), recursive=True)
        if best_files:
            latest = max(best_files, key=os.path.getmtime)
            print(f"[INFO] Using latest run model: {latest}")
            return latest

    print("[INFO] No trained weights found, falling back to yolov8n.pt")
    return "yolov8n.pt"


class SensVXDesktopApp:
    def __init__(self, root: tk.Tk, model: YOLO):
        self.root = root
        self.model = model
        self.root.title("SensVX - Cable Defect Detection Desktop")
        self.root.geometry("1000x600")

        self.cap = None
        self.cap_lock = threading.Lock()
        self.out = None
        self.running = False
        self.paused = True
        self.save_video = False
        self.current_frame = None
        self.slider_active = True
        self.fps = 30.0
        self.last_write_time = None

        default_folder = PROJECT_ROOT / "backend" / "results"
        (default_folder / "images").mkdir(parents=True, exist_ok=True)
        (default_folder / "videos").mkdir(parents=True, exist_ok=True)
        self.default_folder = str(default_folder)
        self.base_dir = tk.StringVar(value=self.default_folder)

        self.create_widgets()
        self.root.bind("<Configure>", self.on_resize)

    def create_widgets(self) -> None:
        self.panel = ttk.Frame(self.root, width=250)
        self.panel.pack(side="left", fill="y", padx=10, pady=10)

        ttk.Label(self.panel, text="SensVX Detection Controls", font=("Arial", 12, "bold")).pack(pady=5)
        ttk.Button(self.panel, text="Select Image", command=self.select_image).pack(fill="x", pady=3)
        ttk.Button(self.panel, text="Select Video", command=self.select_video).pack(fill="x", pady=3)
        ttk.Button(self.panel, text="Open Camera", command=self.select_camera).pack(fill="x", pady=3)
        ttk.Button(self.panel, text="Browse Save Folder", command=self.browse_folder).pack(fill="x", pady=3)
        ttk.Button(self.panel, text="Save Current Image", command=self.save_current_image).pack(fill="x", pady=3)
        ttk.Button(self.panel, text="Take Screenshot", command=self.take_screenshot).pack(fill="x", pady=3)
        ttk.Button(self.panel, text="Start/Stop Video Recording", command=self.toggle_save_video).pack(fill="x", pady=3)

        self.play_pause_btn = ttk.Button(self.panel, text="Pause", command=self.toggle_play_pause)
        self.play_pause_btn.pack(fill="x", pady=3)

        self.video_slider = ttk.Scale(self.panel, from_=0, to=100, orient="horizontal", command=self.on_slider_move)
        self.video_slider.pack(fill="x", pady=5)
        self.video_slider.set(0)
        self.video_slider.bind("<Button-1>", self.on_slider_click)

        ttk.Button(self.panel, text="Stop", command=self.stop).pack(fill="x", pady=3)
        ttk.Button(self.panel, text="Exit", command=self.exit_app).pack(fill="x", pady=5)

        self.display_panel = ttk.Frame(self.root)
        self.display_panel.pack(side="right", expand=True, fill="both", padx=10, pady=10)

        self.display = tk.Label(self.display_panel, bg=self.root.cget("bg"))
        self.display.pack(expand=True, fill="both")

    def browse_folder(self) -> None:
        folder = filedialog.askdirectory()
        if folder:
            self.base_dir.set(folder)

    def select_image(self) -> None:
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg;*.jpeg;*.png")])
        if file_path:
            results = self.model(file_path, verbose=False)
            result_img = results[0].plot()
            self.current_frame = result_img.copy()
            self.show_image(result_img)

    def select_video(self) -> None:
        file_path = filedialog.askopenfilename(filetypes=[("Video files", "*.mp4;*.avi;*.mov")])
        if file_path:
            self.cleanup()
            with self.cap_lock:
                self.cap = cv2.VideoCapture(file_path)
                fps = self.cap.get(cv2.CAP_PROP_FPS)
                self.fps = fps if fps > 0 else 30.0
            self.paused = False
            self.running = True
            self.start_video()
            self.play_pause_btn.config(text="Pause")

    def select_camera(self) -> None:
        cam_index = simpledialog.askinteger("Camera", "Enter camera index (default 0):", initialvalue=0)
        if cam_index is None:
            return
        self.cleanup()
        with self.cap_lock:
            self.cap = cv2.VideoCapture(cam_index)
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            self.fps = fps if fps > 0 else 30.0

        if not self.cap.isOpened():
            print(f"[ERROR] Cannot open camera {cam_index}")
            self.cap = None
            return

        self.paused = False
        self.running = True
        self.start_video()
        self.play_pause_btn.config(text="Pause")

    def start_video(self) -> None:
        if self.cap and not self.running:
            self.running = True
        threading.Thread(target=self.process_video, daemon=True).start()

    def process_video(self) -> None:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        with self.cap_lock:
            total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = self.cap.get(cv2.CAP_PROP_FPS)

        self.fps = 30.0 if fps <= 0 or fps > 120 else fps

        def update_loop() -> None:
            if not self.running:
                return
            if self.paused:
                self.root.after(int(1000 / self.fps), update_loop)
                return

            with self.cap_lock:
                if not self.cap or not self.cap.isOpened():
                    return
                ret, frame = self.cap.read()

            if not ret:
                self.paused = True
                self.play_pause_btn.config(text="Play")
                self.root.after(int(1000 / self.fps), update_loop)
                return

            results = self.model(frame, verbose=False)
            frame = results[0].plot()
            self.current_frame = frame.copy()

            if self.save_video:
                if self.out is None:
                    h, w = frame.shape[:2]
                    if self.base_dir.get() == self.default_folder:
                        out_path = os.path.join(self.base_dir.get(), "videos", f"video_{time.strftime('%Y%m%d-%H%M%S')}.mp4")
                    else:
                        out_path = os.path.join(self.base_dir.get(), f"video_{time.strftime('%Y%m%d-%H%M%S')}.mp4")
                    self.out = cv2.VideoWriter(out_path, fourcc, self.fps, (w, h))
                    self.last_write_time = time.time()

                now = time.time()
                elapsed = now - self.last_write_time
                for _ in range(max(1, int(round(elapsed * self.fps)))):
                    self.out.write(frame)
                self.last_write_time = now

            if total_frames > 0:
                self.slider_active = False
                with self.cap_lock:
                    current_pos = int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
                self.video_slider.set(current_pos * 100 / total_frames)
                self.slider_active = True

            self.show_image(frame)
            self.root.after(int(1000 / self.fps), update_loop)

        update_loop()

    def show_image(self, frame) -> None:
        panel_width = self.display.winfo_width()
        panel_height = self.display.winfo_height()
        if panel_width > 10 and panel_height > 10:
            h, w = frame.shape[:2]
            frame_ratio = w / h
            panel_ratio = panel_width / panel_height
            if panel_ratio > frame_ratio:
                new_h = panel_height
                new_w = int(frame_ratio * new_h)
            else:
                new_w = panel_width
                new_h = int(new_w / frame_ratio)
            frame = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        imgtk = ImageTk.PhotoImage(image=Image.fromarray(frame_rgb))
        self.display.imgtk = imgtk
        self.display.config(image=imgtk, text="")

    def toggle_play_pause(self) -> None:
        if not self.cap:
            return
        if self.paused:
            with self.cap_lock:
                current_pos = int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
                total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
                if total_frames > 0 and current_pos >= total_frames - 1:
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            self.paused = False
            self.play_pause_btn.config(text="Pause")
        else:
            self.paused = True
            self.play_pause_btn.config(text="Play")

    def stop(self) -> None:
        self.running = False
        self.paused = True
        self.cleanup()
        self.display.config(image="", text="")
        self.current_frame = None
        self.video_slider.set(0)
        self.play_pause_btn.config(text="Pause")

    def cleanup(self) -> None:
        with self.cap_lock:
            if self.cap:
                self.cap.release()
                self.cap = None
        if self.out:
            self.out.release()
            self.out = None
        self.last_write_time = None

    def _save_frame(self, prefix: str) -> None:
        if self.current_frame is None:
            return
        if self.base_dir.get() == self.default_folder:
            save_path = os.path.join(self.base_dir.get(), "images", f"{prefix}_{time.strftime('%Y%m%d-%H%M%S')}.jpg")
        else:
            save_path = os.path.join(self.base_dir.get(), f"{prefix}_{time.strftime('%Y%m%d-%H%M%S')}.jpg")
        cv2.imwrite(save_path, self.current_frame)
        print(f"[INFO] Saved to {save_path}")

    def save_current_image(self) -> None:
        self._save_frame("image")

    def take_screenshot(self) -> None:
        self._save_frame("screenshot")

    def toggle_save_video(self) -> None:
        if not self.cap:
            return
        self.save_video = not self.save_video
        if self.save_video:
            self.out = None
            self.last_write_time = None
        elif self.out:
            self.out.release()
            self.out = None

    def on_resize(self, _event) -> None:
        if self.current_frame is not None:
            self.show_image(self.current_frame)

    def on_slider_move(self, value: str) -> None:
        if not (self.cap and self.slider_active):
            return
        was_paused = self.paused
        self.paused = True
        with self.cap_lock:
            total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, int(float(value) * total_frames / 100))
            ret, frame = self.cap.read()
        if ret:
            results = self.model(frame, verbose=False)
            self.current_frame = results[0].plot().copy()
            self.show_image(self.current_frame)
        self.paused = was_paused

    def on_slider_click(self, event) -> None:
        if not self.cap:
            return
        value = (event.x / max(1, self.video_slider.winfo_width())) * 100
        self.video_slider.set(value)
        self.on_slider_move(str(value))

    def exit_app(self) -> None:
        self.running = False
        self.paused = True
        self.cleanup()
        self.root.destroy()


if __name__ == "__main__":
    yolo_model = YOLO(get_best_model())
    tk_root = tk.Tk()
    app = SensVXDesktopApp(tk_root, yolo_model)
    tk_root.mainloop()
