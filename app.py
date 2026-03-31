from flask import Flask, request, jsonify
from flask_pymongo import PyMongo
from flask_cors import CORS

app = Flask(__name__)

# 🔥 CONEXIÓN A MONGODB ATLAS (TU LINK)
app.config["MONGO_URI"] = "mongodb+srv://nayeliherrera_db_user:SuUpaPedXiVZ7yRg@cluster0.n5cm8so.mongodb.net/fichasdb?retryWrites=true&w=majority"

mongo = PyMongo(app)

# CORS (para React)
CORS(app, resources={r"/*": {"origins": "*"}})

# 📌 REFERENCIA A LA COLECCIÓN
coleccion = mongo.db.fichas


# 🔄 CREAR FICHA
@app.route('/FICHAS', methods=['POST'])
def crear_ficha():
    data = request.get_json()
    tipo = data.get('tipo')

    if tipo == 'libro':
        required = ['nombre_autor', 'apellido_autor', 'anio', 'pagina']
    elif tipo == 'video':
        required = ['nombre', 'tema', 'anio', 'link']
    else:
        return jsonify({'error': 'Tipo inválido'}), 400

    for campo in required:
        if not data.get(campo):
            return jsonify({'error': f'Falta el campo: {campo}'}), 400

    # 🔥 Generar ID manual
    ultimo = coleccion.find_one(sort=[("id", -1)])
    nuevo_id = (ultimo["id"] + 1) if ultimo else 1

    data["id"] = nuevo_id

    coleccion.insert_one(data)

    return jsonify({'mensaje': 'Ficha creada', 'ficha': data}), 201


# 📋 LISTAR
@app.route('/FICHAS', methods=['GET'])
def listar_fichas():
    fichas = list(coleccion.find({}, {"_id": 0}))
    return jsonify(fichas), 200


# 📝 MODIFICAR
@app.route('/FICHAS/<int:id>', methods=['PUT'])
def modificar_ficha(id):
    data = request.get_json()

    resultado = coleccion.update_one(
        {"id": id},
        {"$set": data}
    )

    if resultado.matched_count == 0:
        return jsonify({'error': 'Ficha no encontrada'}), 404

    ficha_actualizada = coleccion.find_one({"id": id}, {"_id": 0})

    return jsonify({
        'mensaje': 'Ficha actualizada',
        'ficha': ficha_actualizada
    }), 200


# 🗑️ ELIMINAR
@app.route('/FICHAS/<int:id>', methods=['DELETE'])
def eliminar_ficha(id):
    resultado = coleccion.delete_one({"id": id})

    if resultado.deleted_count == 0:
        return jsonify({'error': 'Ficha no encontrada'}), 404

    return jsonify({'mensaje': 'Ficha eliminada'}), 200


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)