from flask import Blueprint, render_template, request, redirect, url_for, abort, flash, jsonify
import service.user_service as su
import service.sender_service as se
import reposit.conexao_banco as cb
from model.Policial import admin_required
from model.Tipo import Tipo
from model.Cargo import Cargo
from model.Estado import Estado
from model.Zona import Zona

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

#@admin_bp.route('/')
#@admin_required
#def homepage():
#    return render_template("home_admin.html")

#@admin_bp.route('/hub_admin')
#@admin_required
#def hub_admin():
#    return render_template("ver_opcoes_admin.html")

@admin_bp.route('/cad_policial', methods=['GET','POST'])
@admin_required
def cad_policial():
    if request.method == 'POST':
        dados = request.get_json()
        dados_oficial = dict()
        dados_pessoa = dict()
        dados_pessoa["nome"] = dados["nome_completo"]#request.form.get('nome_completo')
        dados_pessoa["cpf"] = dados["cpf"]#request.form.get('cpf')
        dados_pessoa["data_nascimento"] = dados["data_nascimento"]#request.form.get('data_nascimento')
        dados_pessoa["sexo"] = dados["sexo"]#request.form.get('sexo')
        dados_oficial["cpf"] = dados["cpf"]#request.form.get('cpf')
        dados_oficial["cargo"] = dados["cargo"]#request.form.get('cargo')
        dados_oficial["cidade"] = dados["cidade"]#request.form.get('cidade')
        dados_oficial["senha"] = dados["senha_provisoria"]#request.form.get('senha_provisoria')
        se.enviar_pessoa(dados_pessoa)
        sucesso = su.cadastro_oficial(dados_oficial)
        return jsonify({"sucesso": sucesso})

    return jsonify({
        "cargos":[
            {x.id,x.nome,x.posicao} for x in cb.listar(Cargo)
        ],
        "cidades":[
            {x.id,x.nome} for x in cb.listar(Zona)
        ]
    })
    #return render_template(
    #"cadastrar_policial.html",
    #    cargos=cb.listar(Cargo),
    #    cidades=cb.listar(Zona),
    #    erro=None,
    #)
@admin_bp.route('/list_perfis', methods=['GET','POST'])
@admin_required
def list_perfis():
    filtro_cpf = request.args.get('cpf')
    filtro_nome = request.args.get('nome')
    filtro_cidade = request.args.get('cidade')

    print(filtro_cpf, filtro_nome, filtro_cidade)

    policiais = su.listar_policial(filtro_cpf,filtro_nome,filtro_cidade)

    return jsonify({
        "policiais": [
            {x.id,x.cpf,x.cidade,x.cargo_id} for x in policiais
        ]
    })
    #return render_template("listar_perfis.html", policiais=policiais)

@admin_bp.route('/upd_policial/<int:id>', methods=['GET','PUT'])
@admin_required
def upd_policial(id):


    if request.method == 'PUT':
        dados = request.get_json()
        dados["id"] = id
        #dados["cargo"] = request.form.get("cargo")
        #dados["senha"] = request.form.get("senha")
        #dados["cidade"] = request.form.get("cidade")
        status = su.atualizar_oficial(dados)
        if status:
            sucesso = True
        else:
            sucesso = False

        return jsonify({"sucesso": sucesso})
    else:
        policial = su.iniciar_edicao(id)

        if policial:
            return jsonify({"id":policial.id,
                           "admin":policial.admin,
                           "cidade":policial.cidade,
                           "cargo":policial.cargo})
            return render_template("editar_policial.html", policial=policial)
        else:
            abort(404)
            return redirect(url_for("admin.list_perfis"))


@admin_bp.route('/upd_estados' , methods=['GET','PATCH'])
@admin_required
def upd_parametros():

    if request.method == 'PATCH':
        dados = request.get_json()
        #dados["categoria"] = request.form.get("categoria")
        #dados["nome"] = request.form.get("nome_item")
        if dados["categoria"] == "cargo":
            #posicao = request.form.get("posicao")
            dados["posicao"] = int(dados.get("posicao")) if dados.get("posicao") else None
            total = 2
        else:
            total = 1
        enviado = se.atualizar_parametros(dados, total)
        if enviado:
            sucesso = True
        else:
            sucesso = False
        return jsonify({"sucesso": sucesso})
        #return redirect(url_for("admin.upd_parametros"))
    tipos_crime_db = cb.listar(Tipo)
    status_db = cb.listar(Estado)
    cargos_db = cb.listar(Cargo)

    return jsonify({
        "tipos_crime": [{x.id,x.nome} for x in tipos_crime_db],
        "lista_status": [{x.id,x.nome} for x in status_db],
        "cargos": [{x.id,x.nome} for x in cargos_db]
    })
    #return render_template("editar_parametros.html", tipos_crime=tipos_crime_db, lista_status=status_db,cargos=cargos_db)
