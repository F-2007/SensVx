"""
Annotation API
Handles saving custom YOLO-format bounding box annotations and exporting datasets as ZIP.
"""

import io
import json
import zipfile
from datetime import datetime
from pathlib import Path

from flask import Blueprint, jsonify, request, send_file
from config import BASE_DIR, Config

annotation_bp = Blueprint("annotation", __name__)


@annotation_bp.route("/annotation/save", methods=["POST"])
def save_annotation():
    """Save an annotated image and its YOLO-format label file."""
    if "image" not in request.files:
        return jsonify({"success": False, "error": "No image provided"}), 400

    if "annotations" not in request.form:
        return jsonify({"success": False, "error": "No annotations provided"}), 400

    try:
        image_file = request.files["image"]
        annotations = json.loads(request.form.get("annotations", "[]"))
        if not annotations:
            return jsonify({"success": False, "error": "No bounding boxes provided"}), 400

        images_dir = Path(Config.ANNOTATIONS_FOLDER) / "images"
        labels_dir = Path(Config.ANNOTATIONS_FOLDER) / "labels"
        images_dir.mkdir(parents=True, exist_ok=True)
        labels_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        image_filename = f"annotation_{timestamp}.jpg"
        label_filename = f"annotation_{timestamp}.txt"

        image_path = images_dir / image_filename
        label_path = labels_dir / label_filename

        image_file.save(str(image_path))
        label_path.write_text("\n".join(str(line) for line in annotations) + "\n", encoding="utf-8")

        return jsonify({
            "success": True,
            "num_annotations": len(annotations),
            "image_filename": image_filename,
            "label_filename": label_filename,
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@annotation_bp.route("/annotation/export", methods=["GET"])
def export_annotations():
    """Export all saved annotations and data.yaml as a downloadable ZIP archive."""
    annotations_dir = Path(Config.ANNOTATIONS_FOLDER)
    images_dir = annotations_dir / "images"
    labels_dir = annotations_dir / "labels"

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        if images_dir.exists():
            for img_path in images_dir.iterdir():
                if img_path.is_file() and img_path.name != ".gitkeep":
                    zf.write(img_path, arcname=f"images/{img_path.name}")

        if labels_dir.exists():
            for lbl_path in labels_dir.iterdir():
                if lbl_path.is_file() and lbl_path.name != ".gitkeep":
                    zf.write(lbl_path, arcname=f"labels/{lbl_path.name}")

        data_yaml = Path(BASE_DIR) / "model" / "data.yaml"
        if data_yaml.exists():
            zf.write(data_yaml, arcname="data.yaml")

    buffer.seek(0)
    return send_file(
        buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name=f"sensvx_annotations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip",
    )
