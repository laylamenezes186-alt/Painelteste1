# 07 TEAM

Aplicativo Android independente de painel flutuante e treinamento local com alvos fictícios.

## Escopo desta versão

- Painel flutuante com largura e altura adaptadas à tela, modo compacto e arraste limitado à área útil.
- Preferências locais persistidas para os controles demonstrativos.
- Prévia FOV local com ajuste de raio, cor e espessura.
- Prévia ESP exclusivamente sobre alvo fictício, com linha, caixa, distância e nome, além de cor, espessura e posição da linha.
- Área de treino offline com nível de dificuldade, sensibilidade de demonstração, contagem de acertos/erros, precisão e tempo de reação.
- Controle Aim Silent presente apenas como opção visual/demonstrativa local; não executa mira no jogo.
- Identidade de pacote separada: `com.darkteam.seventeam`.

## Limites importantes

O 07 TEAM não se conecta ao Free Fire nem detecta jogadores reais. Não implementa aimbot, silent aim funcional, ESP de jogadores, injeção, leitura ou escrita de memória, manipulação de processo, desbloqueio de cosméticos ou evasão de anti-cheat. Os elementos AIM/ESP são demonstrações locais com dados fictícios.

## Compilação e validação

A branch `07-team` usa `release.properties` como fonte única de versão. O workflow executa o Juiz antes da compilação, valida a atualização do projeto, roda Android Lint e testes unitários e confere applicationId, versionName e versionCode no APK gerado.

Os testes automatizados não substituem a instalação e o teste manual em aparelho Android. Os APKs de CI são builds debug assinados pela infraestrutura; uma instalação por cima de outro APK com assinatura diferente pode exigir desinstalação prévia.

## Fluxo de revisão

As sete funções de revisão estão descritas em [docs/AGENTES_07_TEAM.md](docs/AGENTES_07_TEAM.md). São responsabilidades automatizadas e de revisão, não sete agentes autônomos independentes.
