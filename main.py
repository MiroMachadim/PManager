import flask
import os
import dotenv
from ext import login_manager
from db_instance import db
from flask_bcrypt import Bcrypt
from flask import jsonify
from werkzeug.exceptions import HTTPException
from flask_cors import CORS

dotenv.load_dotenv()

app = flask.Flask(__name__)

CORS(app,
     resources={
         r"/api/*": {
             "origins": [
                 "http://localhost:5173",
                 "http://127.0.0.1:5173"
             ],
             "methods": ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
             "supports_credentials": True,
             "allow_headers": ["Content-Type", "Authorization"],
         }
     })

ALLOWED_EXTENSIONS = {"pdf", "docx"}
UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER")

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024
app.config["UPLOAD_EXTENSIONS"] = ALLOWED_EXTENSIONS

bcrypt = Bcrypt(app)
login_manager.init_app(app)
db.init_app(app)


def registrar_erros(app):

    @app.errorhandler(HTTPException)
    def tratar_erro(e):
        return jsonify({
            "erro": e.description,
            "status": e.code
        }), e.code

    @app.errorhandler(Exception)
    def tratar_excecao(e):
        return jsonify({"erro": "Erro interno", "status": 500}), 500


with app.app_context():
    db.reflect()

import model.Policial
from blueprints.admin.admin import admin_bp
from blueprints.auth.login import login_bp
from blueprints.forms.cadastros import cadastro_bp
from blueprints.forms.updates import update_bp
from blueprints.forms.view import view_bp
from blueprints.hubs.hubs import hub_bp
from blueprints.list.listas import lista_bp

app.register_blueprint(admin_bp)
app.register_blueprint(login_bp)
app.register_blueprint(cadastro_bp)
app.register_blueprint(update_bp)
app.register_blueprint(view_bp)
app.register_blueprint(hub_bp)
app.register_blueprint(lista_bp)

if __name__ == "__main__":
    app.run(debug=True)