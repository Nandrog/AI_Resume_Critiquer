import os
from flask import Blueprint, jsonify, request, render_template

from services.ai_service import AIService
from services.pdf_service import PDFService

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/health")
def health():
    return jsonify({"status": "ok", "service": "ai-resume-critiquer"})


@main_bp.route("/upload", methods=["POST"])
def upload_resume():
    if "file" not in request.files or request.files["file"].filename == "":
        return jsonify({"success": False, "message": "Please select a PDF file to upload."}), 400

    uploaded_file = request.files["file"]
    success, text, error = PDFService.extract_text(uploaded_file)
    if not success:
        return jsonify({"success": False, "message": error}), 400

    return jsonify({"success": True, "extracted_text": text[:12000], "message": "Resume extracted successfully."})


@main_bp.route("/analyze", methods=["POST"])
def analyze_resume():
    data = request.get_json(silent=True) or {}
    resume_text = (data.get("resume_text") or "").strip()

    if not resume_text:
        return jsonify({"success": False, "message": "No resume text provided."}), 400

    try:
        ai_service = AIService()
        result = ai_service.analyze_resume(resume_text)
        return jsonify({"success": True, "analysis": result})
    except ValueError as exc:
        return jsonify({"success": False, "message": str(exc)}), 400
    except RuntimeError as exc:
        return jsonify({"success": False, "message": str(exc)}), 502
    except Exception as exc:
        return jsonify({"success": False, "message": "Analysis failed. Please try again later."}), 500
