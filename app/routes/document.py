# CREATE, DELETE, UPDATE

# C, R, U, D


# import first
import os, uuid
from flask import request, jsonify, current_app, send_from_directory, Blueprint, send_file
from werkzeug.utils import secure_filename
from sqlalchemy.orm import Session
from sqlalchemy import select
from flask_jwt_extended import jwt_required, get_jwt_identity
from supabase import create_client
from dotenv import  load_dotenv
from io import BytesIO
from app.extensions import db_umkm
from app.models import Users, Document





# Getting the url, key, and bucket name of teh supabase
load_dotenv()
SUPABASE_URL=os.getenv("SUPABASE_URL")
SUPABASE_KEY=os.getenv("SUPABASE_KEY")
SUPABASE_BUCKET=os.getenv("SUPABASE_BUCKET")


# To connect python with supabase
supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)

document_bp = Blueprint("document", __name__)
@document_bp.route("/documents", methods=["POST"])
@jwt_required()
def create_document():
    current_user_id = get_jwt_identity() 
    file = request.files.get("file")
    if not file or file.filename == "":
        return jsonify(error="file is required"), 400

     # cek isi file benar-benar PDF (PDF selalu diawali "%PDF-")
    if file.read(5) != b"%PDF-":
        return jsonify(error="file is not a valid PDF"), 400
    file.seek(0)  # kembalikan posisi baca ke awal sebelum disimpan

    with Session(db_umkm.engine) as session_umkn:
        check_admin = session_umkn.scalars(select(Users.role).where(Users.id == current_user_id)).first()
        if check_admin != "admin":
            return jsonify({
                "status": 400,
                "message": "You are not an Admin!!, only admin can add product"
            }), 400   



    original = secure_filename(file.filename)       # bersihkan nama file berbahaya
    stored = f"{uuid.uuid4().hex}.pdf"              # nama acak, anti bentrok

    # Set the folder inside the supabase
    # file_path = f"users/{current_user_id}/{stored}"
    file_path = f"documents/{stored}"

    ### Geting file content
    file_content = file.read()

    ### .upload() for upload the paper to supabase
    supabase.storage.from_(SUPABASE_BUCKET).upload(
        path = file_path,
        file=file_content,
        file_options={"content-type": "application/pdf"}
    )

    with Session(bind=db_umkm.engine) as session_yeah:
        doc= Document(filename=original, 
                      stored_name=stored,
                      file_type = "pdf",
                      uploaded_id = current_user_id
                      )
        session_yeah.add(doc)
        session_yeah.commit()
        
        return jsonify( {
            "message": "file has been successfuly add to the database"
            }
            ), 201

@document_bp.route("/documents", methods=["GET"])
@jwt_required()
def read_document():
    current_user_id = get_jwt_identity() 
    with Session(db_umkm.engine) as session_umkn:
        check_admin = session_umkn.scalars(select(Users.role).where(Users.id == current_user_id)).first()
        if check_admin != "admin":
            return jsonify({
                "status": 400,
                "message": "You are not an Admin!!, only admin can add product"
            }), 400   
        
        files = session_umkn.scalars(select(Document)).all()

        if not files:
            return jsonify({
                "message": "NO FILEE",
                "status": 400
            }), 400

        return jsonify({
            "Data": [
                {
                "document id": d.id,
                "file name": d.filename,
                "file type": d.file_type,
                "id who upload": d.uploaded_id   
                } 
                for d in files
               ],
            "status": 200
        }), 200



 
@document_bp.route("/document/<int:paper_id>/file", methods=["GET"])
@jwt_required()
def download_file(paper_id):
    current_user_id = get_jwt_identity()

    with Session(db_umkm.engine) as session_umkn:
        check_admin = session_umkn.scalars(select(Users.role).where(Users.id == current_user_id)).first()
        if check_admin != "admin":
            return jsonify({
                "status": 400,
                "message": "You are not an Admin!!, only admin can add product"
            }), 400   

    with Session(bind=db_umkm.engine) as session:
        doc = session.scalars(select(Document).where(Document.id == paper_id)).first()
        if not doc:
            return jsonify({
                "status": 400,
                "message": "No document with this ID"
            }), 400
        file_path = f"documents/{doc.stored_name}"
        # file_path = f"users/{current_user_id}/{doc.stored_name}"
        the_paper = supabase.storage.from_(SUPABASE_BUCKET).download(file_path) # .download() untuk ambil paper dari supabase
        return send_file(
            BytesIO(the_paper), # Converts bytes into a file-like to object because the file that 
                                # we get has type of byte but the program can read only file-like object
            as_attachment = True, # so that we can direct download the file
            download_name=doc.filename, # set the name of the file after we download it
            mimetype="application/pdf" # set the type of the file so the browser know how to handle teh files
        
            )


@document_bp.route("/document/<int:paper_id>/file", methods=["DELETE"])
@jwt_required()
def delete_file(paper_id):
    current_user_id = get_jwt_identity()
    with Session(db_umkm.engine) as session_umkn:
        check_admin = session_umkn.scalars(select(Users.role).where(Users.id == current_user_id)).first()
        if check_admin != "admin":
            return jsonify({
                "status": 400,
                "message": "You are not an Admin!!, only admin can add product"
            }), 400   
    
    with Session(bind=db_umkm.engine) as session:
        doc = session.scalars(select(Document).where(Document.id == paper_id)).first()
        if not doc:
            return jsonify({
                "status": 400,
                "message": "No document with this ID"
            }), 400
        file_path = f"documents/{doc.stored_name}"
        the_paper = supabase.storage.from_(SUPABASE_BUCKET).remove(file_path) # .remove() untuk delete paper dari supabase
        session.delete(doc)
        session.commit()
        return jsonify({"message": "Document deleted successfully", "status": 200}), 200


# Imrprove fitures:
#  - bagaimana caranya supaya si paper waktu donwload akan masuk ke google drive dna bisa download file dari google drive