from datetime import datetime

from flasgger import Swagger
from flask import Flask, jsonify, request
from sqlalchemy.exc import IntegrityError

from cep_service import (
    CepInvalidoError,
    CepServiceUnavailableError,
    buscar_endereco_por_cep,
)
from config import Config
from database import db, ensure_cliente_schema, ensure_database_exists
from models import Cliente


swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "API CRUD de Clientes",
        "description": "API REST em Flask com integracao ViaCEP e persistencia em MySQL.",
        "version": "1.0.0",
    },
    "basePath": "/",
    "schemes": ["http"],
}


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    Swagger(app, template=swagger_template)

    ensure_database_exists()
    db.init_app(app)

    with app.app_context():
        db.create_all()
        # Garante as colunas novas quando o banco ja existia antes desta versao.
        ensure_cliente_schema()

    @app.get("/health")
    def health_check():
        """Health check da API.
        ---
        tags:
          - Sistema
        responses:
          200:
            description: API disponivel.
        """
        return jsonify({"status": "ok"}), 200

    @app.get("/ceps/<string:cep>")
    def consultar_cep(cep: str):
        """Consulta um CEP na API externa.
        ---
        tags:
          - CEP
        parameters:
          - in: path
            name: cep
            type: string
            required: true
            description: CEP com 8 digitos, com ou sem mascara.
        responses:
          200:
            description: Endereco encontrado.
          400:
            description: CEP invalido ou nao encontrado.
          503:
            description: API externa indisponivel.
        """
        try:
            endereco = buscar_endereco_por_cep(cep)
            return jsonify(endereco), 200
        except CepInvalidoError as error:
            return jsonify({"erro": str(error)}), 400
        except CepServiceUnavailableError as error:
            return jsonify({"erro": str(error)}), 503

    @app.get("/clientes")
    def listar_clientes():
        """Lista todos os clientes cadastrados.
        ---
        tags:
          - Clientes
        responses:
          200:
            description: Lista de clientes.
        """
        clientes = Cliente.query.order_by(Cliente.id.asc()).all()
        return jsonify([cliente.to_dict() for cliente in clientes]), 200

    @app.get("/clientes/<int:cliente_id>")
    def buscar_cliente(cliente_id: int):
        """Busca um cliente pelo identificador.
        ---
        tags:
          - Clientes
        parameters:
          - in: path
            name: cliente_id
            type: integer
            required: true
        responses:
          200:
            description: Cliente encontrado.
          404:
            description: Cliente nao encontrado.
        """
        cliente = db.session.get(Cliente, cliente_id)
        if not cliente:
            return jsonify({"erro": "Cliente nao encontrado."}), 404

        return jsonify(cliente.to_dict()), 200

    @app.post("/clientes")
    def criar_cliente():
        """Cria um cliente e enriquece os dados via CEP.
        ---
        tags:
          - Clientes
        parameters:
          - in: body
            name: body
            required: true
            schema:
              type: object
              required:
                - nome
                - email
                - cep
              properties:
                nome:
                  type: string
                  example: Maria Souza
                email:
                  type: string
                  example: maria@email.com
                cep:
                  type: string
                  example: 01001000
        responses:
          201:
            description: Cliente criado com sucesso.
          400:
            description: Campos invalidos ou CEP invalido.
          409:
            description: Email duplicado.
          503:
            description: API externa indisponivel.
        """
        payload = request.get_json(silent=True) or {}
        campos_obrigatorios = ["nome", "email", "cep"]
        campos_faltantes = [campo for campo in campos_obrigatorios if not payload.get(campo)]

        if campos_faltantes:
            return (
                jsonify(
                    {
                        "erro": "Campos obrigatorios ausentes.",
                        "campos": campos_faltantes,
                    }
                ),
                400,
            )

        try:
            # Enriquece o cadastro consultando o ViaCEP antes de salvar.
            endereco = buscar_endereco_por_cep(payload["cep"])
            cliente = Cliente(
                nome=payload["nome"],
                email=payload["email"],
                cep=endereco["cep"],
                endereco=endereco["endereco"],
                cidade=endereco["cidade"],
                estado=endereco["estado"],
                cep_consultado_em=datetime.utcnow(),
            )
            db.session.add(cliente)
            db.session.commit()
        except CepInvalidoError as error:
            return jsonify({"erro": str(error)}), 400
        except CepServiceUnavailableError as error:
            return jsonify({"erro": str(error)}), 503
        except IntegrityError:
            db.session.rollback()
            return jsonify({"erro": "Email ja cadastrado."}), 409

        return jsonify(cliente.to_dict()), 201

    @app.put("/clientes/<int:cliente_id>")
    def atualizar_cliente(cliente_id: int):
        """Atualiza os dados de um cliente.
        ---
        tags:
          - Clientes
        parameters:
          - in: path
            name: cliente_id
            type: integer
            required: true
          - in: body
            name: body
            required: true
            schema:
              type: object
              properties:
                nome:
                  type: string
                email:
                  type: string
                cep:
                  type: string
        responses:
          200:
            description: Cliente atualizado.
          400:
            description: CEP invalido.
          404:
            description: Cliente nao encontrado.
          409:
            description: Email duplicado.
          503:
            description: API externa indisponivel.
        """
        cliente = db.session.get(Cliente, cliente_id)
        if not cliente:
            return jsonify({"erro": "Cliente nao encontrado."}), 404

        payload = request.get_json(silent=True) or {}

        try:
            if payload.get("cep"):
                # Quando o CEP muda, o endereco e a data da consulta tambem precisam mudar.
                endereco = buscar_endereco_por_cep(payload["cep"])
                cliente.cep = endereco["cep"]
                cliente.endereco = endereco["endereco"]
                cliente.cidade = endereco["cidade"]
                cliente.estado = endereco["estado"]
                cliente.cep_consultado_em = datetime.utcnow()

            if payload.get("nome"):
                cliente.nome = payload["nome"]

            if payload.get("email"):
                cliente.email = payload["email"]

            db.session.commit()
        except CepInvalidoError as error:
            return jsonify({"erro": str(error)}), 400
        except CepServiceUnavailableError as error:
            return jsonify({"erro": str(error)}), 503
        except IntegrityError:
            db.session.rollback()
            return jsonify({"erro": "Email ja cadastrado."}), 409

        return jsonify(cliente.to_dict()), 200

    @app.delete("/clientes/<int:cliente_id>")
    def deletar_cliente(cliente_id: int):
        """Remove um cliente da base.
        ---
        tags:
          - Clientes
        parameters:
          - in: path
            name: cliente_id
            type: integer
            required: true
        responses:
          200:
            description: Cliente removido.
          404:
            description: Cliente nao encontrado.
        """
        cliente = db.session.get(Cliente, cliente_id)
        if not cliente:
            return jsonify({"erro": "Cliente nao encontrado."}), 404

        db.session.delete(cliente)
        db.session.commit()
        return jsonify({"mensagem": "Cliente removido com sucesso."}), 200

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"erro": "Rota nao encontrada."}), 404

    @app.errorhandler(500)
    def internal_server_error(_error):
        # Evita manter a sessao do banco em estado inconsistente apos erro inesperado.
        db.session.rollback()
        return jsonify({"erro": "Erro interno no servidor."}), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)