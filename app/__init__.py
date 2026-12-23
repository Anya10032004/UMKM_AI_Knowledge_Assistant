from flask import Flask
from app.config import Config
from app.errors import register_error_handlers
from app.extensions import db_umkm, jwt_umkm, migrate


def create_umkm_app(config_class = Config): # create_app() function is used to changes on flask application
    app =  Flask(__name__) # Making the Flask app 

    app.config.from_object(config_class) #set up configuration
    db_umkm.init_app(app) # Initialize database
    jwt_umkm.init_app(app) # Initilaize jwt
    migrate.init_app(app, db_umkm)

    # Now we initialize the router
    from app.routes.auth import authen_bp
    from app.routes.products import product_bp
    from app.routes.document import document_bp
    from app.routes.chat import chat_bp
    from app.routes.rebuild_vector_database import vector_bp
    
    app.register_blueprint(authen_bp, url_prefix="/umkm_api")
    app.register_blueprint(product_bp, url_prefix="/umkm_api")
    app.register_blueprint(document_bp, url_prefix="/umkm_api")
    app.register_blueprint(chat_bp, url_prefix="/umkm_api")
    app.register_blueprint(vector_bp, url_prefix="/umkm_api")

    register_error_handlers(app)


    return app

