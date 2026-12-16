# C, R, U, D
from flask import Blueprint, Flask, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.security import check_password_hash, generate_password_hash
from sqlalchemy.orm import Session
from sqlalchemy import  select, func
from app import db_umkm
from app.models import Users, Products

product_bp = Blueprint("product", __name__)


@product_bp.route("/product", methods= ["POST"])
@jwt_required()
def create_product():
    user_id = get_jwt_identity()
    with Session(db_umkm.engine) as session_umkn:
        check_admin = session_umkn.scalars(select(Users.role).where(Users.id == user_id)).first()
        if check_admin != "admin":
            return jsonify({
                "status": 400,
                "message": "You are not an Admin!!, only admin can add product"
            }), 400
    
    data = request.get_json()
    name = data.get("product_name")
    desc = data.get("description")
    price = data.get("price")
    stock = data.get("stock")

    with Session(db_umkm.engine) as session_umkn:
        name_check =name.strip().lower()
        
        check_product = session_umkn.scalars(
            select(Products).where(func.lower(func.trim(Products.product_name)) == name_check)
            ).first()

        if check_product:
            return jsonify({
                "message": f"Product with the name {name} is already exist, if nees come changes, just updated it!!",
                "status": 400
            }), 400

        product = Products(
            product_name=name,
            description=desc,
            price=price,
            stock=stock,
            admin_id = user_id
        )
        session_umkn.add(product)
        session_umkn.commit()

        return jsonify(
            {
                "data":  product.info_products(),
                "message": "Data save success"
            }
           
        ), 200


@product_bp.route("/product", methods= ["GET"])
@jwt_required()
def read_product():
    user_id = get_jwt_identity()
    with Session(db_umkm.engine) as session_umkn:
        check_admin = session_umkn.scalars(select(Users.role).where(Users.id == user_id)).first()
        if check_admin != "admin":
            return jsonify({
                "status": 400,
                "message": "You are not an Admin!!, only admin can add product"
            }), 400

    with Session(db_umkm.engine) as session_umkn:
        products_list = session_umkn.scalars(select(Products)).all()
        if not products_list:
            return jsonify(
                {
                    "message": "No product has been created"
                }
            ), 400
        
        return jsonify(
            {
                "status": 200,
                "The list": [
                    {
                        "id": p.id,
                        "name": p.product_name,
                        "price": p.price,
                        "stock": p.stock
                    } for p in products_list
                ]
            }
        )

@product_bp.route("/product", methods= ["GET"])
@jwt_required()
def update_product():
    user_id = get_jwt_identity()
    with Session(db_umkm.engine) as session_umkn:
        check_admin = session_umkn.scalars(select(Users.role).where(Users.id == user_id)).first()
        if check_admin != "admin":
            return jsonify({
                "status": 400,
                "message": "You are not an Admin!!, only admin can add product"
            }), 400

    with Session(db_umkm.engine) as session_umkn:
        products_list = session_umkn.scalars(select(Products)).all()
        if not products_list:
            return jsonify(
                {
                    "message": "No product has been created"
                }
            ), 400
        
        return jsonify(
            {
                "status": 200,
                "The list": [
                    {
                        "id": p.id,
                        "name": p.product_name,
                        "price": p.price,
                        "stock": p.stock
                    } for p in products_list
                ]
            }
        )
       
     


        

