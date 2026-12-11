from flask import Blueprint, render_template, request, url_for, redirect, flash, jsonify
from flask_login import current_user, login_required
import service.sender_service as sender
import reposit.busca_banco as be

cadastro_bp = Blueprint('cadastro', __name__, url_prefix='/api')

@cadastro_bp.route('/cad_ocorrencia', methods=['GET','POST'])
@login_required
def cad_ocorrencia():
    if request.method == 'POST':
        dados = request.get_json()
        dados["created_by"] = current_user.id
        print(dados)

        enviado = sender.cadastrar_ocorrencia(dados)

        if enviado:
            bo_id = enviado
            suspeito = dados.get("suspeito")
            aviso = "Enviado"
            if suspeito:
                if sender.inserir_suspeito(suspeito,bo_id):
                    aviso = "enviado com sucesso"
                else:
                    aviso = "Aviso: Culpado não enviado"
            return jsonify({"sucess": True, "aviso": aviso})
        else:
            return jsonify({"sucess": False})

    print(be.listar_tipo())
    print(be.listar_Estado())
    return jsonify({
        "tipos": [
            {"id": x.id, "nome": x.nome} for x in be.listar_tipo()
        ],
        "status_list": [
            {"id": x.id, "nome": x.nome} for x in be.listar_Estado()
        ]
    })

@cadastro_bp.route('/cad_falta', methods=['POST'])
@login_required
def cad_falta():
    dados = dict()
    dados["data_inicio"] = request.form.get("data_inicio")
    dados["data_fim"] = request.form.get("data_fim")
    dados["arquivo_falta"] = request.files.get("arquivo_comprovante")
    dados["policial_id"] = current_user.id
    if sender.enviar_falta(dados):
        return jsonify({"sucess": True})
    else:
        return jsonify({"sucess": False})
