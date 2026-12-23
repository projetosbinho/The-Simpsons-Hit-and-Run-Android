# Revisão editorial PT-BR — menus, opções e controles (lote 03)

Escopo: padronização de rótulos e comandos de movimento/câmera encontrados no catálogo organizado, com apoio da documentação de controles externos do port.

**Este lote é editorial e consultivo. Não altera o CSV, não marca entradas como aprovadas e não modifica arquivos P3D ou APK.**

## Propostas para revisão

| Hash | Original | Texto de referência atual | Proposta PT-BR | Estado / observação |
|---|---|---|---|---|
| `0x00118F84` | CHARACTER CONTROLS | CONTROLE DOS PERSONAGENS | CONTROLES DO PERSONAGEM | Proposta de padronização do título de seção. Confirmar se o menu se refere aos comandos do personagem controlado pelo jogador. |
| `0x000D883F` | Vehicle Controls | CONTROLES DE VEÍCULOS | CONTROLES DO VEÍCULO | Forma mais direta para a seção de comandos durante a condução. Manter pendente até conferir a tela. |
| `0x000458AB` | LOOK LEFT | VIRAR PARA ESQUERDA | OLHAR PARA A ESQUERDA | O guia do controle externo descreve o analógico direito como controle da câmera; “virar” pode sugerir direção/movimento do personagem. Pendente de confirmação visual. |
| `0x0004D314` | MOVE RIGHT | MOVER P/DIREITA | MOVER PARA A DIREITA | Expande a abreviação para uma forma clara. Confirmar se é comando de menu, personagem ou câmera. |
| `0x00118479` | Use Force Feedback | Usa Force Feedback | Usar Force Feedback | O original é uma instrução/opção verbal; “Usar” é o infinitivo mais natural em rótulo de configuração. Confirmar se o controle é checkbox ou ação. |
| `0x0016CEF9` | (UP / DOWN) LOOK UP / BACK | (ACIMA / BAIXO) OLHA ACIMA / ABAIXO | (CIMA / BAIXO) OLHAR PARA CIMA / OLHAR PARA TRÁS | A referência “OLHA ... ABAIXO” não corresponde ao inglês. O guia documenta “Look up” como olhar para cima e “Look back” como olhar para trás. Confirmar se a linha descreve instrução de botões. |

## Evidência funcional usada

O arquivo `CONTROLLER_CONTROLS.md` descreve:
- A pé: o analógico direito move a câmera; “Look up” é acionado por R2.
- Em veículo: o analógico direito move a câmera; puxá-lo para trás executa “Look back”.

Isso sustenta a distinção entre **olhar/câmera** e **virar/direção**, mas não resolve por si só o contexto de cada string isolada.

## Decisões de qualidade

- Evitar abreviações como `P/` em textos de interface quando houver espaço para a forma completa.
- Usar “olhar” para comandos de câmera/visão e reservar “virar” para mudança de direção quando o contexto confirmar.
- Preservar identificadores de botões e direções físicas.
- Manter todas as propostas acima como PENDENTES até validação na tela do jogo.
- Não alterar catálogos, recursos do jogo ou APK nesta etapa.

## Fontes do repositório

- `CONTROLLER_CONTROLS.md`, seções “On Foot” e “In Vehicle”.
- `docs/PTBR_MENU_REVIEW_BATCH_01.md` e `docs/PTBR_MENU_REVIEW_BATCH_02.md`.
- Catálogo de referência persistente `srr2android_ptbr_catalogo_organizado.csv`, consultado para os hashes e textos listados.
