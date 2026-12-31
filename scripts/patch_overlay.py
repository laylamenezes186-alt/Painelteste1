from pathlib import Path

ROOT = Path("build-src/VEXYRON_PREMIUM_PANEL_v1.2.11/app/src/main/java/com/example/painel")
target = ROOT / "PanelOverlayService.kt"
source = target.read_text(encoding="utf-8")

old_width = """        val screenWidthDp = (resources.displayMetrics.widthPixels / resources.displayMetrics.density).toInt()
        val widthDp = (screenWidthDp - 20).coerceIn(280, 400)
"""
new_width = """        val screenWidthDp = (resources.displayMetrics.widthPixels / resources.displayMetrics.density).toInt().coerceAtLeast(1)
        // Nunca cria uma janela mais larga que a área disponível, inclusive em telas compactas.
        val widthDp = (screenWidthDp - 16).coerceAtLeast(1).coerceAtMost(400)
        val maxHorizontalOffsetDp = ((screenWidthDp - widthDp) / 2).coerceAtLeast(0)
        val screenHeightDp = (resources.displayMetrics.heightPixels / resources.displayMetrics.density).toInt().coerceAtLeast(1)
        val expandedContentHeightDp = (screenHeightDp - 96).coerceAtLeast(160).coerceAtMost(610)
        val compactContentHeightDp = (expandedContentHeightDp - 50).coerceAtLeast(120)
"""
old_drag = """                        params.x = originX + (event.rawX - startX).toInt()
                        params.y = (originY + (event.rawY - startY).toInt()).coerceAtLeast(0)
"""
new_drag = """                        params.x = (originX + (event.rawX - startX).toInt())
                            .coerceIn(-dp(maxHorizontalOffsetDp), dp(maxHorizontalOffsetDp))
                        val maxVerticalOffset = (dp(screenHeightDp) - params.height).coerceAtLeast(0)
                        params.y = (originY + (event.rawY - startY).toInt())
                            .coerceIn(0, maxVerticalOffset)
"""
if source.count(old_width) != 1:
    raise SystemExit("Patch abortado: trecho de cálculo da largura não encontrado exatamente uma vez.")
if source.count(old_drag) != 1:
    raise SystemExit("Patch abortado: trecho de arraste não encontrado exatamente uma vez.")

source = source.replace(old_width, new_width, 1).replace(old_drag, new_drag, 1)
target.write_text(source, encoding="utf-8")
print("Overlay patch applied: responsive width and bounded drag.")
