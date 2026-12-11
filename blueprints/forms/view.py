from flask import Blueprint, render_template, request, url_for, redirect, flash, jsonify
import service.list_service as listar
from service.sender_service import adquirir_cpf
from blueprints.hubs.hubs import ocorrencias

view_bp = Blueprint('view', __name__, url_prefix='/api')

@view_bp.route('/view/<cpf>', methods=['GET', 'POST'])
def ficha(cpf):
    cpf_limpo = adquirir_cpf(cpf)
    pessoa = listar.pedir_pessoa(cpf_limpo)
    if not pessoa:
        return jsonify({"erro": "pessoa não encontrada"})
    boletins = listar.pedir_ocorrencia_ficha(cpf_limpo)
    return jsonify({
        "pessoa": {
            "cpf": pessoa.cpf,
            "nome": pessoa.nome,
            "sexo": pessoa.sexo,
            "data_nasc": pessoa.data_nascimento.strftime("%d/%m/%Y")
        },
        "ocorrencias": [
            {
                "id": x.id,
                "data_registro": x.data_registro.strftime("%d/%m/%Y"),
                "tipo_crime": x.tipo_crime,
                "estado": "",
                "cidade": x.cidade,
                "status": x.status
            } for x in boletins
        ]
    })
    #return render_template("ficha_criminal.html", pessoa=pessoa, ocorrencias=boletins)
