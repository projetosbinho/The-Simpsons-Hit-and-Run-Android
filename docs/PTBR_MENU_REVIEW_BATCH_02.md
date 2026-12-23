# Revisão editorial PT-BR — menus, opções e controles (lote 02)

Escopo: resolver termos pendentes do lote 01 usando a documentação de controles do próprio port Android.

**Este documento registra decisões editoriais e evidências. Não altera o catálogo CSV, não marca hashes como aprovados e não modifica arquivos P3D ou APK.**

## Decisões confirmadas pela documentação de controles

| Hash | Original | Proposta PT-BR | Evidência / justificativa |
|---|---|---|---|
| `0x0009B809` | LOOK BACK | OLHAR PARA TRÁS | O guia `CONTROLLER_CONTROLS.md`, seção “In Vehicle”, descreve “Look back” como puxar o analógico direito para trás. A tradução anterior “OLHAR ABAIXO” está errada. |
| — | Look up (referência contextual) | OLHAR PARA CIMA | O mesmo guia, seção “On Foot”, associa “Look up” ao botão R2. Serve como padrão terminológico para comandos de câmera. |

## Pendências mantidas — evidência insuficiente

| Hash | Original | Estado | Próxima evidência necessária |
|---|---|---|---|
| `0x0000429C` | Use Mouselook Mode | PENDENTE | Identificar a tela e a função real de Mouselook no port Android. |
| `0x00017314` | Wheel Sensitivity | PENDENTE | Verificar se “wheel” se refere ao volante/direção ou à roda do mouse. |
| `0x0003ED85` | Mouselook Cam | PENDENTE | Confirmar se é modo de câmera controlado por mouse ou outro recurso. |
| `0x000458AB` | LOOK LEFT | PENDENTE | Confirmar se o comando gira o personagem/veículo ou apenas direciona a câmera. |
| `0x000531FC` | LOOK RIGHT | PENDENTE | Mesmo contexto de LOOK LEFT. |
| `0x00059E43` | Configure Controller for: | PENDENTE | Verificar a composição visual com o texto seguinte. |
| `0x0008753B` | TOGGLE FIRST PERSON VIEW | PENDENTE | Confirmar se é ação de controle ou opção de configuração. |
| `0x000CC790` | MOVE UP | PENDENTE | Identificar o contexto e o eixo de movimento. |
| `0x000FAF0E` | Conversation Cam | PENDENTE | Confirmar o comportamento da câmera durante conversas/cenas. |

## Fontes consultadas

- `CONTROLLER_CONTROLS.md` na branch `feature/pt-br-language`: seções “On Foot” e “In Vehicle”.
- `docs/PTBR_MENU_REVIEW_BATCH_01.md`: lista inicial de propostas e pendências.

## Regras preservadas

- Não substituir identificadores de botões como START, L1, L2, R2 ou Select por nomes de teclado.
- Não inferir o significado de termos técnicos apenas pela tradução literal.
- Manter pendentes as entradas sem contexto funcional suficiente.
- Não alterar os catálogos de referência/revisão nem os recursos do jogo nesta etapa.
