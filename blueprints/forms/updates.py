from flask import Blueprint, render_template, request, url_for, redirect, flash, jsonify
from flask_login import current_user, login_required
from service.list_service import pedir_ocorrencias
from service.sender_service import atualizar_ocorrencia
import reposit.busca_banco as be
from model.Tipo import Tipo
from model.Estado import Estado

update_bp = Blueprint('update', __name__, url_prefix='/api')

@update_bp.route('/upd_ocorrencia/<int:id>', methods=['GET','PUT'])
@login_required
def upd_ocorrencia(id):

    ocorrencia = pedir_ocorrencias(id)

    if not ocorrencia:
        return jsonify({
            "erro": "id não encontrado"
        }),404
        #return redirect(url_for('lista.list_ocorrencia'))

    if request.method == 'PUT':

        dados_json = request.get_json()
        dados = {
            "id": id,
            "estado_id": dados_json.get("status"),
            "cidade": dados_json.get("cidade"),
            "tipo_id": dados_json.get("tipo_crime"),
            "cpf_vitima": dados_json.get("cpf_vitima"),
            "conteudo": dados_json.get("conteudo"),
            "updated_by": current_user.id
        }
        atualizar_ocorrencia(dados)

        #flash('Ocorrência atualizada com sucesso!', 'success')
        return jsonify({
            "sucess": True
        })
        #return redirect(url_for('lista.list_ocorrencia'))

    return jsonify({
        "ocorrencia": {
            "id": ocorrencia.id,
            "status": ocorrencia.status,
            "cidade": ocorrencia.cidade,
            "tipo_crime": ocorrencia.tipo_crime,
            "cpf_vitima": ocorrencia.cpf_vitima,
            "conteudo": ocorrencia.conteudo,
            "created_at": str(ocorrencia.created_at),
            "updated_at": str(ocorrencia.updated_at) if ocorrencia.updated_at else None,
            "policial_responsavel": ocorrencia.policial_responsavel,
            "policial_editor": ocorrencia.policial_editor
        },
        "tipos": [
            {"id": x.id, "nome": x.nome} for x in be.listar_tipo()
        ],
        "status_list": [
            {"id": x.id, "nome": x.nome} for x in be.listar_Estado()
        ]
    })
    #return render_template('editar_ocorrencia.html', ocorrencia=ocorrencia, tipos=be.listar_tipo(), status_list=be.listar_Estado())
