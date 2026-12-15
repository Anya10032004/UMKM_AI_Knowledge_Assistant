from app import create_umkm_app, db_umkm
import json 
from flask import Flask, jsonify,request
from flask_sqlalchemy import SQLAlchemy

# Where to start the app
umkm_store = create_umkm_app() 

# The app give a openng page, we do with api, because we want to show them
# we use GET 
@umkm_store.route("/umkm_api", methods=["GET"])
def main():
    return jsonify({
        "message": "Welcome to UMKM chatbots",
        "status": 200
    })

# This is for debugging, it will create the database when the app is run for 
if __name__ == "__main__":

    with umkm_store.app_context():
        db_umkm.create_all()     
    
    umkm_store.run(debug=True) 

