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
