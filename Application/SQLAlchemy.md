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