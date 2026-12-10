from flask import Blueprint, render_template, request, url_for, redirect, flash, jsonify
from flask_login import login_user, logout_user
import service.user_service as su

login_bp = Blueprint('login', __name__)

@login_bp.route('/api/login', methods=['POST'])
def login():
    #dados: cpf, senha
   dados = request.get_json()
   user = su.login_service(dados)
   if user:
      login_user(user)
      return jsonify({
          "user":
              {
                  "nome": user.nome_completo,
                  "data_nascimento": user.data_nascimento,
                  "sexo": user.sexo,
                  "cargo": user.cargo,
                  "id": user.get_id(),
                  "cidade": user.cidade,
                  "cpf": user.cpf,
                  "admin": user.admin
              }
          }
      )
      #if user.admin:
           #return redirect(url_for('admin.homepage'))
      #else:
           #return redirect(url_for("hub.homepage"))
   else:
       #flash("cpf ou senha inválida!", 'danger')
       return jsonify({"erro": "credenciais invalidas"}), 401
       #return redirect(url_for("login.login"))

@login_bp.route('/api//logout', methods=["POST"])
def logout():
    logout_user()
    return ""