# PT-BR menu smoke test — build 01

Status: **P3D v2 structurally audited; not yet tested in the Android game.**

## Audited files

- Original: `srr2android.p3d`
  - Size: 653,434 bytes
  - SHA-256: `5e83b1b4509cdad1685a87b5f2e128e01d6135b62ff7b44775f01536bd99507d`
- Downloaded test asset: `srr2android_menu_ptbr_test_v2.p3d`
  - Size: 653,588 bytes
  - SHA-256: `8216a9a6061b7e80d668942830abea29769f23fad51ac45b74b9f7ba3bb146fa`
- Approval list: `srr2android_menu_ptbr_test_aprovadas.csv`
  - 39 rows marked `approved=true`.

## Structural audit of v2

The original and v2 both parse as P3D TextBible assets. Both contain the same five language chunks (E, F, G, I, S), each with 1,705 entries. All hash keys, language IDs, and resource names match.

Exactly 39 text entries differ, all in the English (E) chunk. Every difference matches one approved CSV row exactly. The French (F), German (G), Italian (I), and Spanish (S) language chunks are byte-identical to the original.

The rebuilt file's P3D header size, root chunk size, language chunk boundaries, UTF-16 buffers, hash arrays, and offsets passed the parser's consistency checks. The original file was not modified.

## Translation changes

The 39 approved strings are:
- `0x0000140E` On → Ativado
- `0x00007050` PAUSE MENU → MENU DE PAUSA
- `0x00008EDE` Press START button → Pressione o botão START
- `0x00009659` Bonus Mission → Missão bônus
- `0x0000D6CA` BRAKE / REVERSE → FREIO / RÉ
- `0x0001136E` SURROUND SOUND → SOM SURROUND
- `0x00017AD8` Camera → Câmera
- `0x00028B9D` ACCELERATION → ACELERAÇÃO
- `0x0002992A` Select Language → Selecionar idioma
- `0x00033A34` ACTION / GET OUT → AÇÃO / SAIR
- `0x0003C9D3` Multiplayer → Multijogador
- `0x00043599` Buy → Comprar
- `0x000439AB` SELECT TRACK AND NUMBER OF LAPS → SELECIONE A PISTA E O NÚMERO DE VOLTAS
- `0x0004681E` SETTINGS → CONFIGURAÇÕES
- `0x000501C6` Off → Desativado
- `0x000557A3` Cancel → Cancelar
- `0x0006703D` BACK → VOLTAR
- `0x00069566` Character Controls → CONTROLES DO PERSONAGEM
- `0x00074BEA` Press START to Continue → Pressione START para continuar
- `0x00087698` QUIT TO MAIN MENU → SAIR PARA O MENU PRINCIPAL
- `0x00088DF2` PRESS START → PRESSIONE START
- `0x000985D3` BRAKE → FREIO
- `0x000A0183` Quit → Sair
- `0x000AAE6C` ACCELERATE → ACELERAR
- `0x000B4686` Retry Mission? → Tentar a missão novamente?
- `0x000B7A0F` Story Missions → Missões da história
- `0x000C7787` Loading new mission. Please wait. → Carregando nova missão. Aguarde.
- `0x000FB21B` LOAD GAME → CARREGAR JOGO
- `0x0010833C` Start Mission → Iniciar missão
- `0x00110650` Configure Controllers → Configurar controles
- `0x00122396` OPTIONS → OPÇÕES
- `0x00127061` OPTIONS → OPÇÕES
- `0x00150EF1` PRESS START → PRESSIONE START
- `0x0020C5B9` CONTINUE → CONTINUAR
- `0x0023A9D6` NEW GAME → NOVO JOGO
- `0x00280048` Back → Voltar
- `0x002C7552` Continue → Continuar
- `0x002CC916` QUIT GAME → SAIR DO JOGO
- `0x002D6961` Continue Without Saving → Continuar sem salvar

## Scope and limitations

This audit proves structural consistency and exact agreement with the approved CSV; it does not prove that every translation is contextually ideal, that all menu screens are translated, or that the game renders the asset correctly.

No test on the Samsung Galaxy A22 has been confirmed. Do not overwrite the installed game's original resource. Next validation should use a backup-based test and visually check menu rendering, accented characters, truncation, and navigation.
