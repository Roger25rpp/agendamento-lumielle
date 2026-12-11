# Agendamento Lumielle (aplicativo de celular)

Endereço: https://roger25rpp.github.io/agendamento-lumielle/ (abrir no Chrome do celular → "Instalar app").

O mesmo "Agendamento" do CRM (WhatsApp → Agendamento), feito para o celular. Você cola o que a cliente mandou
(nome, CPF, telefone e CEP, em qualquer ordem), e o app devolve os campos prontos para o formulário da Logzz, cada um
com o seu "Copiar". Também avisa se o CEP está na cobertura da Logzz, mostra se a Logzz atende o DDD do telefone
(aproximado) e tem um quadro de Anotações.

- **Nada sai do celular.** O app não envia nada para lugar nenhum. O texto colado e as anotações ficam guardados só no
  aparelho, até você tocar em Limpar ou em Apagar anotações.
- Depois de instalado, funciona **sem internet**.
- Não tem dado de cliente nesta pasta. A lista de CEPs da Logzz (`app/cobertura.js`) só tem faixas de CEP e cidades, e a
  tabela de DDDs (`app/ddd.js`) só tem DDD, estado, cidade de referência e contagem de municípios atendidos.

## Pastas
- `app/`: o aplicativo (é só isto que vai para a internet; as Mensagens vão embaralhadas).
- `ferramentas/atualizar.py`: copia a lista de CEPs do CRM para o app, gera a tabela de DDDs e marca a versão nova.
- `testes/testar.py`: confere que o app dá o mesmo resultado do CRM (3.000 textos fictícios).

## Quando a lista de CEPs da Logzz mudar
1. Troque o arquivo no CRM, como já faz (`C:\CRM-Lumielle\cobertura\cobertura_logzz.xlsx`).
2. Rode: `C:\CRM-Lumielle\.venv\Scripts\python.exe ferramentas\publicar.py`. Ele atualiza a lista, confere o app
   contra o CRM e publica. O celular pega a versão nova na próxima vez que abrir o app com internet. Às vezes ele só
   pega na segunda abertura.

## Quando mudar os links de checkout ou a Galeria no CRM
No computador, cole esta linha na conversa do Claude Code (qualquer pasta), com o `!` na frente:

    ! cd /c/CRM-Lumielle && .venv/Scripts/python ../Agendamento-Lumielle/ferramentas/exportar_do_crm.py

O Claude não roda esse comando: ele lê o banco real do CRM, então quem roda é o Rogerio (17/11/2026).

Ele abre o banco do CRM só para leitura, pega só os links de checkout e as imagens da Galeria (nada de cliente), atualiza
a lista de CEPs e publica. As imagens da Galeria ficam públicas no endereço do app (decisão de 13/10/2026: só produto).

## Aba Mensagens (Respostas e Objeções, com senha; 24/10/2026)
- O mesmo comando leva as Respostas e as Objeções do CRM (sem as mensagens de Recompra). Elas vão **embaralhadas** com a
  senha do arquivo `C:\CRM-Lumielle\senha_do_app.txt` (primeira linha, uma frase de 4 palavras ou mais). Esse arquivo
  fica só no computador: não vai para o Git nem para a internet. Sem ele, o comando publica o resto e avisa que as
  mensagens ficaram de fora.
- No celular, a aba Mensagens pede a mesma frase **uma vez** (maiúsculas não fazem diferença). Depois abre sozinha. Pede
  de novo se a senha mudar, se os dados do navegador forem apagados ou num celular novo.
- Esqueceu a senha? Escreva uma nova no arquivo, rode o comando e digite a nova no celular. Nada se perde.
- Trava: se algum texto tiver cara de telefone, CPF, e-mail ou CEP, **nada é publicado** e o comando diz qual texto é.
- **Objeções em botões (17/11/2026):** em Mensagens → Objeções, cada resposta é um botão com o código e o título, 3 por
  linha, separados por seção. Tocar abre a resposta completa logo abaixo (a cliente, resultado esperado, orientação e as
  mensagens com Enviar e Copiar); "Fechar" ou tocar de novo fecha. A busca filtra os botões.
- **Respostas em botões (21/11/2026):** Mensagens → Respostas igual: um botão por resposta (o título), 3 por linha, por
  grupo; tocar abre a resposta logo abaixo, com Enviar e Copiar.
- `app/cifra.js` e `ferramentas/mensagens.py` fazem o mesmo embaralhamento; `testes/testar_mensagens.py` confere os dois
  (roda junto com o `testes/testar.py`).

## Mensagem de fechamento e Estoque indisponível (03/11/2026)
- Na tela Agendamento: endereço separado em campos, kit com preço pelo CEP, dia, turno e a mensagem com Copiar e Enviar.
- Os textos vêm de Configurações → Agendamento do CRM, no mesmo comando, embaralhados com a mesma senha da aba Mensagens. Sem
  a senha digitada neste celular, a mensagem não aparece.
- "Copiar para o CRM" gera um bloco que começa com `#AGENDAMENTO-LUMIELLE`. Mande para você mesmo e, no computador, cole em
  Dados da cliente, no Agendamento do CRM. Nada sai do celular sozinho.
- O inverso (18/11/2026): na ficha do lead do CRM, "Levar para o celular" copia o mesmo bloco com o agendamento gravado.
  Mande para você mesmo, copie no celular e toque em "Colar": dados, endereço, kit, dia e turno ficam preenchidos (o que
  estava nesses campos é trocado). Dia que já passou fica de fora; escolha de novo.
- O que está nos campos fica só no celular até tocar em Limpar, em Dados da cliente. Limpe antes de começar outra cliente.
- `testes/testar_fechamento.py` confere o app contra o CRM (roda junto com o `testes/testar.py`).

## Mensagem do agente (11/12/2026)
- Na Mensagem de fechamento, acima do Endereço: cole o "Prontinho… seu pedido está registrado…" do agente de IA e toque em
  "Ler a mensagem". O kit (com o "+1 extra"), o valor, o endereço e o CEP vão para os campos, e o dia que ela prefere aparece
  só para conferir. Igual ao CRM (§5.37). CEP da mensagem diferente do CEP dos dados da cliente: aviso com "Usar", sem trocar
  sozinho.
- O kit do Check-out é escolhido pela quantidade e pelo preço, na plataforma do CEP. Sem CEP, o kit entra assim que o CEP for
  preenchido.
- **Sem a conferência no ViaCEP** do CRM (Rogerio, 11/12/2026): o app continua sem mandar nada para fora do celular. Se a
  mensagem não traz o CEP, o app pede para perguntar à cliente.
- `lerMensagemAgente` e `kitDoCheckout` em `app/logica.js` são cópia de `crm/mensagem_agente.py`;
  `testes/testar_agente.py` confere os dois em 4.013 mensagens fictícias (roda junto com o `testes/testar.py`).

## Deu algum problema na Logzz? (26/11/2026)
- Logo abaixo da mensagem de fechamento, igual ao fim do Agendamento do CRM (§5.32): 9 botões (cidade sem Logzz, endereço
  recusado, dia pedido indisponível, dia pedido não abriu, domingo ou feriado, estoque, já existe uma entrega, garantia
  logística, reagendar frustrado). Cada um mostra quando aparece, quando mandar, o que fazer, as datas e a resposta já
  preenchida (nome, cidade, kit e datas da mensagem de fechamento), editável, com Enviar e Copiar.
- A lista e os textos vêm do CRM no mesmo comando, embaralhados com a senha da aba Mensagens. Sem a senha, o quadro pede
  para abrir Mensagens. Nada é gravado aqui: o que precisa ficar registrado vai pelo "Copiar para o CRM".
- `app/situacoes.js` é cópia do preenchimento de `crm/situacoes.py`; `testes/testar_situacoes.py` confere os dois (roda
  junto com o `testes/testar.py`).

## Regra importante
A lógica fica em `app/logica.js` e é uma cópia de `crm/agendamento.py` (com a mensagem de fechamento), `crm/cobertura.py` e da função
`ddd_na_cobertura` de `crm/regioes.py`, e (desde 11/12/2026) da leitura de `crm/mensagem_agente.py`. Se o Agendamento do CRM
mudar, mude também o `logica.js` e rode `testes/testar.py`.

## Histórico
- 12/10/2026: primeira versão. Mesmas funções do Agendamento do CRM: regra do 9, " ." no nome único, CPF conferido,
  cobertura da Logzz. Tem também o botão "Colar", que pega o que está copiado no celular e já formata.
- 13/10/2026: "Colar" acrescenta numa linha nova (não apaga o que já está no quadro); entende várias mensagens
  copiadas no WhatsApp do celular ("[12/10, 10:26] Nome: texto"); tela compacta, com os dados e o resultado na mesma
  tela, sem rolar.
- 13/10/2026: abas Check-out (links da Logzz e da Braip por grupo, com Abrir e Copiar, sem imagens) e Galeria
  (Enviar pelo compartilhar do celular e Copiar), com os dados do CRM.
- 18/10/2026: ao formatar, mostra também o DDD do telefone (cidade de referência e UF) e se a Logzz atende essa
  cidade, com "N de M municípios do DDD" (aproximado), igual ao Agendamento do CRM. A tabela vem do CRM
  (`app/ddd.js`, gerada pelo `atualizar.py`); quem decide continua sendo o CEP.
- 24/10/2026: aba Mensagens (Respostas e Objeções do CRM, protegidas por senha), com busca, grupos que abrem e
  fecham e o campo "Nome da cliente" que troca o {nome}. Galeria separada por plataforma e grupo (23/10/2026).
- 03/11/2026: Galeria com "Marcar" em cada imagem e "Enviar marcadas": até 10 imagens de uma vez pelo compartilhar do
  celular (escolha o WhatsApp). "Enviar" e "Copiar" de uma imagem continuam como estavam.
- 03/11/2026: mensagem de fechamento, Estoque indisponível e "Copiar para o CRM".
- 14/11/2026: Estoque indisponível com o "Acompanhamento (quando a falta demora)", igual ao CRM de 12/11: imagem do
  acompanhamento e as mensagens EST-001 (completa), EST-002 (curta) e a resposta a "quando chega?", cada uma com Enviar e
  Copiar. Os textos vêm de Configurações → Agendamento do CRM, no mesmo comando, embaralhados com a senha, e passam pela
  mesma trava de dado pessoal. Só aparecem no celular depois que o Rogerio rodar o comando de exportar.
- 18/11/2026: o "Colar" reconhece o bloco do "Levar para o celular" do CRM e preenche a mensagem de fechamento.
- 26/11/2026: "Deu algum problema na Logzz?", com as 9 situações do CRM e a resposta preenchida.
- 02/12/2026: em "Deu algum problema na Logzz?", as respostas ficam uma por linha (antes saíam da tela do celular), e o
  "Reagendar frustrado" separa "A Logzz não tentou entregar" de "A entrega falhou", sem resposta já marcada, igual ao CRM.
- 11/12/2026: tela gira com o tablet deitado. "Mensagem do agente" na Mensagem de fechamento (leitura do CRM §5.37, sem o
  ViaCEP).
