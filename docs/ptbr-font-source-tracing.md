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
