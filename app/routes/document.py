# CREATE, DELETE, UPDATE

# C, R, U, D


# import first
import os, uuid
from flask import request, jsonify, current_app, send_from_directory, Blueprint, send_file
from werkzeug.utils import secure_filename
from sqlalchemy.orm import Session
from sqlalchemy import select
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, Paper
from app import UPLOAD_FOLDER
from supabase import create_client
from dotenv import  load_dotenv
from io import BytesIO

load_dotenv()
SUPABASE_URL=os.getenv("SUPABASE_URL")
SUPABASE_KEY=os.getenv("SUPABASE_KEY")
SUPABASE_BUCKET="research-paper"

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


paper_bp = Blueprint("paper", __name__)
@paper_bp.route("/papers", methods=["POST"])
@jwt_required()
def create_paper():
    current_user_id = get_jwt_identity()    
    file = request.files.get("file")
    if not file or file.filename == "":
        return jsonify(error="file is required"), 400
    if not file.filename.lower().endswith(".pdf"):
        return jsonify(error="only PDF files are allowed"), 400

    # cek isi file benar-benar PDF (PDF selalu diawali "%PDF-")
    if file.read(5) != b"%PDF-":
        return jsonify(error="file is not a valid PDF"), 400
    file.seek(0)  # kembalikan posisi baca ke awal sebelum disimpan

    original = secure_filename(file.filename)       # bersihkan nama file berbahaya
    stored = f"{uuid.uuid4().hex}.pdf"              # nama acak, anti bentrok

    # Set the folder inside the supabase
    file_path = f"users/{current_user_id}/{stored}"

    ### Geting file content
    file_content = file.read()

    ### .upload() for upload the paper to supabase
    supabase.storage.from_(SUPABASE_BUCKET).upload(
        path = file_path,
        file=file_content,
        file_options={"content-type": "application/pdf"}
    )


    with Session(bind=db.engine) as session_yeah:
        paper = Paper(stored_title=stored, original_title=original, user_id = current_user_id)
        session_yeah.add(paper)
        session_yeah.commit()
        
        return jsonify(
            paper.paper_info() ), 201


@paper_bp.route("/papers/<int:paper_id>/file", methods=["GET"])
@jwt_required()
def download_file(paper_id):
    current_user_id = get_jwt_identity()
    with Session(bind=db.engine) as session:
        paper = session.scalars(select(Paper).where(Paper.id == paper_id)).first()
        if not paper:
            return jsonify({
                "status": 400,
                "message": "No paper with this ID"
            }), 400
        file_path = f"users/{current_user_id}/{paper.stored_title}"
        the_paper = supabase.storage.from_(SUPABASE_BUCKET).download(file_path) # .download() untuk ambil paper dari supabase
        return send_file(
            BytesIO(the_paper), # Converts bytes into a file-like to object because the file that 
                               # we get has type of byte but the program can read only file-like object
            as_attachment = True,
            download_name=paper.original_title,
            mimetype="application/pdf"
        
            )


@paper_bp.route("/papers/<int:paper_id>/file", methods=["DELETE"])
@jwt_required()
def delete_file(paper_id):
    current_user_id = get_jwt_identity()
    with Session(bind=db.engine) as session:
        paper = session.scalars(select(Paper).where(Paper.id == paper_id)).first()
        if not paper:
            return jsonify({
                "status": 400,
                "message": "No paper with this ID"
            }), 400

        file_path = f"users/{current_user_id}/{paper.stored_title}"
        the_paper = supabase.storage.from_(SUPABASE_BUCKET).remove([file_path]) # .remove() untuk delete paper dari supabase
        session.delete(paper)
        session.commit()
        return jsonify({"message": "Paper deleted successfully", "status": 200}), 200

# Imrprove fitures:
#  - bagaimana caranya supaya si paper waktu donwload akan masuk ke google drive dna bisa download file dari google drive