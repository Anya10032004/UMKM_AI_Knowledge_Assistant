from flask import Flask
from app.config import Config
from app.errors import register_error_handlers
from app.extensions import db_umkm, jwt_umkm


def create_umkm_app(config_class = Config): # create_app() function is used to changes on flask application
    app =  Flask(__name__) # Making the Flask app 

    app.config.from_object(config_class) #set up configuration
    db_umkm.init_app(app) # Initialize database
    jwt_umkm.init_app(app) # Initilaize jwt

    # Now we initialize the router
    from app.routes.auth import authen_bp
    app.register_blueprint(authen_bp, url_prefix="/umkm_api")
    register_error_handlers(app)

    return app

