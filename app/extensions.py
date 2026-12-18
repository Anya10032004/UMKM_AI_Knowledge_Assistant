from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate


db_umkm = SQLAlchemy()
jwt_umkm = JWTManager()
migrate = Migrate()