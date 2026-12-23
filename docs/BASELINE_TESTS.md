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
- Compila o APK debug com Gradle/CMake para todas as ABIs configuradas (`armeabi-v7a` e `arm64-v8a`).
- Confirma que o checkout corresponde exatamente ao SHA da baseline.
- Guarda a identidade do commit, APKs gerados e logs disponíveis como artefato do GitHub Actions.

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
