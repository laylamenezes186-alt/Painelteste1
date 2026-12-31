# Treino Livre 1.3 — Android

Projeto Android independente em Java, com foco em treino offline e calibração manual.

## Recursos
- Login local de demonstração com chave `1`.
- Auto salvar, auto preencher e ocultar/mostrar a chave.
- Calibrador de sensibilidade com perfis separados: geral, ponto vermelho, 2x, 4x, AWM/sniper e olhadinha.
- Valores de calibração salvos localmente no aparelho.
- Campo de treino de mira com alvo móvel, contagem de acertos/erros, precisão percentual, aceleração gradual e reinício.
- Catálogo visual independente de roupas e acessórios fictícios.
- Botão flutuante opcional, condicionado à autorização de sobreposição do Android, com opção para desativá-lo.
- Atalho para abrir a versão oficial do Free Fire instalada no aparelho.
- Informações honestas sobre limites de FPS e taxa de atualização.

## Limites importantes
Os calibradores são ferramentas de treino e recomendação manual. Eles não conseguem alterar automaticamente a sensibilidade interna do Free Fire. O aplicativo não injeta código, não lê nem modifica a memória do jogo, não automatiza mira, não revela jogadores e não desbloqueia itens. O catálogo é apenas visual e não aplica skins no jogo.

## Compilação
- `minSdk 23`; compilação configurada para Android SDK API 35.
- Android Gradle Plugin 8.7.3, Gradle 8.9 e JDK 17.
- GitHub Actions compila `assembleDebug` ao receber alterações na branch `treino-livre-v1.2` e publica o APK de teste como artefato por 14 dias.

Para compilar localmente, abra a pasta `treino-livre` no Android Studio e execute `gradle assembleDebug` com o Android SDK API 35 instalado. O APK debug sai em `app/build/outputs/apk/debug/app-debug.apk`.
