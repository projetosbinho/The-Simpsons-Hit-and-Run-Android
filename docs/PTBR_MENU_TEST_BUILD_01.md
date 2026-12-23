# PT-BR menu smoke test — build 01

Status: arquivo P3D de teste gerado localmente e validado estruturalmente. Ainda não foi executado no dispositivo Android.

## Arquivo

- Entrada: `srr2android.p3d` da Biblioteca do projeto.
- Saída local: `srr2android_menu_ptbr_test_v2.p3d`.
- Tamanho: 653.588 bytes.
- SHA-256: `8216a9a6061b7e80d668942830abea29769f23fad51ac45b74b9f7ba3bb146fa`.
- Alterações: 39 strings no chunk `E` (inglês).
- Chunks `F`, `G`, `I` e `S`: preservados byte a byte.

O arquivo é um teste visual parcial: ele substitui algumas strings do chunk inglês por PT-BR para permitir verificar renderização, acentos, espaçamento e layout sem depender ainda da ativação do idioma `P`. O restante do jogo continuará em inglês. Não é uma tradução completa nem um APK.

## Strings incluídas

| Hash | Inglês | PT-BR de teste |
|---|---|---|
| `0x0000140E` | On | Ativado |
| `0x00007050` | PAUSE MENU | MENU DE PAUSA |
| `0x00008EDE` | Press START button | Pressione o botão START |
| `0x00009659` | Bonus Mission | Missão bônus |
| `0x0000D6CA` | BRAKE / REVERSE | FREIO / RÉ |
| `0x0001136E` | SURROUND SOUND | SOM SURROUND |
| `0x00017AD8` | Camera | Câmera |
| `0x00028B9D` | ACCELERATION | ACELERAÇÃO |
| `0x0002992A` | Select Language | Selecionar idioma |
| `0x00033A34` | ACTION / GET OUT | AÇÃO / SAIR |
| `0x0003C9D3` | Multiplayer | Multijogador |
| `0x00043599` | Buy | Comprar |
| `0x000439AB` | SELECT TRACK AND NUMBER OF LAPS | SELECIONE A PISTA E O NÚMERO DE VOLTAS |
| `0x0004681E` | SETTINGS | CONFIGURAÇÕES |
| `0x000501C6` | Off | Desativado |
| `0x000557A3` | Cancel | Cancelar |
| `0x0006703D` | BACK | VOLTAR |
| `0x00069566` | Character Controls | CONTROLES DO PERSONAGEM |
| `0x00074BEA` | Press START to Continue | Pressione START para continuar |
| `0x00087698` | QUIT TO MAIN MENU | SAIR PARA O MENU PRINCIPAL |
| `0x00088DF2` | PRESS START | PRESSIONE START |
| `0x000985D3` | BRAKE | FREIO |
| `0x000A0183` | Quit | Sair |
| `0x000AAE6C` | ACCELERATE | ACELERAR |
| `0x000B4686` | Retry Mission? | Tentar a missão novamente? |
| `0x000B7A0F` | Story Missions | Missões da história |
| `0x000C7787` | Loading new mission. Please wait. | Carregando nova missão. Aguarde. |
| `0x000FB21B` | LOAD GAME | CARREGAR JOGO |
| `0x0010833C` | Start Mission | Iniciar missão |
| `0x00110650` | Configure Controllers | Configurar controles |
| `0x00122396` | OPTIONS | OPÇÕES |
| `0x00127061` | OPTIONS | OPÇÕES |
| `0x00150EF1` | PRESS START | PRESSIONE START |
| `0x0020C5B9` | CONTINUE | CONTINUAR |
| `0x0023A9D6` | NEW GAME | NOVO JOGO |
| `0x00280048` | Back | Voltar |
| `0x002C7552` | Continue | Continuar |
| `0x002CC916` | QUIT GAME | SAIR DO JOGO |
| `0x002D6961` | Continue Without Saving | Continuar sem salvar |

## Validação feita

- Cabeçalho P3D e tamanho total conferidos.
- Estrutura TextBible reaberta após a gravação.
- Todos os 39 hashes foram encontrados e conferidos no chunk `E`.
- Os outros quatro chunks de idioma foram preservados sem alterações.
- O arquivo original não foi sobrescrito.
- O catálogo mestre e os CSVs de revisão não foram alterados.

## Fora deste teste

Permanecem fora do arquivo os comandos de câmera/direção e termos ambíguos, por exemplo `Mouselook`, `Wheel Sensitivity`, `LOOK LEFT/RIGHT`, `MOVE UP` e `TOGGLE FIRST PERSON VIEW`. Também ficam fora as strings longas de missões, diálogos e mensagens de salvamento.

## Próxima validação

Testar este P3D em uma cópia de segurança do conjunto de recursos do jogo e conferir:
1. se os acentos aparecem corretamente (sem quadrados);
2. se os textos cabem nos botões e painéis;
3. se os rótulos START continuam coerentes com o controle;
4. se menus e opções continuam navegáveis.

Não instalar sobre os recursos originais sem manter uma cópia de segurança. Este arquivo não foi testado no Galaxy A22.
