# Sete funções de revisão — 07 TEAM

Este documento define o fluxo de qualidade do projeto. As sete funções são responsabilidades de revisão executadas por automações e verificações do repositório; não representam sete agentes de IA independentes.

## 1. Fiscal de versões
- Lê `release.properties`.
- Confere formato de `versionName` e `versionCode`.
- Compara com o commit anterior e bloqueia código repetido/regressivo ou nome repetido.
- Estado: automatizado no job do Juiz.

## 2. Juiz
- É a barreira obrigatória antes da compilação.
- Exige aprovação das verificações de versão, script de atualização, identificador do pacote e rótulo da versão.
- Estado: automatizado; o job de compilação depende de sua aprovação.

## 3. Atualizador
- Aplica `scripts/patch_overlay.py` à cópia limpa do projeto-base.
- Não deve substituir o projeto-base nem remover recursos fora do escopo.
- Estado: execução automatizada durante a validação e a compilação.

## 4. Revisor de erros
- Verifica a sintaxe Python do atualizador e os pontos de integração esperados.
- Falhas de âncora ou inconsistências interrompem o fluxo.
- Estado: verificações estáticas automatizadas; revisão visual manual ainda necessária.

## 5. Testador
- Executa Android Lint e testes unitários antes de empacotar.
- Estado: automatizado no workflow de build; não substitui teste em aparelho físico.

## 6. Auditor de segurança
- Revisa manifesto, permissões, configuração de rede e padrões perigosos nos fontes.
- Mantém o projeto como painel demonstrativo independente, sem injeção, leitura/escrita de memória, bypass ou manipulação de partidas.
- Estado: workflow de auditoria estática separado; não é certificação de segurança nem teste de penetração.

## 7. Conferente do APK
- Confere existência do APK, applicationId, versionName, versionCode e modo debug com AAPT.
- Estado: automatizado depois da compilação.

## Regra de liberação
A compilação só pode avançar se o Juiz aprovar. O APK só pode ser apresentado como gerado quando a compilação e a conferência de metadados terminarem com sucesso. Lint e testes automatizados não comprovam funcionamento em um aparelho real.

## Limites funcionais
AIM/ESP/Aim Silent permanecem demonstrações locais com alvos fictícios. Não há integração de mira, ESP de jogadores reais, desbloqueio de itens ou alteração do Free Fire.
