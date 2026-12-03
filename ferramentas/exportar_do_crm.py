r"""Leva os links de checkout e a Galeria do CRM para o aplicativo e publica (pedido e autorização do Rogerio, 13/10/2026).

Abre o banco do CRM SÓ PARA LEITURA e lê SÓ estas tabelas, sem nenhum dado de cliente:
- checkout_links: id, plataforma, grupo, oferta, quantidade, preço e link;
- configuracoes: só os textos e a imagem de Configurações → Agendamento (03/11/2026), que vão embaralhados como as mensagens;
- imagens: nome, arquivo, plataforma e grupo da Galeria;
- respostas, grupos_resposta, objecoes, objecoes_secoes e objecoes_mensagens (24/10/2026): os textos prontos, sem as
  mensagens RMK. Vão EMBARALHADOS com a senha de C:\CRM-Lumielle\senha_do_app.txt (veja ferramentas/mensagens.py) e
  só se nenhum texto tiver cara de telefone, CPF, e-mail ou CEP.
Copia as imagens da pasta galeria do CRM para app/galeria, grava app/dados.js e publica (ferramentas/publicar.py).
Na tela aparecem só as contagens. É o Rogerio quem roda, no computador (uma linha):
    C:\CRM-Lumielle\.venv\Scripts\python.exe C:\Agendamento-Lumielle\ferramentas\exportar_do_crm.py
"""
import argparse
import json
import os
import shutil
import sqlite3
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mensagens  # noqa: E402

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(PASTA, "app")
CRM = os.environ.get("CRM_LUMIELLE", r"C:\CRM-Lumielle")
SENHA = os.path.join(CRM, "senha_do_app.txt")
ORDEM_GRUPO = "CASE grupo WHEN 'normal' THEN 1 WHEN 'extra' THEN 2 WHEN 'desconto' THEN 3 WHEN 'plus' THEN 4 ELSE 5 END"


def textos_do_agendamento(con):
    """Mensagem de fechamento e Estoque indisponível: os textos de Configurações → Agendamento (os originais, se não mudaram)."""
    sys.path.insert(0, CRM)
    from crm import agendamento
    modelos, estoque = agendamento.modelos(con), agendamento.estoque(con)
    def caminho(imagem_id):
        imagem = con.execute("SELECT arquivo FROM imagens WHERE id = ?", (imagem_id,)).fetchone() if imagem_id else None
        return "galeria/" + os.path.basename(imagem["arquivo"]) if imagem else None
    # Acompanhamento do estoque (CRM de 12/11/2026, no app em 14/11/2026): EST-001, EST-002, "quando chega?" e a imagem
    # do acompanhamento (sem escolha, a mesma do aviso). CRM mais antigo, sem esses textos: ficam vazios.
    return {"Logzz": modelos["Logzz"], "Braip": modelos["Braip"], "estoque_previsao": estoque["previsao"],
            "estoque_sem_previsao": estoque["sem_previsao"],
            "estoque_imagem": caminho(estoque["imagem_id"]),
            "estoque_acompanhamento": estoque.get("acompanhamento", ""),
            "estoque_acompanhamento_curto": estoque.get("acompanhamento_curto", ""),
            "estoque_quando_chega": estoque.get("quando_chega", ""),
            # Estoque voltou (CRM de 19/11/2026): EST-003 e EST-004. CRM mais antigo: ficam vazios.
            "estoque_voltou": estoque.get("voltou", ""),
            "estoque_voltou_curto": estoque.get("voltou_curto", ""),
            # Pedido registrado (CRM de 21/11/2026): legenda e imagem própria. CRM mais antigo: ficam vazios.
            "estoque_registrado": estoque.get("registrado", ""),
            "estoque_imagem_registrado": caminho(estoque.get("imagem_registrado_id")),
            "estoque_imagem_acompanhamento": caminho(estoque.get("imagem_acompanhamento_id", estoque["imagem_id"]))}


def situacoes_do_crm():
    """"Deu algum problema na Logzz?" (CRM, §5.32; no app em 26/11/2026): a lista de situações vem do CRM, sem cópia aqui.
    No app não existe o quadro da DIA-03 nem o gravar: a DIA-03 entra como resposta comum de "Dia pedido não abriu" e
    os passos dizem para gravar no CRM. CRM sem a central (antes de 26/11/2026): lista vazia."""
    sys.path.insert(0, CRM)
    try:
        from crm import situacoes
    except ImportError:
        return []
    lista = []
    for s in situacoes.SITUACOES:
        s = dict(s, passos=list(s["passos"]), codigos=list(s["codigos"]))
        if s["id"] == "dia-nao-abriu":
            s["codigos"] = ["DIA-03"] + [c for c in s["codigos"] if c != "DIA-03"]
            s["passos"] = [p.replace("Escolher abaixo o dia em que agendou e mandar a DIA-03.",
                                     "Escolher abaixo os dois dias e mandar a DIA-03.")
                            .replace("\"Gravar na ficha do lead\" cria a tarefa",
                                     "No CRM, \"Gravar na ficha do lead\" (com o dia agendado) cria a tarefa")
                           for p in s["passos"]]
        item = {k: s.get(k) for k in ("id", "titulo", "sub", "aparece", "mandar", "passos", "datas", "codigos",
                                      "aviso_bairro", "gravar")}
        # Respostas em grupos com título (CRM de 02/12/2026): nenhuma vem escolhida. CRM mais antigo: lista vazia.
        item["grupos"] = [{"titulo": t, "sub": sub, "codigos": list(c)} for t, sub, c in s.get("grupos", [])]
        lista.append(item)
    return lista


def ler_crm(banco):
    con = sqlite3.connect(f"file:{banco}?mode=ro", uri=True)  # só leitura
    con.row_factory = sqlite3.Row
    try:
        links = [dict(r) for r in con.execute(
            "SELECT id, plataforma, grupo, oferta, qtde, preco, link FROM checkout_links"
            f" ORDER BY plataforma = 'Braip', {ORDEM_GRUPO}, ordem, id")]
        colunas = {r["name"] for r in con.execute("PRAGMA table_info(imagens)")}
        if "grupo" in colunas:  # migração 27 do CRM (23/10/2026): galeria separada como o Checkout
            imagens = [dict(r) for r in con.execute(
                "SELECT titulo, arquivo, plataforma, grupo FROM imagens"
                f" ORDER BY CASE plataforma WHEN 'Logzz' THEN 1 WHEN 'Braip' THEN 2 ELSE 3 END, {ORDEM_GRUPO}, ordem, id")]
        else:  # o CRM ainda não foi aberto depois da mudança
            imagens = [dict(r, plataforma=None, grupo=None) for r in con.execute(
                "SELECT titulo, arquivo FROM imagens ORDER BY ordem, id")]
        textos = mensagens.ler(con)
        textos["agendamento"] = textos_do_agendamento(con)
        textos["situacoes"] = situacoes_do_crm()
    finally:
        con.close()
    return links, imagens, textos


def exportar(banco, galeria_crm, arquivo_senha=SENHA):
    """Levanta mensagens.DadoPessoal ou mensagens.SenhaInvalida antes de gravar qualquer coisa."""
    links, imagens, textos = ler_crm(banco)
    mensagens.conferir_dados_pessoais(textos)
    senha = mensagens.ler_senha(arquivo_senha)
    destino = os.path.join(APP, "galeria")
    os.makedirs(destino, exist_ok=True)
    validas = []
    for i in imagens:
        nome = os.path.basename(i["arquivo"])
        origem = os.path.join(galeria_crm, nome)
        if not os.path.isfile(origem):
            print(f'Aviso: o arquivo da imagem "{i["titulo"]}" não está na pasta galeria do CRM; ficou de fora.')
            continue
        alvo = os.path.join(destino, nome)
        if not os.path.isfile(alvo) or os.path.getsize(alvo) != os.path.getsize(origem):
            shutil.copy2(origem, alvo)
        validas.append({"titulo": i["titulo"], "arquivo": "galeria/" + nome, "plataforma": i["plataforma"],
                        "grupo": i["grupo"]})
    usados = {os.path.basename(i["arquivo"]) for i in validas}
    for nome in os.listdir(destino):  # imagem que saiu da Galeria do CRM sai do app também
        if nome not in usados:
            os.remove(os.path.join(destino, nome))
    dados = {"exportado_em": datetime.now().strftime("%d/%m/%Y %H:%M"), "checkout": links, "imagens": validas,
             "mensagens": mensagens.cifrar(textos, senha) if senha else None}
    with open(os.path.join(APP, "dados.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("/* Gerado por ferramentas/exportar_do_crm.py (links de checkout e Galeria do CRM). Não edite à mão. */\n"
                "self.DADOS = " + json.dumps(dados, ensure_ascii=False, indent=1) + ";\n")
    print(f"Do CRM: {len(links)} links de checkout e {len(validas)} imagens da Galeria.")
    n_resp = sum(len(g["itens"]) for g in textos["respostas"])
    n_obj = sum(len(s["itens"]) for s in textos["objecoes"])
    if senha:
        print(f"Mensagens (com senha): {n_resp} respostas e {n_obj} objeções.")
    else:
        print(f"Aviso: as mensagens NÃO foram para o app, porque falta o arquivo da senha ({arquivo_senha}).\n"
              "  Crie esse arquivo no Bloco de Notas com uma frase de 4 palavras ou mais na primeira linha e rode de novo.")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # acentos certos na tela
    opcoes = argparse.ArgumentParser(description="Leva os links de checkout e a Galeria do CRM para o aplicativo.")
    opcoes.add_argument("--banco", default=os.path.join(CRM, "crm.db"))
    opcoes.add_argument("--galeria", default=os.path.join(CRM, "galeria"))
    opcoes.add_argument("--sem-publicar", action="store_true")
    args = opcoes.parse_args()
    try:
        exportar(args.banco, args.galeria)
    except mensagens.DadoPessoal as erro:
        print("NADA FOI PUBLICADO. Estes textos parecem ter dado de cliente; corrija no CRM e rode de novo:")
        for achado in erro.args[0]:
            print("  - " + achado)
        sys.exit(1)
    except mensagens.SenhaInvalida as erro:
        print("NADA FOI PUBLICADO. " + str(erro))
        sys.exit(1)
    if not args.sem_publicar:
        sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
        import publicar
        publicar.main()


if __name__ == "__main__":
    main()
