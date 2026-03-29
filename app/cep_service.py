import re

import requests

from config import Config


class CepInvalidoError(Exception):
    pass


class CepServiceUnavailableError(Exception):
    pass


def buscar_endereco_por_cep(cep: str) -> dict:
    cep_normalizado = re.sub(r"\D", "", cep or "")

    if len(cep_normalizado) != 8:
        raise CepInvalidoError("CEP invalido. Informe exatamente 8 digitos.")

    url = f"{Config.VIA_CEP_URL}/{cep_normalizado}/json/"

    try:
        response = requests.get(url, timeout=Config.VIA_CEP_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as error:
        raise CepServiceUnavailableError(
            "Nao foi possivel consultar a API de CEP no momento."
        ) from error

    data = response.json()

    if data.get("erro"):
        raise CepInvalidoError("CEP nao encontrado.")

    return {
        "cep": cep_normalizado,
        "endereco": data.get("logradouro") or "Nao informado",
        "cidade": data.get("localidade") or "Nao informada",
        "estado": data.get("uf") or "NI",
    }
