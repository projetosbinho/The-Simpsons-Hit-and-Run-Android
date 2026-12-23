# Linha de base de testes do port Android

## Objetivo

Registrar o estado técnico do port herdado de Carlox33 antes de qualquer alteração nossa. O workflow de referência fica no fork ProjetosBinho, mas faz checkout de um commit original fixo. Assim, adicionar ou modificar o próprio workflow não altera o código que está sendo testado.

## Baseline fixada

- Repositório de origem: https://github.com/Carlox33/The-Simpsons-Hit-and-Run-Android
- Fork de execução: https://github.com/projetosbinho/The-Simpsons-Hit-and-Run-Android
- Branch que contém o workflow: `ci/original-baseline`
- Branch original comparada: `master`
- Commit original fixado: `2dca8ce71e030413074d728a1df8bc0501ccbd45`
- Na verificação inicial, o `master` do fork e `Carlox33:master` estavam idênticos (0 commits à frente e 0 atrás).

## O que o workflow verifica

- Configura Java 17 e os componentes Android usados pelo projeto.
- Compila o APK de depuração com Gradle/CMake para todas as ABIs configuradas no projeto (`armeabi-v7a` e `arm64-v8a`).
- Confirma que o checkout corresponde exatamente ao SHA da baseline.
- Guarda a identidade do commit, APKs gerados e logs disponíveis como artefato do GitHub Actions.

## Limites

Um build bem-sucedido comprova que o código compila nesse ambiente; não comprova que o jogo inicia, que todas as fases funcionam ou que não há falhas em execução. O repositório não apresentava uma suíte própria de testes automatizados de gameplay na inspeção inicial. Testes funcionais no Android e análise dos logs serão registrados separadamente.

Falhas de infraestrutura (download de SDK/dependências, limites do runner ou indisponibilidade externa) devem ser classificadas como problemas do ambiente, não automaticamente como bugs do código.

## Como comparar mudanças futuras

1. Preservar este resultado como baseline imutável.
2. Rodar o mesmo tipo de build no branch de trabalho com o código modificado.
3. Comparar logs, etapas, erros e artefatos.
4. Classificar cada achado como preexistente, introduzido pela alteração, regressão de ambiente ou inconclusivo.
5. Não atribuir uma falha ao nosso código sem comparar com a baseline equivalente.

Nenhuma alteração foi feita no repositório original Carlox33 por este procedimento.
