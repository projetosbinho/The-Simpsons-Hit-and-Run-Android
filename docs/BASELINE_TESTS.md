# Linha de base de testes do port Android

## Objetivo
Registrar o estado técnico do port herdado de Carlox33 antes de qualquer alteração nossa. O workflow fica no fork ProjetosBinho, mas faz checkout de um commit original fixo. Portanto, a execução testa o código original, sem incorporar as alterações de CI do fork.

## Baseline fixada
- Repositório de origem: https://github.com/Carlox33/The-Simpsons-Hit-and-Run-Android
- Fork de execução: https://github.com/projetosbinho/The-Simpsons-Hit-and-Run-Android
- Branch do workflow: `master`
- Commit original fixado: `2dca8ce71e030413074d728a1df8bc0501ccbd45`
- Verificação inicial: `master` do fork e `Carlox33:master` estavam idênticos (0 commits à frente e 0 atrás).

## Verificações
- Configura Java 17 e os componentes Android usados pelo projeto.
- Instala o FFmpeg Prefab 6.0 no Maven local do runner. O pacote é distribuído como arquivo de release pelo mantenedor do ndk-pkg, não como dependência disponível no Maven Central.
- Compila o APK debug com Gradle/CMake para todas as ABIs configuradas (`armeabi-v7a` e `arm64-v8a`).
- Confirma que o checkout corresponde exatamente ao SHA da baseline.
- Guarda a identidade do commit, APKs gerados e logs disponíveis como artefato do GitHub Actions.

## Resultados já observados
- Run `51351475841`: falhou na configuração do Android SDK ao tentar instalar o pacote obsoleto `tools`. O workflow foi corrigido para instalar `platform-tools`.
- Run `51352168367`: configuração do SDK concluída; a compilação Gradle falhou porque `com.fpliu.ndk.pkg.prefab.android.21:ffmpeg:6.0` não está publicado nos repositórios Maven consultados. A análise do exemplo oficial do pacote confirmou que o arquivo FFmpeg 6.0 é distribuído separadamente em uma release do repositório `ndk-pkg-prefab-aar-maven-repo`.
- Run `51353387124`: checkout da baseline, Java, SDK, CMake e NDK concluíram com sucesso; o arquivo FFmpeg (112,9 MiB) também foi baixado. A etapa de checksum falhou porque `sha256sum --check` procurou o arquivo no diretório de trabalho, embora o download estivesse em `/tmp`. A extração e o build foram ignorados em consequência.
- Run `51353778750`: a verificação SHA-256 passou. A etapa de instalação falhou na validação dos arquivos Maven porque o arquivo compactado contém um diretório raiz; a extração precisava remover esse primeiro componente. O exemplo oficial do mantenedor documenta `tar ... --strip-components=1`.
- Correção do checksum aplicada no commit `71dc448368f2b635ee5e2f12cd80a7ef7a1584c4`.
- Correção da extração aplicada no workflow: usar `tar -xJf ... --strip-components=1` antes de validar o POM e o AAR. A próxima execução deve confirmar a instalação Maven e prosseguir para o Gradle.

## Limites
Build bem-sucedido comprova compilação nesse ambiente; não comprova que o jogo inicia, que todas as fases funcionam ou que não há falhas em execução. Na inspeção inicial não foi identificada uma suíte própria de testes automatizados de gameplay. Testes funcionais no Android e análise de logs serão registrados separadamente.

Falhas de infraestrutura (download de SDK/dependências, limites do runner ou indisponibilidade externa) devem ser classificadas como problemas do ambiente, não automaticamente como bugs do código.

## Comparação futura
1. Preservar o resultado como baseline imutável.
2. Rodar build equivalente no branch com nossas alterações.
3. Comparar etapas, logs, erros e artefatos.
4. Classificar achados como preexistentes, introduzidos pela alteração, regressão de ambiente ou inconclusivos.
5. Não atribuir falha ao nosso código sem comparação com a baseline equivalente.

Nenhuma alteração foi feita no repositório original Carlox33 por este procedimento.
