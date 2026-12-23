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
