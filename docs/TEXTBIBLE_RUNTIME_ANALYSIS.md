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
