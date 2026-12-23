# Teste de glifos PT-BR em fontes Pure3D

O verificador `tools/test_ptbr_font_glyphs.py` é somente leitura. Ele lê uma fonte
Pure3D `.p3d` ou a fonte incorporada em `code/font/defaultfont.h`, extrai os
códigos Unicode do bloco `TEXTURE_GLYPH_LIST` e informa quais caracteres PT-BR
estão presentes.

## Comando

Na raiz do repositório:

```bash
python3 tools/test_ptbr_font_glyphs.py code/font/defaultfont.h
```

Para examinar todos os arquivos `.p3d` e `defaultfont.h` dentro de uma pasta
extraída do jogo:

```bash
python3 tools/test_ptbr_font_glyphs.py /caminho/para/arquivos_extraidos/
```

O código de saída é `0` quando todos os caracteres solicitados existem,
`1` quando pelo menos um glifo está ausente e `2` quando não foi possível
analisar nenhum arquivo de fonte. Arquivos P3D compactados precisam ser
descompactados com as ferramentas Pure3D antes do teste.

## Evidência já verificada no código-fonte

- `code/font/buildfont.bat` gera `adlibn.p3d` a partir de `ADLIBN.TTF`,
  usando `exportart/frontend/scrooby/resource/txtbible/srr2.X` como lista de
  caracteres.
- `code/font/defaultfont.h` incorpora essa fonte P3D padrão no executável.
- A leitura do bloco de glifos dessa fonte incorporada encontrou 145 códigos.
  Na lista PT-BR usada pelo teste, faltam: `ã`, `õ`, `À`, `Ã`, `Â`,
  `Ô`, `Õ` e `Ç`.
- `libs/scrooby/src/FeLoaders.cpp` exige que cada TextStyle declare um
  `FontFilename`; `FeText.cpp` recupera a fonte pelo recurso associado ao
  TextStyle.
- `libs/pure3d/p3d/texturefont.cpp` configura `0x7f7f` como glifo especial
  de substituição em fontes SRR2.

## Limite importante

A fonte incorporada `adlibn_20` é uma candidata comprovada e já foi medida,
mas isso sozinho não prova que ela é a fonte específica dos itens do menu
inicial. Para fechar essa identificação, é necessário executar o verificador
nos arquivos P3D de fonte apontados pelos TextStyles da página inicial extraídos
dos assets do jogo. O código não modifica fontes nem recursos do jogo.
