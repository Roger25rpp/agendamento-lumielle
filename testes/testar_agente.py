r"""Confere que a leitura da mensagem do agente de IA no app (app/logica.js, lerMensagemAgente e kitDoCheckout) dá o mesmo
resultado do CRM (crm/mensagem_agente.py, §5.37) em milhares de mensagens fictícias. Roda junto com o testes\testar.py.
Sem rede: a conferência no ViaCEP do CRM não foi para o app (Rogerio, 11/12/2026)."""
import json
import os
import random
import subprocess
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("CRM_LUMIELLE", r"C:\CRM-Lumielle"))
from crm import mensagem_agente as ma  # noqa: E402

FIXOS = [
    "Prontinho, Ana 💛 Seu pedido está registrado: kit com 4 frascos (3 + 1 extra) por R$ 297,90, para Rua das Acácias, 120, "
    "apto 32, Jardim Primavera, Belo Horizonte, com preferência de entrega para sexta-feira. Assim que a entrega for agendada, "
    "você recebe uma mensagem automática do sistema com a data certinha 📦 O pagamento é na entrega 🌸",
    "Prontinho, meu bem 💛 Seu pedido está registrado com o kit de 3 frascos por R$ 297,90 à vista, para entrega na Avenida "
    "Fictícia, 1114, ap. 206, Vila Teste, Ilha Imaginária, Rio de Janeiro, CEP 21000-253.",
    "Anotei: 1 frasco para Rua Um, 5, Centro, Lagoa, e você prefere receber amanhã.",
    "kit de 6 frascos + 1 extra por R$ 397,90, para entrega no endereço Rua X, 10, Centro, Lagoa. CEP 33400-000. Obrigada!",
    "Kit de três frascos mais um extra por R$ 297,90 para Av. Brasil 4500 casa 2 - Centro - Curitiba/PR. Obrigada 💛",
    "*Kit de 12 frascos* por R$ 697,90, para entrega em Rua Doze, 12, Lapa, São Paulo 💛",
    "Oi, tudo bem?", "", "   ",
    "A entrega é na Rua Fictícia, 45, bairro Intersul, Alvorada (RS), CEP 94800-000. Kit de 3 frascos por R$ 297,90 💛",
    "Seu pedido: 3 frascos + 1 extra por R$ 297,90. Endereço: Rua Sete, 7, Cidade Lagoa, complemento casa 2. CEP 30.130-000",
    "Kit de 1 frasco por R$197,90 para entrega na Rua Ç, s/n, Bairro Ã. 🌸 Prefere receber no sábado",
    "Três frascos, R$ 1.377,50, entregar no seguinte endereço: Travessa B nº 9, bloco A, apto 201, Vila Rica, Niterói RJ 21.000-253",
]
KITS = ["kit de 3 frascos", "kit com 4 frascos (3 + 1 extra)", "6 frascos + 1 extra", "três frascos mais um extra",
        "1 frasco", "um frasco", "doze frascos", "12 frascos e 1 extra", "kit de 3 frascos +1", "2 frascos com mais 1 frasco extra",
        "Kit de TRÊS frascos", "0 frascos", "99 frascos", "frasco", "3frascos", "7 frascos + 1 extra"]
PRECOS = ["por R$ 297,90", "por R$297,90 à vista", "por R$ 1.377,50", "por r$ 100", "por R$ 397,90", "", "por R$ 12,5", "por R$ 677,90"]
INICIOS = ["para entrega na", "para a entrega no endereço:", "A entrega é na", "entrega será em", "para", "o endereço é",
           "Endereço:", "para o endereço", "", "entregar no seguinte endereço", "com entrega na"]
RUAS = ["Rua das Acácias", "Av. Brasil", "Avenida Fictícia", "R. Doze", "Travessa B", "Rodovia BR 101", "Praça da Sé",
        "Estr. Velha", "Quadra 3", "Rua 25 de Março", "Alameda Ç", "rua Ipê"]
RESTOS = ["120", "s/n", "nº 15", "apto 32", "ap. 206", "bloco A", "bairro Intersul", "Bairro: Centro", "Jardim Primavera",
          "Lagoa (MG)", "Belo Horizonte", "Curitiba/PR", "cidade Lagoa", "complemento casa 2", "Niterói RJ", "Vila Nova",
          "CEP 30130-000", "CEP: 21.000-253", "74000000", "Dr. Silva", "Sta. Luzia", "km 5"]
FINAIS = [".", ". CEP 33400-000.", " 💛", ", com preferência de entrega para sexta-feira.", " e você prefere receber amanhã.",
          ". Assim que a entrega for agendada 📦", "! Obrigada", "", ". O pagamento é na entrega 🌸", ", prefere receber no sábado",
          "\nCEP 30130-000", " ✨ com entrega para segunda", ". Obrigada!"]
ABERTURAS = ["Prontinho, Ana 💛 Seu pedido está registrado com o", "Prontinho! Seu pedido:", "Anotei:", "", "*Prontinho*, meu bem 💛",
             "Seu pedido está registrado:"]
LINKS = [{"id": 1, "plataforma": "Logzz", "grupo": "normal", "qtde": 3, "preco": 297.9},
         {"id": 2, "plataforma": "Logzz", "grupo": "extra", "qtde": 4, "preco": 297.9},
         {"id": 3, "plataforma": "Logzz", "grupo": "desconto", "qtde": 3, "preco": 277.9},
         {"id": 4, "plataforma": "Braip", "grupo": "normal", "qtde": 3, "preco": 297.9},
         {"id": 5, "plataforma": "Logzz", "grupo": "normal", "qtde": 1, "preco": 197.9},
         {"id": 6, "plataforma": "Logzz", "grupo": "plus", "qtde": 7, "preco": 397.9},
         {"id": 7, "plataforma": "Logzz", "grupo": None, "qtde": 12, "preco": 697.9},
         {"id": 8, "plataforma": "Braip", "grupo": "extra", "qtde": 4, "preco": None},
         {"id": 9, "plataforma": "Braip", "grupo": "normal", "qtde": 1, "preco": None},
         {"id": 10, "plataforma": "Logzz", "grupo": "normal", "qtde": None, "preco": None}]


def mensagens(sorte):
    yield from FIXOS
    for _ in range(4000):
        endereco = sorte.choice(RUAS) + sorte.choice([", ", " ", " - "]) + sorte.choice([", ", " - ", " ", "\n"]).join(
            sorte.sample(RESTOS, sorte.randint(0, 5)))
        partes = [sorte.choice(ABERTURAS), sorte.choice(KITS), sorte.choice(PRECOS) + ",", sorte.choice(INICIOS), endereco]
        if sorte.random() < .2:
            sorte.shuffle(partes)
        yield " ".join(partes) + sorte.choice(FINAIS)


def main():
    textos = list(mensagens(random.Random(1209)))
    js = subprocess.run(["node", os.path.join(PASTA, "rodar_agente.js")], capture_output=True, text=True, encoding="utf-8",
                        check=True, input=json.dumps({"textos": textos, "links": LINKS}))
    app = json.loads(js.stdout)
    erros = 0
    for texto, obtido in zip(textos, app):
        lido = ma.ler(texto)
        crm = {"lido": lido, "kits": [list(ma.kit_do_checkout(lido, LINKS, p)) for p in ("Logzz", "Braip", None)]}
        if json.loads(json.dumps(crm)) != obtido:
            erros += 1
            if erros <= 5:
                print("DIFERENTE:", repr(texto), "\n  CRM:", crm, "\n  app:", obtido)
    print(f"Mensagem do agente: {len(textos)} mensagens conferidas, {erros} diferenças.")
    return erros


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
