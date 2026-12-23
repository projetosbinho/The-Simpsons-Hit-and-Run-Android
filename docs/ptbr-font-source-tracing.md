# Rastreamento da fonte efetiva do menu (PT-BR)

## Objetivo

Identificar, sem suposições, qual recurso de fonte desenha cada texto do menu inicial e verificar nele a cobertura dos caracteres portugueses antes de gerar um APK de teste.

## Cadeia de referência confirmada no código

O código Scrooby estabelece a seguinte cadeia:

1. Um objeto de texto `MULTITEXT` contém `textStyleName`; `FeProjectChunkHandler::LoadTextChunk()` lê esse nome e chama `FeText::SetTextStyle()`.
2. A página registra recursos de estilo de texto. No formato P3D, `LoadPageChunk()` lê cada chunk `RESOURCETEXTSTYLE`: alias, nome do arquivo e nome de inventário; registra o alias no `FeResourceManager`.
3. No formato XML, `FeProjectLoader::ParsePageResources()` lê `TextStyles` e registra os pares alias/arquivo.
4. O arquivo de estilo `.ts` é XML. `FeProjectFileHandler::LoadTextStyle()` lê o elemento `Font`: atributo `name` (nome lógico) e atributo `data` (arquivo de fonte). O atributo `data` é obrigatório.
5. `FeText::ReCalculateAlignment()` resolve o recurso de fonte usando o TextStyle associado ao objeto de texto.

Arquivos-fonte que comprovam esses passos:

- `libs/scrooby/src/FeChunkHandler.cpp`: `LoadPageChunk()` e `LoadTextChunk()`.
- `libs/scrooby/src/FeProjectLoader.cpp`: `ParsePageResources()`.
- `libs/scrooby/src/FeLoaders.cpp`: `LoadTextStyle()`, `LoadPage()` e leitura dos arquivos `.ts`.
- `libs/scrooby/src/FeText.cpp`: resolução do recurso de fonte a partir do TextStyle.

## O que já foi verificado

- A fonte padrão embutida em `code/font/defaultfont.h` é um P3D `TEXTURE_FONT` chamado `adlibn_20`, gerado a partir de `ADLIBN.TTF`.
- A auditoria binária encontrou 145 glifos únicos. Na lista PT-BR examinada, faltam `ã`, `õ`, `À`, `Ã`, `Â`, `Ô`, `Õ` e `Ç`.
- Isso prova que a fonte padrão embutida não cobre toda a lista examinada. Não prova que o menu inicial usa essa fonte.
- Os recursos de frontend do jogo não estão versionados na árvore atual do fork; portanto, não foi possível resolver os aliases reais do menu nem os arquivos `.ts`/fontes correspondentes.

## Dados necessários para concluir a identificação

É necessário analisar os recursos Scrooby reais da instalação Android, em particular o conteúdo de:

`art/frontend/scrooby/`

Precisamos dos arquivos de projeto/tela/página e dos arquivos de estilo e fonte referenciados por eles. Não é necessário enviar novamente o APK inteiro se for possível exportar essa pasta de recursos. Se a instalação só permitir extrair um subconjunto, priorizar os recursos de projeto, telas, páginas, arquivos `.ts` e fontes P3D/TTF referenciadas pelo frontend.

## Plano para o APK de teste

1. Inventariar os recursos Scrooby extraídos e identificar a página da tela inicial.
2. Mapear os textos do menu inicial para seus aliases de TextStyle.
3. Resolver cada alias para o arquivo `.ts` e seu atributo `Font data`.
4. Executar `tools/test_ptbr_font_glyphs.py` sobre cada fonte P3D efetivamente referenciada.
5. Só então preparar uma variante de teste que inclua a fonte corrigida e gerar o APK Android debug pelas GitHub Actions existentes.
6. Instalar e validar visualmente os acentos no menu, sem substituir a tradução `srr2.p3d` v4 nem alterar recursos não relacionados.

## Segurança e preservação

- Não executar instaladores de terceiros.
- Não copiar assets proprietários para o repositório público.
- Versionar somente ferramentas, documentação, hashes e resultados técnicos não proprietários.
- Não modificar fontes do jogo até comprovar a cadeia de referência e preservar os glifos existentes.


## Arquivos de frontend prioritários identificados

A documentação comunitária sobre edição de fontes do menu principal aponta os seguintes arquivos dentro de `art/frontend/scrooby/`:

- `backend.p3d`
- `frontend.p3d`
- `bootup.p3d`
- `ingame.p3d`
- `language.p3d`
- `minigame.p3d`

Para a identificação sem lacunas, também precisamos da subpasta `art/frontend/scrooby/resource/`, especialmente `resource/pure3d/` e os recursos associados a estilos/fontes. O arquivo `frontend.p3d` é prioridade para o menu principal; os demais permitem confirmar fontes compartilhadas e telas carregadas em outros contextos.

A instalação Android do port usa os assets originais do jogo copiados para a pasta de dados. A documentação de instalação alerta que os assets da versão filtrada do código não são compatíveis com a release oficial. Portanto, a análise deve usar os arquivos da instalação real do usuário, não assets extraídos de uma versão de código diferente.

Referências públicas consultadas:
- Fórum Donut Team, tópico “Custom Fonts”: identifica os seis arquivos Scrooby acima como arquivos de frontend relevantes para fontes do jogo.
- Documentação de instalação do port Android: informa que os assets originais de PC devem ser copiados para a pasta de dados do app e alerta contra usar assets de uma versão filtrada/incompatível.
## Lista Unicode compartilhada pelo pipeline de fontes

A investigação do pipeline original confirmou que `p3dmakefont -u` recebe
`srr2.X`, uma lista de codepoints hexadecimais produzida pelo build da
TextBible. O script original `buildtext.bat` compila `srr2.xls` e concatena
`srr2.E`, `srr2.F`, `srr2.G`, `srr2.I`, `srr2.S` e `nullchar.txt` em
`srr2.X`. O `buildfonts.bat` usa essa mesma lista para criar as fontes
Scrooby padrão:

| Arquivo gerado | Nome interno da fonte | TTF de origem |
|---|---|---|
| `font0_16.p3d` | `boulder_16` | `boulder.ttf` |
| `font0_24.p3d` | `boulder_24` | `boulder.ttf` |
| `font1_14.p3d` | `Tt2001m__14` | `UNIVER01.TTF` |
| `font2_12.p3d` | `swz721mi_12` | `swz721mi.ttf` |
| `font3_12.p3d` | `swz721n_10` | `Tt2001m_.ttf` |

Esses nomes e caminhos vêm dos scripts públicos de build do jogo. Eles
identificam os arquivos de fonte que devem ser inspecionados nos assets
reais; ainda não determinam qual nome interno está associado aos rótulos
da página inicial. A associação final continua dependendo do TextStyle
da página e do arquivo `.ts` referenciado.

O utilitário `tools/add_ptbr_unicode_to_list.py` prepara uma cópia da lista
`srr2.X` com os codepoints PT-BR ausentes, sem sobrescrever a lista original.
Isso permite reconstruir experimentalmente todas as fontes geradas pelo
pipeline com o mesmo conjunto de caracteres.

Referências públicas:
- `https://github.com/Svxy/The-Simpsons-Hit-and-Run/blob/0cf35df0a921a803a69d0da4c2aca02aa2543f03/game/build/art/frontend/buildtext.bat`
- `https://github.com/Svxy/The-Simpsons-Hit-and-Run/blob/0cf35df0a921a803a69d0da4c2aca02aa2543f03/game/build/art/frontend/buildfonts.bat`
- `https://github.com/Svxy/The-Simpsons-Hit-and-Run/blob/0cf35df0a921a803a69d0da4c2aca02aa2543f03/game/build/art/frontend/pc/fonts.bat`
