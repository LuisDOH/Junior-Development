from flask import Flask, render_template, request

server = Flask(__name__)

@server.route("/", methods=["GET", "POST"])
def inicio():
    if request.method == "GET":
        return render_template("index.html")
    elif request.method == "POST":
        print("Metodo post")
        nombre = request.form["nombre"]
        return f"Hola {nombre}, como estas?"


if __name__ == "__main__":
    server.run(debug = True, host="0.0.0.0",  port = 3000)
