from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db_umkm
from slchemy.orm import Session
from sqlalchemy import select
from app.model import Users

vector_bp = Blueprint("vector_database", __name__)

vector_bp.route("/knowledge", method=["POST"])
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

    