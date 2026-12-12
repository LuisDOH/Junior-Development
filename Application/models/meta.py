
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Objetivo(db.Model):
    __tablename__ = "objetivos"
    
    id = db.Column(db.Integer, primary_key = True)
    titulo = db.Column(db.String(120), nullable = False)
    completada = db.Column(db.Boolean, default=False, nullable=False)
