from flask import Blueprint, render_template, request, url_for, redirect, flash, jsonify
from flask_login import current_user, login_required
import service.sender_service as sender
import reposit.busca_banco as be
from service.user_service import adquirir_cpf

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
            suspeitos = dados.get("suspeitos") or []
            aviso = "Enviado"
            if suspeitos:
                todos_inseridos = True
                for cpf_suspeito in suspeitos:
                    cpf_limpo = adquirir_cpf(cpf_suspeito)
                    if not sender.inserir_suspeito(cpf_limpo, bo_id):
                        todos_inseridos = False

                if todos_inseridos:
                    aviso = "enviado com sucesso"
                else:
                    aviso = "Aviso: Culpado não enviado"
            return jsonify({"sucess": True, "aviso": aviso})
        else:
            return jsonify({"sucess": False})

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
