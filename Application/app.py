from flask import Flask, render_template, request
from flask_sqlalchemy import SQLAlchemy
from models.Meta import db
from models.Meta import Objetivo


app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tareas.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Conexion de la app con el objeto db
db.init_app(app)

# Crear las tablas sino existen
with app.app_context():
    db.create_all()

@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/cazador_metas", methods = ["GET", "POST"])
def cazador_metas():
    if request.method == "GET":
        print(Objetivo.query.all())
        return render_template("cazador.html", metas = Objetivo.query.all())

    
    elif request.method == "POST":
        print(request.form["meta"])
        titulo = request.form["meta"]
        if titulo != "":
            objetivo = Objetivo()
            objetivo.titulo = titulo
            objetivo.completada = False

            db.session.add(objetivo)
            db.session.commit()

        return f"Tu meta es {titulo}"
    

if __name__ == "__main__":
    app.run(debug = True, port = 3000)
