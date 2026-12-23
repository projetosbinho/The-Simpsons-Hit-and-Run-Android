# Gerar uma lista Unicode PT-BR para fontes Pure3D

O `p3dmakefont -u` aceita um arquivo de codepoints hexadecimais separados por
espaços, vírgulas ou quebras de linha. O script
`add_ptbr_unicode_to_list.py` cria uma cópia da lista original e acrescenta
somente os codepoints PT-BR que ainda não estiverem nela.

## Uso

```bash
python3 tools/add_ptbr_unicode_to_list.py srr2.X --output srr2.ptbr.X
```

O arquivo `srr2.X` original não é alterado. O arquivo de saída pode ser usado
no lugar dele ao executar `p3dmakefont -u`, para gerar uma fonte experimental.

## Codepoints padrão

O script acrescenta, se ausentes, os caracteres:

`á à ã â é ê í ó ô õ ú ç Á À Ã Â É Ê Í Ó Ô Õ Ú Ç`

Os valores hexadecimais são escritos um por linha. O parser da ferramenta
Pure3D insere os glifos em ordem por código, portanto a ordem do arquivo de
entrada não precisa ser ordenada.

## Cuidados

- Use uma cópia da lista original e preserve os arquivos de origem.
- Não substitua fontes do jogo antes de identificar qual fonte cada TextStyle
  do menu realmente carrega.
- O script altera somente a lista Unicode; não gera P3D, não modifica TTF e
  não modifica o APK.
- Depois de gerar a fonte, execute `tools/test_ptbr_font_glyphs.py` no P3D
  resultante para confirmar a presença dos glifos.
