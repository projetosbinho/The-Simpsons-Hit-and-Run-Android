# Revisão editorial PT-BR — menus, opções e controles (lote 01)

Escopo: primeira triagem editorial do grupo `menus_opcoes_e_controles` do catálogo Android.

**Importante:** este documento contém propostas de tradução, não aprova entradas para aplicação no P3D. Nenhum hash foi marcado como aprovado. Termos dependentes de contexto permanecem pendentes.

## Propostas de alta confiança

| Hash | Original | Proposta PT-BR | Observação |
|---|---|---|---|
| `0x00009659` | Bonus Mission | Missão bônus | Corrige a codificação e mantém o sentido. |
| `0x0000D6CA` | BRAKE / REVERSE | FREIO / RÉ | Tradução atual adequada. |
| `0x00008EDE` | Press START button | Pressione START | Não substituir START por ENTER; é o nome do botão do controle. |
| `0x00033A34` | ACTION / GET OUT | AÇÃO / SAIR | Tradução atual adequada após correção dos caracteres. |
| `0x0004681E` | SETTINGS | CONFIGURAÇÕES | Forma plural mais natural para seção de opções. |
| `0x0006703D` | BACK | VOLTAR | Tradução atual adequada. |
| `0x00074BEA` | Press START to Continue | Pressione START para continuar | Preserva o nome do botão. |
| `0x00087698` | QUIT TO MAIN MENU | SAIR PARA O MENU PRINCIPAL | Tradução atual adequada. |
| `0x000985D3` | BRAKE | FREIO | Tradução atual adequada. |
| `0x000A0183` | Quit | Sair | Tradução atual adequada. |
| `0x000AAE6C` | ACCELERATE | ACELERAR | Tradução atual adequada. |
| `0x000B08DB` | (UP) ACCELERATE | (CIMA) ACELERAR | Evita abreviação pouco clara; confirmar padrão visual dos demais comandos. |
| `0x000B4686` | Retry Mission? | Tentar a missão novamente? | Formulação natural em PT-BR. |
| `0x000B7A0F` | Story Missions | Missões da história | Mais fiel que “Missões Principais”, salvo se o menu usar essa categoria como nome oficial. |
| `0x000C7787` | Loading new mission. Please wait. | Carregando nova missão. Aguarde. | Mensagem de carregamento concisa. |
| `0x000D883F` | Vehicle Controls | CONTROLES DE VEÍCULOS | Tradução atual adequada. |
| `0x0010833C` | Start Mission | Iniciar missão | Tradução atual adequada. |
| `0x001102AA` | New bonus game track unlocked! | Nova pista do jogo bônus desbloqueada! | Corrige a ordem e a concordância da frase atual. |
| `0x00110650` | Configure Controllers | Configurar controles | Forma natural para o item de menu. |
| `0x00122396` | OPTIONS | OPÇÕES | Tradução atual adequada. |

## Pendentes de contexto — não aprovar ainda

| Hash | Original | Motivo |
|---|---|---|
| `0x0000429C` | Use Mouselook Mode | “Mouselook” é um modo de câmera/visão controlado pelo mouse; “zoom do mouse” parece impreciso. Confirmar a função no port Android. |
| `0x00017314` | Wheel Sensitivity | Pode significar sensibilidade da direção/volante ou da roda do mouse. Não escolher sem identificar a tela e o controle associado. |
| `0x0003ED85` | Mouselook Cam | Nome de câmera/modo; proposta provisória “Câmera com visão pelo mouse”, pendente de contexto. |
| `0x000458AB` | LOOK LEFT | Pode ser comando de olhar ou de virar o personagem/veículo. |
| `0x000531FC` | LOOK RIGHT | Mesmo contexto de LOOK LEFT. |
| `0x00059E43` | Configure Controller for: | A frase depende do texto que vem depois e do gênero/nome do dispositivo. |
| `0x0008753B` | TOGGLE FIRST PERSON VIEW | Proposta “ALTERNAR VISÃO EM PRIMEIRA PESSOA”; confirmar se é comando de câmera ou opção de menu. |
| `0x0009B809` | LOOK BACK | A tradução atual “OLHAR ABAIXO” está incorreta; proposta “OLHAR PARA TRÁS”, sujeita à confirmação do contexto do comando. |
| `0x000CC790` | MOVE UP | Pode ser “MOVER PARA CIMA” ou “AVANÇAR”, conforme o controle mapeado. |
| `0x000FAF0E` | Conversation Cam | “Câmera de diálogo” ou “Câmera de conversa”; requer contexto visual. |

## Regras aplicadas

- Preservar `START`, `L3`, `R3` e nomes de botões exatamente quando forem identificadores de controle.
- Não converter automaticamente `START` em `ENTER`.
- Não aprovar traduções que dependam de contexto de câmera, direção, mouse ou veículo.
- Não alterar arquivos P3D nem o APK nesta etapa.
- Esta revisão é um documento de trabalho separado; o catálogo original permanece intacto.
