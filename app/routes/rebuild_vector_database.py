from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db_umkm
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import Users, Document
from app.rag import build_vector_database

vector_bp = Blueprint("vector_database", __name__)

vector_bp.route("/rebuild_vector", method=["POST"])
@jwt_required()
def knowledge_base():
    id_admin = get_jwt_identity()

    with Session(db_umkm.engine) as s:
        check = s.scalars(select(Users).where(Users.id == id_admin)).first()

        if check.role != "admin":
            return jsonify(
                {"status": "error", 
                "message": "You are not an adminn, you cannt acess this"}
                ), 400
        
    try:
        result = build_vector_database()
        return jsonify(result)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500




        