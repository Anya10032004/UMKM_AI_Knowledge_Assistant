from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import String, DateTime, Integer, ForeignKey
from datetime import datetime
from app import db_umkm

class Users(db_umkm.Model):
    __tablename__ = "users"
    id : Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name : Mapped[str] = mapped_column(String(255), unique=True)
    email : Mapped[str] = mapped_column(String(255))
    password : Mapped[str] = mapped_column(String(255))
    role : Mapped[str] = mapped_column(String(225))

    def info_users(self):
        return {
            "id" : self.id,
            "name" : self.name,
            "password" : self.password,
            "email" : self.email,
            "role" : self.role           
            }


class Products(db_umkm.Model):
    __tablename__ = "products"
    id : Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_name : Mapped[str] = mapped_column(String(255))
    description : Mapped[str] = mapped_column(String(255))
    price : Mapped[int] = mapped_column(Integer)
    stock : Mapped[int] = mapped_column(Integer)
    admin_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    

    def info_products(self):
        return {
            "id" : self.id,
            "product_name" : self.product_name,
            "description" : self.description,
            "price" : self.price,
            "stock" : self.stock,
        }

class Document(db_umkm.Model):
    __tablename__ = "document"
    id : Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    filename : Mapped[str] = mapped_column(String(255))
    file_type : Mapped[str] = mapped_column(String(255))
    uploaded_id: Mapped[int] = mapped_column(ForeignKey("users.id"))


    def info_documents(self):
        return {
            "id" : self.id,
            "product name" : self.filename,
            "file type" : self.file_type,
            "id who upload": self.uploaded_id
        }


    # new column
    stored_name = db_umkm.Column(db_umkm.String(250))

   

    
    
    
    
    