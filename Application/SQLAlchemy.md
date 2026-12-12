# Resumen de métodos clave — CRUD con Flask, SQLAlchemy y SQLite
 Para crear una tabla con datos es necesario crear una clase con los atributos 
 del registro que se quiere crear.

 ```python
  class Tarea(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    completada = db.Column(db.Boolean, default=False, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "completada": self.completada,
        }

    # Creando un nuevo registro y guardandolo en la base de datos
    nueva = Tarea(titulo=titulo)
    db.session.add(nueva)
    db.session.commit()
 ```

| Operación    | Acción principal                | Método de sesión / consulta                                                          |
| :----------- | :------------------------------ | :----------------------------------------------------------------------------------- |
| **Create**   | Insertar uno o varios           | `db.session.add()`, `db.session.add_all()`, `db.session.commit()`                    |
| **Read**     | Consultar todos / uno / filtrar | `.query.all()`, `.query.get_or_404(id)`, `.query.filter(...)`, `.first()`            |
| **Update**   | Modificar atributos o lote      | Asignar atributos + `db.session.commit()`, o `.query.filter(...).update(...)`        |
| **Delete**   | Borrar uno o lote               | `db.session.delete(obj)` + `db.session.commit()`, o `.query.filter(...).delete(...)` |
| **Rollback** | Revertir cambios ante error     | `db.session.rollback()`                                                              |



# Modificación y Eliminación de Tareas con Flask-SQLAlchemy

Partiendo del modelo `Tarea` definido anteriormente, aquí tienes los ejemplos completos para **actualizar** (`PUT`/`PATCH`) y **eliminar** (`DELETE`) registros en la base de datos.

## 1. Modificar una Tarea (`PUT` y `PATCH`)

Existen dos formas principales de actualizar registros en Flask-SQLAlchemy:
1. **Asignando atributos al objeto + `db.session.commit()`** (ideal para actualizar un registro individual y disparar validaciones o eventos de Python).
2. **Usando `.query.filter(...).update(...)`** (ideal para actualizaciones directas o masivas en SQL sin cargar los objetos en memoria).

### Opción A: Asignar atributos + `db.session.commit()`

En este enfoque recuperas la instancia del modelo, modificas sus propiedades en Python y confirmas la transacción.

```python
@app.route("/tareas/<int:tarea_id>", methods=["PUT", "PATCH"])
def actualizar_tarea(tarea_id):
    # 1. Buscar la tarea por su ID (devuelve 404 automáticamente si no existe)
    tarea = db.get_or_404(Tarea, tarea_id)

    # 2. Obtener los datos enviados en el JSON
    datos = request.get_json(silent=True) or {}

    # 3. Asignar nuevos valores a los atributos si vienen en la petición
    if "titulo" in datos:
        nuevo_titulo = (datos["titulo"] or "").strip()
        if not nuevo_titulo:
            return jsonify({"error": "El 'titulo' no puede estar vacío"}), 400
        tarea.titulo = nuevo_titulo

    if "completada" in datos:
        if not isinstance(datos["completada"], bool):
            return jsonify({"error": "El campo 'completada' debe ser booleano (true/false)"}), 400
        tarea.completada = datos["completada"]

    # 4. Guardar los cambios en la base de datos
    # Nota: No hace falta db.session.add(tarea) porque el objeto ya está en la sesión
    db.session.commit()

    return jsonify(tarea.to_dict()), 200
```

### Opción B: Usando `.query.filter(...).update(...)`

Este método ejecuta un `UPDATE` directamente en la base de datos y devuelve la cantidad de filas afectadas, sin necesidad de hacer un `SELECT` previo.

```python
@app.route("/tareas/<int:tarea_id>/directo", methods=["PATCH"])
def actualizar_tarea_directo(tarea_id):
    datos = request.get_json(silent=True) or {}
    campos_a_actualizar = {}

    if "titulo" in datos:
        nuevo_titulo = (datos["titulo"] or "").strip()
        if not nuevo_titulo:
            return jsonify({"error": "El 'titulo' no puede estar vacío"}), 400
        campos_a_actualizar["titulo"] = nuevo_titulo

    if "completada" in datos:
        if not isinstance(datos["completada"], bool):
            return jsonify({"error": "El campo 'completada' debe ser booleano"}), 400
        campos_a_actualizar["completada"] = datos["completada"]

    if not campos_a_actualizar:
        return jsonify({"error": "No se enviaron campos válidos para actualizar"}), 400

    # Ejecuta el UPDATE directamente en SQL y devuelve el número de filas modificadas
    filas_afectadas = Tarea.query.filter(Tarea.id == tarea_id).update(campos_a_actualizar)
    db.session.commit()

    if filas_afectadas == 0:
        return jsonify({"error": "Tarea no encontrada"}), 404

    tarea_actualizada = db.session.get(Tarea, tarea_id)
    return jsonify(tarea_actualizada.to_dict()), 200
```

> **¿Cuándo usar `.query.filter(...).update(...)`?** Es especialmente útil para **actualizaciones masivas** (por ejemplo, marcar todas las tareas pendientes como completadas en una sola consulta: `Tarea.query.filter(Tarea.completada == False).update({"completada": True})`).

#### Ejemplo de uso (con `curl`)

```bash
# Marcar la tarea con ID 1 como completada
curl -X PATCH http://127.0.0.1:5000/tareas/1 \
     -H "Content-Type: application/json" \
     -d '{"completada": true}'
```

## 2. Eliminar una Tarea (`DELETE`)

Para eliminar un registro, primero debes recuperarlo de la base de datos, pasarlo a `db.session.delete()` y confirmar con `db.session.commit()`.

```python
@app.delete("/tareas/<int:tarea_id>")
def eliminar_tarea(tarea_id):
    # 1. Buscar la tarea por su ID (si no existe, devuelve error 404)
    tarea = db.get_or_404(Tarea, tarea_id)

    # 2. Marcar el objeto para eliminación y confirmar
    db.session.delete(tarea)
    db.session.commit()

    # 3. Responder confirmando la eliminación
    return jsonify({"mensaje": f"Tarea {tarea_id} eliminada correctamente"}), 200
```

> **Nota sobre códigos HTTP:** Algunos desarrolladores prefieren devolver `return "", 204` (No Content) al eliminar, mientras que otros prefieren `200` con un mensaje JSON de confirmación como en el ejemplo. Ambos enfoques son válidos.

#### Ejemplo de uso (con `curl`)

```bash
# Eliminar la tarea con ID 1
curl -X DELETE http://127.0.0.1:5000/tareas/1
```

## 3. Operaciones fuera de una ruta (en scripts o consola)

Si necesitas modificar o eliminar registros desde un script separado o en la consola interactiva de Python, recuerda envolver el código dentro de `with app.app_context():`:

```python
from app import app
from models import Tarea, db

with app.app_context():
    # --- MODIFICAR (Opción A: Asignar atributos + commit) ---
    tarea = db.session.get(Tarea, 1)
    if tarea:
        tarea.titulo = "Título actualizado desde script"
        tarea.completada = True
        db.session.commit()

    # --- MODIFICAR (Opción B: .query.filter().update()) ---
    # Marca como completadas todas las tareas que aún estén en False
    Tarea.query.filter(Tarea.completada == False).update({"completada": True})
    db.session.commit()

    # --- ELIMINAR ---
    tarea_a_borrar = db.session.get(Tarea, 2)
    if tarea_a_borrar:
        db.session.delete(tarea_a_borrar)
        db.session.commit()
```

## Resumen de métodos clave

| Acción | Método / Función | ¿Requiere `db.session.commit()`? |
| :--- | :--- | :--- |
| **Buscar por ID (en ruta)** | `db.get_or_404(Tarea, id)` | No |
| **Buscar por ID (en script)** | `db.session.get(Tarea, id)` | No |
| **Modificar (por objeto)** | `tarea.campo = nuevo_valor` | **Sí** |
| **Modificar (directo/masivo)** | `Tarea.query.filter(...).update({...})` | **Sí** |
| **Eliminar registro** | `db.session.delete(tarea)` | **Sí** |
