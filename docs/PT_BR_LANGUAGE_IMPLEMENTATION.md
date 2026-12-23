# Investigação de suporte a Português do Brasil

## Estado
Pesquisa inicial no código do port Android, sem alteração de runtime ainda. A branch `feature/pt-br-language` foi criada a partir de `master`; a branch original e o repositório upstream permanecem intactos.

## Pontos confirmados
- `code/presentation/gui/guitextbible.h` define a lista do seletor em `SRR2_LANGUAGE[]`: inglês, francês, alemão e espanhol. `NUM_SRR2_LANGUAGES` é calculado a partir dessa lista.
- `code/presentation/gui/bootup/guiscreenlanguage.cpp` cria um item Scrooby `Language0`, `Language1` etc. para cada idioma e usa o índice escolhido para selecionar o enum. Adicionar só um enum/list item sem um elemento correspondente no projeto Scrooby pode deixar o menu incompleto.
- `libs/scrooby/inc/Enums.h` contém os IDs de idiomas Scrooby e a tabela `language_ID[]` de letras usadas no TextBible. Os IDs existentes vão de E a J, incluindo idiomas não expostos pelo seletor SRR2.
- `code/presentation/language.h` já define `Language::PORTUGUESE`; a detecção do idioma do sistema (incluindo Android) não equivale a ter textos portugueses no TextBible nem a expor Português no menu.
- `FeTextBible`/ `FeLanguage` carregam e selecionam recursos de texto por identificador de idioma e hash de chave. É necessário incluir uma tabela de textos com as chaves/hash compatíveis e a letra de idioma esperada.
- `android-project/app/build.gradle` configura build nativa Android e não mostra uma pipeline simples de recursos de localização Java que resolva o TextBible do jogo.

## Descoberta adicional sobre os recursos (documentação pública do port)
A documentação pública de instalação do port identifica os arquivos de diálogo por idioma: inglês `dialog.rcf`, espanhol `dialogs.rcf`, francês `dialogf.rcf` e alemão `dialogg.rcf`. Ela também informa que os assets base são comuns entre PAL/NTSC, enquanto o arquivo de diálogo muda por idioma. Referência: [INSTALLATION.md do port original](https://github.com/Carlox33/The-Simpsons-Hit-and-Run-Android/blob/master/INSTALLATION.md). Isso indica que tradução de texto de UI e tradução de áudio/diálogo são trilhas técnicas separadas; não assumir que adicionar PT-BR ao seletor traduz áudio ou missões faladas.

## Bloqueio de recursos
Os arquivos de dados Scrooby/P3D necessários para os textos e para a tela de seleção não estão no repositório de código. O arquivo `srr2.p3d` do APK Android observado anteriormente tem tamanho diferente do arquivo de referência PC; não é seguro substituir um pelo outro. O APK 1.0.9 e seus recursos proprietários não serão publicados neste repositório.

## Plano técnico
1. Identificar exatamente como o TextBible `srr2` e os elementos `Language0..N` são carregados no runtime Android.
2. Descobrir um formato de patch que preserve os dados originais e adicione somente as entradas PT-BR, sem redistribuir arquivos proprietários.
3. Preparar a tabela de tradução/manifesto de chaves e ferramentas de extração/injeção próprias, documentando as limitações do formato.
4. Só então adicionar o idioma à enumeração, seletor e carregamento, com validação de build e teste no APK 1.0.9.
5. Manter os idiomas existentes e o rótulo final do seletor `Português do Brasil`.

## Testes e status
- Branch de pesquisa criada no fork.
- Nenhuma alteração de runtime ou tradução incorporada ainda.
- Build de código não comprova a compatibilidade dos dados TextBible nem o funcionamento no jogo; isso exigirá teste com os recursos do APK do usuário.
