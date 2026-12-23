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
