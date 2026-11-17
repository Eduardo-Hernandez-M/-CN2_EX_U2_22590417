import os
import time
from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import OperationalError
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Asegurar que SQLAlchemy use el driver psycopg v3 instalado en requirements.txt
db_url = os.getenv('DATABASE_URL', 'postgresql+psycopg://postgres:admin1234@db:5432/agendatec_db')
if db_url.startswith('postgresql://'):
    db_url = db_url.replace('postgresql://', 'postgresql+psycopg://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

from app.models import Contacto
from app.routes.contacto import contacto_bp

# Esperar a que el contenedor db en el nodo Worker acepte conexiones
with app.app_context():
    for intento in range(12):
        try:
            db.create_all()
            print("Conectado a PostgreSQL correctamente.")
            break
        except OperationalError as e:
            print(f"Esperando base de datos en Worker ({intento + 1}/12): {e}")
            time.sleep(3)

app.register_blueprint(contacto_bp, url_prefix='/contactos')

@app.route('/')
def index():
    contactos = Contacto.query.all()
    return render_template('index.html', contactos=contactos)