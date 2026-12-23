# Auditoria da fonte padrão incorporada

Data da análise: 2026-12-23

Foi feita a leitura do array hexadecimal de `code/font/defaultfont.h` e a
interpretação do recurso Pure3D incorporado, sem executar o jogo nem modificar
a fonte.

| Propriedade | Resultado |
|---|---|
| Recurso P3D | `adlibn_20` |
| Fonte TTF de origem indicada pelo build | `code/font/ADLIBN.TTF` |
| Nome do recurso no executável | `adlibn.p3d` |
| Tamanho do P3D incorporado | 12.327 bytes |
| Glifos Unicode encontrados | 145 |

Na lista de 23 caracteres PT-BR verificada, o recurso contém 15 e não contém:

`ã`, `õ`, `À`, `Ã`, `Â`, `Ô`, `Õ`, `Ç`.

O verificador usado foi adicionado em
`tools/test_ptbr_font_glyphs.py`. Para reproduzir a análise:

```bash
python3 tools/test_ptbr_font_glyphs.py code/font/defaultfont.h
```

## O que isso prova — e o que ainda não prova

Prova que a fonte padrão incorporada ao executável é a fonte P3D `adlibn_20`,
gerada a partir de `ADLIBN.TTF`, e que essa fonte não contém os oito glifos
listados acima.

Não prova que `adlibn_20` é a fonte que desenha os rótulos do menu inicial.
O código Scrooby associa cada objeto de texto a um TextStyle; o TextStyle aponta
para um arquivo de fonte por `FontFilename`. Para identificar a fonte do menu
sem suposição, é preciso rastrear o TextStyle efetivamente usado pela página
inicial nos assets do jogo e então testar o arquivo apontado por ele.

Não foram alterados `defaultfont.h`, `ADLIBN.TTF`, os recursos P3D do jogo,
nem a tradução v4.
## Auditoria adicional do TTF de origem

Em 23/12/2026, a tabela `cmap` do arquivo versionado
`code/font/ADLIBN.TTF` foi lida diretamente. O TTF tem 51.248 bytes e
usa uma subtabela Unicode format 4 (plataforma 3, encoding 1). Todos os 24
caracteres da lista PT-BR padrão do projeto estão mapeados no TTF:

`á à ã â é ê í ó ô õ ú ç Á À Ã Â É Ê Í Ó Ô Õ Ú Ç`.

Isso demonstra que os desenhos/caracteres correspondentes existem no TTF de
origem. Portanto, a ausência de oito caracteres no P3D embutido não pode ser
atribuída simplesmente à falta desses caracteres na tabela Unicode do TTF.

O comando de geração em `code/font/buildfont.bat` também passa o arquivo
`exportart/frontend/scrooby/resource/txtbible/srr2.X` à opção `-u` do
`p3dmakefont`. O arquivo `srr2.X` não está versionado na branch auditada, e
a semântica exata da opção `-u` ainda precisa ser confirmada na documentação
ou no código da ferramenta. Assim, é uma hipótese plausível — ainda não
comprovada — que o conjunto de caracteres do P3D gerado tenha sido limitado
pelo conteúdo desse arquivo de entrada ou por outra regra do gerador.

### Próxima verificação técnica

1. Identificar a semântica exata de `p3dmakefont -u`.
2. Obter/gerar uma entrada de caracteres que inclua todos os caracteres usados
   pela tradução PT-BR, sem alterar a fonte TTF.
3. Gerar uma cópia experimental de `defaultfont.h` e validar a tabela de
   glifos e a ordenação exigida por `FindGlyph()`.
4. Manter essa experiência separada da fonte efetiva do menu: o mapeamento
   TextStyle → `.ts` → `Font data` ainda precisa ser resolvido nos assets
   Scrooby da instalação.
## Semântica confirmada de `p3dmakefont -u`

Foi localizada uma cópia pública do código-fonte da ferramenta Pure3D `p3dmakefont`
(repositório `FlexodMR/Simpsons`, diretório `game/libs/pure3d/tools/commandline/p3dmakefont`).
O arquivo `p3dmakefont.sc` define `-u` como `--unicode-list-file`, isto é, um
arquivo com a lista de códigos Unicode a incluir na fonte. `main.cpp` chama
`ReadFromCharFile(..., true)`: cada token separado por espaço, vírgula, tabulação
ou quebra de linha é interpretado como um número hexadecimal e passado a
`tlTypeFace::AddCharacter()`.

Também foi localizado `build/art/frontend/buildtext.bat` no repositório público
`Svxy/The-Simpsons-Hit-and-Run`. Ele mostra que `srr2.X` é montado concatenando
os arquivos `srr2.E`, `srr2.F`, `srr2.G`, `srr2.I`, `srr2.S` e `nullchar.txt`,
após a compilação das planilhas da TextBible. Portanto, `srr2.X` é efetivamente
a lista de codepoints da TextBible usada para decidir quais caracteres serão
incluídos nas fontes Pure3D.

O mesmo arquivo de build usa `srr2.X` para gerar as fontes Scrooby de frontend
(fontes `boulder`, `UNIVER01` e `swz721mi`), não apenas a fonte padrão embutida.
Isso torna a lista Unicode da TextBible uma causa concreta e abrangente a
investigar para os caracteres PT-BR ausentes nas fontes geradas.

### Consequência prática

A correção no processo de geração é acrescentar à lista Unicode os codepoints
necessários à tradução, em hexadecimal, antes de gerar as fontes Pure3D. Os
codepoints que faltam na fonte padrão auditada são:

`00E3 00F5 00C0 00C3 00C2 00D4 00D5 00C7`

Essa descoberta explica a ausência na fonte padrão gerada, mas ainda não
identifica qual dos arquivos de fonte Scrooby efetivamente desenha cada menu
na instalação Android. Não substituir arquivos de fonte até mapear o
TextStyle → `.ts` → `Font data` real do menu.

Referências públicas de código-fonte:
- `https://github.com/FlexodMR/Simpsons/blob/0175e503279bd67fd23c16ac20359dcf75615507/game/libs/pure3d/tools/commandline/p3dmakefont/p3dmakefont.sc`
- `https://github.com/FlexodMR/Simpsons/blob/0175e503279bd67fd23c16ac20359dcf75615507/game/libs/pure3d/tools/commandline/p3dmakefont/main.cpp`
- `https://github.com/FlexodMR/Simpsons/blob/0175e503279bd67fd23c16ac20359dcf75615507/game/libs/pure3d/toollib/src/tlFont.cpp`
- `https://github.com/Svxy/The-Simpsons-Hit-and-Run/blob/0cf35df0a921a803a69d0da4c2aca02aa2543f03/game/build/art/frontend/buildtext.bat`
- `https://github.com/Svxy/The-Simpsons-Hit-and-Run/blob/0cf35df0a921a803a69d0da4c2aca02aa2543f03/game/build/art/frontend/buildfonts.bat`
Foi adicionado ao fork o utilitário `tools/add_ptbr_unicode_to_list.py`.
Ele recebe uma lista `srr2.X`, preserva o original e cria uma cópia com os
codepoints PT-BR que estiverem faltando. Instruções:
`tools/README_add_ptbr_unicode_to_list.md`. O utilitário prepara a entrada
para `p3dmakefont -u`; ele não gera nem instala fontes por conta própria.
