# TextBible e interface de idiomas — análise do runtime

## Escopo
Análise estática da branch `feature/pt-br-language` do fork Android. Esta nota descreve o código disponível; não inclui os recursos proprietários do jogo nem afirma teste dentro do APK.

## Como o runtime acessa textos
- `CGuiTextBible::GetLocalizedText(stringID)` delega a busca de uma chave para o Scrooby TextBible.
- `FeTextBible` resolve strings por chave simbólica/hash e devolve Unicode; quando não encontra uma entrada, o código retorna `ERROR : NO TRANSLATION`.
- `FeTextBible.cpp` identifica o cabeçalho dos arquivos TextBible como `XLAT` e mantém um índice de idioma ativo.
- `FeTextBible::SetLanguage(char)` procura a letra do idioma na tabela de IDs carregada pelo loader. Portanto, PT-BR precisa de um identificador aceito pelo loader e de uma tabela TextBible realmente presente/carregável; só adicionar `Language::PORTUGUESE` ou um item ao menu não cria traduções.

## Menu seletor
- `guiscreenlanguage.cpp` solicita os textos Scrooby `Language0`, `Language1` etc. dentro do grupo `Language/Menu`.
- O seletor é criado a partir de `NUM_SRR2_LANGUAGES`, derivado de `SRR2_LANGUAGE[]` em `guitextbible.h`.
- Consequência: adicionar o quinto idioma ao array de código requer que o recurso Scrooby correspondente contenha também o quinto item de menu. O código-fonte não traz esse recurso proprietário para editá-lo aqui.

## Legendas de falas vs. textos de interface
- Os arquivos de áudio por idioma documentados em `INSTALLATION.md` são RCF distintos (por exemplo, inglês `dialog.rcf`, espanhol `dialogs.rcf`, francês `dialogf.rcf`, alemão `dialogg.rcf`).
- Os caminhos de código consultados tratam IDs de fala e recursos de áudio; a implementação do TextBible trata strings da interface. São sistemas diferentes.
- A busca estática nos caminhos de código disponíveis não encontrou um pipeline óbvio de legendas sincronizadas para falas. Isso não prova que o APK não tenha legendas ou algum recurso em assets; é necessário verificar a build/assets do jogo e observar a execução.

## Atualização da implementação no fork (23/12/2026)

Foram adicionadas três alterações de código na branch de tradução:

- `libs/scrooby/inc/Enums.h`: novo `XL_PORTUGUESE = 10`, `XL_LAST_LANGUAGE = 11` e ID TextBible `'P'`.
- `code/presentation/gui/guitextbible.h`: declaração de `SetCurrentTextLanguage()`.
- `code/presentation/gui/guitextbible.cpp`: `SetCurrentTextLanguage()` altera somente a localização Scrooby; `SetCurrentLanguage()` mantém o comportamento anterior e continua encaminhando o idioma ao sistema de diálogo.

Essas mudanças preparam a separação entre texto e áudio, mas ainda não ativam português na inicialização nem adicionam traduções aos recursos. O método novo ainda não tem um chamador no fluxo normal de inicialização.

## Requisito crítico do loader descoberto na revisão

`FeTextBibleLoader::LoadObject()` copia a lista de idiomas do cabeçalho para `FeTextBible::m_languageIDs`. Quando `SetOnlyLoadCurrentLanguage(true)` está ativo, `LoadLanguage()` só mantém o chunk cuja letra coincide com `FeTextBible::GetCurrentLanguageID()`; depois, `LoadObject()` pressupõe que o chunk do índice global atual existe e faz assert se estiver ausente.

O índice `FeTextBible::m_index` é estático e compartilhado entre TextBibles. A otimização atual pressupõe que a ordem/índice de idiomas seja compatível entre os TextBibles carregados. Além disso, `FeTextBible::SetLanguage(char)` só muda o índice se encontrar a letra. Por isso, não é seguro simplesmente definir o índice para 10 antes de carregar o primeiro TextBible: a lista real de idiomas do asset pode ter menos entradas ou outra ordem.

Para habilitar PT-BR com segurança, a próxima implementação precisa:
1. Conhecer o idioma textual desejado antes do primeiro chunk TextBible ser carregado.
2. Resolver a posição de `P` na lista de idiomas de cada TextBible, validando se o chunk existe.
3. Ter fallback explícito para inglês quando `P` ainda não existir, sem indexar fora do vetor nem disparar assert.
4. Confirmar que todos os TextBibles relevantes incluem `P` e mantêm uma ordem compatível, ou corrigir a dependência do índice global.
5. Manter a seleção de áudio em inglês, sem chamar `SetDialogueLanguage(XL_PORTUGUESE)`.

Não foi alterado o loader nesta etapa porque os assets TextBible reais não estão disponíveis no fork para confirmar a ordem dos chunks e validar o fallback. Uma alteração especulativa poderia quebrar o carregamento inicial.

## Implicações para PT-BR
1. Criar ferramentas próprias para inspecionar/extrair e aplicar patch a uma TextBible fornecida localmente pelo usuário, sem publicar o arquivo original.
2. Identificar no asset real a tabela de idioma e a estrutura das entradas antes de escrever um modificador/injetor.
3. Fazer uma primeira prova com algumas strings simples de menu e conferir encoding, fontes/acentos, limites de tamanho e fallback.
4. Só depois conectar um idioma novo ao seletor, garantindo que as entradas originais permaneçam iguais.
5. Investigar separadamente se há texto sincronizado com falas; não chamar a tradução de menus/objetivos de “legendas de diálogo” sem confirmar.

## Limitações atuais
- Os arquivos P3D/TextBible e RCF proprietários não estão no repositório.
- Não foi feita extração do APK nem teste visual da TextBible alterada.
- Não existe ainda implementação PT-BR no runtime, patch de recursos, catálogo completo de strings ou build traduzida.


## Inventário automático dos recursos locais

Os recursos-base já fornecidos anteriormente foram localizados na Biblioteca de arquivos desta conversa, incluindo:
- `srr2.p3d` e cópias numeradas;
- `srr2android.p3d`;
- `srr2pc.p3d`;
- `srr2android_menu_ptbr_test.p3d`;
- `scripts.rcf`.

Eles não estão versionados no fork, e não devem ser adicionados ao Git por conterem dados proprietários do jogo. Para evitar novas solicitações repetidas, foi adicionada a ferramenta `tools/find_game_resources.py`. Ela faz uma busca recursiva, somente leitura, por recursos P3D/RCF e fontes, lista tamanho e caminho e pode gerar inventário JSON com SHA-256.

Uso no checkout do projeto:
```bash
python3 tools/find_game_resources.py --root "/caminho/para/a/pasta/do/jogo" --hash --json game-resources.json
```

Também aceita múltiplas pastas com `--root` repetido ou a variável de ambiente `SIMPSONS_GAME_ROOT`. A ferramenta não acessa diretamente a Biblioteca privada do ChatGPT: os recursos já localizados nela precisam estar disponíveis em uma pasta local de trabalho para que o script os catalogue. O script não modifica, copia nem publica os assets.


## Comparação dos TextBible P3D já existentes na Biblioteca (23/12/2026)

Os arquivos foram materializados diretamente da Biblioteca de arquivos já existente; nenhum reenvio foi solicitado. A comparação SHA-256 revelou grupos de cópias idênticas:

| Arquivos | Tamanho | SHA-256 (prefixo) | Resultado |
|---|---:|---|---|
| `srr2.p3d`, `srr2android.p3d`, `srr2(3).p3d`, `srr2(5).p3d` | 653.434 bytes | `5e83b1b4509cdad1...` | Idênticos byte a byte |
| `srr2pc.p3d`, `srr2(2).p3d`, `srr2(4).p3d` | 779.672 bytes | `20921a5735f4f4fa...` | Idênticos byte a byte |
| `srr2(1).p3d` | 649.768 bytes | `5535117a02f3f2ca...` | Variante distinta |
| `srr2android_menu_ptbr_test.p3d` | 653.434 bytes | `5799b7a7491376b0...` | Variante de teste |

O arquivo Android principal e o arquivo de teste têm o mesmo tamanho. A comparação byte a byte encontrou 34 bytes diferentes, agrupados em seis strings UTF-16LE alteradas:

| Offset no arquivo | Original | Conteúdo no arquivo de teste |
|---:|---|---|
| `0x00A21A` | `LOAD GAME` | `CARREGAR` |
| `0x00AFEA` | `OPTIONS` | `OPÇÕES` |
| `0x00B1B2` | `OPTIONS` | `OPÇÕES` |
| `0x01C816` | `NEW GAME` | `INICIAR` |
| `0x02F142` | `OPTIONS` | `OPÇÕES` |
| `0x02F398` | `OPTIONS` | `OPÇÕES` |

Isto comprova que o arquivo de teste já contém uma pequena tradução PT-BR embutida no TextBible. As substituições cabem nos espaços originais e não alteram o tamanho do arquivo. Os caracteres `Ç` e `Õ` estão gravados como codepoints Unicode UTF-16LE (`U+00C7` e `U+00D5`); isso comprova o encoding do texto, mas **não** comprova que a fonte usada pelo jogo tenha os glifos correspondentes.

Os cabeçalhos dos P3D identificam uma coleção TextBible com os IDs de idioma `E F G I S` (inglês, francês, alemão, italiano e espanhol). Não foi encontrado um chunk `P` no cabeçalho analisado. Assim, o asset-base não contém uma localização portuguesa identificada nesta tabela, e o teste PT-BR substituiu entradas existentes em vez de adicionar um sexto idioma.

O arquivo PC é uma variante maior e tem os mesmos bytes de conteúdo que as cópias PC acima; não deve ser tratado como substituto direto do asset Android sem análise de compatibilidade. A variante `srr2(1).p3d` também permanece não classificada.

### Próxima etapa técnica

- Usar a variante de teste como evidência de uma primeira prova de conceito, sem sobrescrever o arquivo-base.
- Identificar a estrutura/chunks e a localização exata dessas strings no P3D para criar um patcher reproduzível e validado.
- Extrair um catálogo de todas as strings dos idiomas existentes, separando interface, missões, objetivos e textos auxiliares.
- Verificar os glifos das fontes Android para `Ç`, `Õ` e demais caracteres portugueses antes de ampliar a tradução.
- Não ativar ainda o idioma `P` no runtime: os assets examinados ainda não mostram um chunk português independente.


## Extração inicial de strings UTF-16LE

Foi adicionada a ferramenta somente leitura `tools/extract_textbible_strings.py`. Ela percorre offsets alinhados de 2 bytes, identifica sequências candidatas UTF-16LE terminadas em NUL e exporta offset, comprimento e texto em CSV (padrão) ou JSON. É uma extração heurística de candidatos, não um parser completo da hierarquia de chunks P3D; os resultados precisam ser validados antes de gerar patches.

Uso:
```bash
python3 tools/extract_textbible_strings.py srr2android.p3d --format csv --output srr2-strings.csv
python3 tools/extract_textbible_strings.py srr2android.p3d --format json --output srr2-strings.json
```

Teste local em `srr2android.p3d` (653.434 bytes): compilação Python passou e a ferramenta encontrou 8.024 sequências candidatas. As strings de menu modificadas no arquivo `srr2android_menu_ptbr_test.p3d` aparecem nos offsets esperados. Esse número é inventário heurístico, não quantidade certificada de entradas TextBible.


## Descoberta de uma referência de localização PT-BR no TextBible PC

A inspeção estrutural confirmou que estes P3D são containers TextBible com cabeçalho `P3D\xff`, chunk raiz `0x0001800D` e chunks de idioma `0x0001800E`. O caminho interno de cada chunk termina em `srr2E/F/G/I/S`, e o byte seguinte identifica o idioma.

A variante `srr2pc.p3d` contém cinco chunks identificados como `E`, `F`, `G`, `I` e `S`. A extração heurística encontrou 1.584 sequências de texto em cada chunk. As sequências extraídas dos cinco chunks são idênticas entre si e estão em português brasileiro. Isso indica que este arquivo é uma referência PT-BR muito útil, mas não representa cinco traduções independentes: os cinco slots de idioma repetem o mesmo conteúdo português.

Comparando o chunk `E` do Android original com o chunk `E` de `srr2pc.p3d`, a ferramenta encontrou 1.584 pares candidatos pela ordem de extração:
- 88 pares têm texto idêntico;
- 1.496 pares têm texto diferente.

Os primeiros pares incluem traduções de objetivos, mensagens, opções e nomes de veículos. Portanto, a referência PC pode servir de base para recuperar uma grande parte do texto PT-BR, não apenas menus. A ordem de extração é uma correspondência heurística, não uma chave TextBible comprovada; nenhum patch automático foi aplicado.

A referência também contém grafias/corrupções que precisam de revisão editorial, por exemplo `NÄO`, `Caminhäo`, `Missäo`, `CONSTRUßÄO` e `AVÑ`. Esses caracteres estão efetivamente gravados como codepoints Unicode no arquivo, não são apenas uma falha de exibição do terminal. Não aplicar substituições globais sem contexto: `Ä/ä`, `ß` e `Ñ` precisam ser mapeados conforme cada palavra e contexto. A fonte Android ainda precisa ser verificada separadamente quanto aos glifos acentuados.

### Nova ferramenta de comparação

Foi adicionada `tools/compare_textbible.py`, que:
- valida o cabeçalho P3D e os limites dos chunks;
- identifica cada chunk pelo ID de idioma;
- extrai sequências candidatas UTF-16LE e compara dois idiomas por ordem;
- exporta CSV ou JSON com offsets locais, textos e indicação de igualdade;
- não modifica os arquivos de entrada.

Exemplo de uso com os arquivos de referência:
```bash
python3 tools/compare_textbible.py srr2android.p3d srr2pc.p3d \
  --target-language E --source-language E \
  --format csv --output android-en-vs-pc-ptbr.csv
```

O inventário local confirmou:
- Android: chunks `E/F/G/I/S` com 1.584 / 1.580 / 1.575 / 1.705 / 1.580 sequências candidatas;
- PC de referência: cinco chunks com 1.584 sequências candidatas cada, todas as cinco listas extraídas iguais;
- `srr2(1).p3d`: variante distinta, com contagens diferentes; permanece sem classificação.

A ferramenta e os resultados metodológicos foram versionados; os P3D e os textos extraídos permanecem fora do Git por serem recursos proprietários do jogo.


### Catálogo de comparação gerado localmente

Foi gerado, fora do repositório, o arquivo `srr2android_ptbr_reference_catalog.csv` com 1.584 pares candidatos entre o chunk inglês do Android e o chunk de referência PT-BR do PC. O catálogo inclui ordinal, offsets relativos aos chunks, texto inglês, texto português bruto, igualdade e uma marcação de revisão editorial.

- 88 pares são idênticos e 1.496 diferentes.
- 393 linhas contêm pelo menos um dos caracteres suspeitos `Ä ä ß Ñ Ö Ü` e foram marcadas para revisão.
- A coluna de alinhamento avisa que o ordinal é heurístico; não deve ser usado sozinho para gravar traduções no asset.

A variante `srr2(1).p3d` foi classificada como uma revisão distinta do TextBible multilíngue: seus chunks `E/F/G/S` contêm amostras coerentes em inglês, francês, alemão e espanhol, enquanto o chunk `I` retorna marcadores `???` na extração heurística. Seus tamanhos e contagens não correspondem ao Android atual, portanto não será usada como fonte direta de patch.


## Correção importante: comparação por chave real do TextBible (23/12/2026)

A comparação anterior por ordinal de strings era apenas exploratória. Ela indicou 88 textos iguais, mas esse número **não deve ser usado**: a ordem dos offsets não é a chave de identidade. A análise agora foi refeita pelo identificador real usado pelo runtime.

O código-fonte confirma o formato:
- `FeTextBibleLoader::LoadLanguage()` lê `languageID`, `m_numStrings`, `m_modulo`, `m_bufferSize`, seguido pelos arrays `m_hashes[]`, `m_offsets[]` e pelo buffer UTF-16.
- `FeLanguage::GetString(hash)` procura o hash em `m_hashes[]` e retorna `m_buffer + (m_offsets[i] / 2)`.
- Assim, a associação correta é `hash -> offset -> string`, não a posição da string na varredura.

A ferramenta `tools/compare_textbible.py` foi atualizada para validar a estrutura completa e comparar por hash real. Testes com os recursos locais confirmaram:
- Cada chunk de idioma do Android contém 1.705 entradas e o mesmo conjunto de 1.705 hashes.
- Cada chunk da referência PC também contém 1.705 entradas, com o mesmo conjunto de hashes.
- Os cinco chunks PC (`E/F/G/I/S`) contêm o mesmo texto português.
- Android E vs. referência PC E: 1.705 chaves em comum, nenhuma ausente; 209 textos iguais e 1.496 diferentes.
- Android F/G/I/S vs. referência PC E: respectivamente 161, 172, 5 e 198 textos iguais; todas as 1.705 chaves também estão presentes.

O catálogo `srr2android_ptbr_reference_catalog.csv` foi regenerado por hash e agora contém 1.705 linhas com chave, offsets reais do buffer e os dois textos. Ele substitui a versão anterior baseada em ordinal; use apenas esta versão atualizada.

### Reparação conservadora dos caracteres legados

A referência PC contém substituições sistemáticas nos textos portugueses. Exemplos confirmados pelo contexto:
- `NÄO` → `NÃO`
- `Caminhäo` → `Caminhão`
- `AßÄO` → `AÇÃO`
- `AVÑ` → `AVÔ`
- `CÜMERA` → `CÂMERA`
- `CAMINHÖES` → `CAMINHÕES`

Foi adicionada `tools/normalize_ptbr_reference.py`, que sugere apenas substituições de caracteres conhecidas e grava um novo CSV; não modifica P3D. O catálogo de revisão `srr2android_ptbr_review_catalog.csv` contém 1.705 linhas e 401 sugestões de reparação de caracteres. Todas as sugestões estão marcadas para revisão editorial: não são aprovadas automaticamente e não devem ser aplicadas em assets sem validação contextual.

Exemplo:
```bash
python3 tools/compare_textbible.py srr2android.p3d srr2pc.p3d \
  --target-language E --source-language E \
  --format csv --output android-vs-ptbr.csv

python3 tools/normalize_ptbr_reference.py android-vs-ptbr.csv \
  --output android-vs-ptbr-review.csv
```

O normalizador espera a coluna `source_text` do comparador. O catálogo gerado manualmente para a Biblioteca usa a coluna `ptbr_reference_raw`; nesse caso, passe `--source-column ptbr_reference_raw`.

Ainda não foi aplicado nenhum patch ao P3D. A igualdade das chaves prova que a referência pode ser associada sem depender da ordem, mas a transferência exige revisão dos 1.496 textos diferentes, correção editorial, análise de comprimento/offsets e teste de glifos/fontes antes de reconstruir o buffer.


### Ajuste do normalizador após revisão de contexto

A primeira regra experimental também convertia `ü` em `â`, mas a inspeção de contexto mostrou ocorrências válidas na grafia portuguesa antiga (por exemplo, `Delinqüentes` e `seqüência`). Essa substituição foi removida. A ferramenta agora preserva `ü` e só converte `Ü` maiúsculo em `Â` nos casos identificados como corrupção de `CÜMERA`. O catálogo de revisão foi regenerado: 401 linhas recebem sugestão de reparação. Ainda é necessária revisão editorial, inclusive para atualizar grafias antigas conforme o português brasileiro atual.


## Patcher seguro baseado em hashes

Foi adicionada `tools/patch_textbible.py`. A ferramenta:
- aceita um CSV com hash, texto traduzido e coluna de aprovação explícita;
- altera somente o chunk de idioma escolhido (padrão `E`);
- reconstrói o buffer UTF-16 e recalcula os offsets por hash;
- atualiza os tamanhos do chunk, do root e do arquivo P3D;
- relê e valida o arquivo reconstruído antes de gravar;
- exige caminho de saída diferente do original e nunca sobrescreve a entrada;
- recusa CSV sem linhas explicitamente aprovadas ou com hashes desconhecidos/duplicados.

O catálogo de revisão atual ainda **não** contém a coluna `approved`; portanto, o patcher não aplica automaticamente nenhuma das 1.705 sugestões. A aprovação editorial deve ser explícita antes de criar uma build.

O algoritmo de reconstrução foi exercitado em memória com os arquivos reais: usando as quatro alterações encontradas no chunk `E` de `srr2android_menu_ptbr_test.p3d`, o buffer reconstruído manteve as 1.705 chaves, preservou os textos não aprovados e reproduziu as quatro strings de teste no chunk `E`. A comparação também revelou duas alterações adicionais no chunk `F` desse arquivo de teste; elas não são aplicadas ao chunk `E`. O teste confirma a lógica de reconstrução, não uma execução do novo script no dispositivo Android.

Uso depois de revisar e adicionar uma coluna `approved` ao CSV:
```bash
python3 tools/patch_textbible.py srr2android.p3d revisao-aprovada.csv \
  --language E --output srr2android_ptbr.p3d
```

O primeiro alvo recomendado é manter o ID de idioma `E` e substituir somente o conteúdo textual do chunk inglês por PT-BR revisado. Isso evita introduzir agora um sexto idioma ou alterar o seletor de idioma. As vozes continuam independentes e podem permanecer em inglês. Essa estratégia ainda depende de validar a fonte, os glifos, limites de interface e o carregamento do P3D no APK.
