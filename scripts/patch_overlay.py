from pathlib import Path

ROOT = Path("build-src/VEXYRON_PREMIUM_PANEL_v1.2.11/app/src/main/java/com/example/painel")
target = ROOT / "PanelOverlayService.kt"
source = target.read_text(encoding="utf-8")

old_width = """        val screenWidthDp = (resources.displayMetrics.widthPixels / resources.displayMetrics.density).toInt()
        val widthDp = (screenWidthDp - 20).coerceIn(280, 400)
"""
new_width = ""
old_view_marker = """        val view = PanelView("""
new_view_marker = """        val screenWidthDp = (resources.displayMetrics.widthPixels / resources.displayMetrics.density).toInt().coerceAtLeast(1)
        // Nunca cria uma janela mais larga que a área disponível, inclusive em telas compactas.
        val widthDp = (screenWidthDp - 16).coerceAtLeast(1).coerceAtMost(400)
        val maxHorizontalOffsetDp = ((screenWidthDp - widthDp) / 2).coerceAtLeast(0)
        val screenHeightDp = (resources.displayMetrics.heightPixels / resources.displayMetrics.density).toInt().coerceAtLeast(1)
        val expandedContentHeightDp = (screenHeightDp - 96).coerceAtLeast(160).coerceAtMost(610)
        val compactContentHeightDp = (expandedContentHeightDp - 50).coerceAtLeast(120)

        val view = PanelView("""
old_start_guard = """        if (overlayRoot == null) showOverlay()
        return START_NOT_STICKY
"""
new_start_guard = """        if (overlayRoot == null) {
            try {
                showOverlay()
            } catch (_: Exception) {
                Toast.makeText(this, "Falha ao preparar o painel flutuante.", Toast.LENGTH_LONG).show()
                stopSelf(startId)
                return START_NOT_STICKY
            }
        }
        return START_NOT_STICKY
"""
old_add_guard = """        try {
            windowManager?.addView(root, layoutParams)
"""
new_add_guard = """        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && !Settings.canDrawOverlays(this)) {
            Toast.makeText(this, "A permissão de sobreposição foi revogada.", Toast.LENGTH_LONG).show()
            stopSelf()
            return
        }
        try {
            windowManager?.addView(root, layoutParams)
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

old_compact = """                        params.height = dp(if (updatedFlags["compact"] == true) 610 else 660)
                        (root.getChildAt(1) as? PanelView)?.layoutParams = LinearLayout.LayoutParams(-1, dp(if (updatedFlags["compact"] == true) 560 else 610))
"""
new_compact = """                        val contentHeight = if (updatedFlags["compact"] == true) compactContentHeightDp else expandedContentHeightDp
                        params.height = dp(contentHeight + 48)
                        (root.getChildAt(1) as? PanelView)?.layoutParams = LinearLayout.LayoutParams(-1, dp(contentHeight))
"""
old_view_height = """        root.addView(view, LinearLayout.LayoutParams(-1, dp(610)))
"""
new_view_height = """        root.addView(view, LinearLayout.LayoutParams(-1, dp(expandedContentHeightDp)))
"""
old_window_height = """            dp(widthDp), dp(660), type,
"""
new_window_height = """            dp(widthDp), dp(expandedContentHeightDp + 48), type,
"""

if source.count(old_start_guard) != 1:
    raise SystemExit("Patch abortado: proteção de ciclo de vida não encontrada exatamente uma vez.")
if source.count(old_add_guard) != 1:
    raise SystemExit("Patch abortado: validação final da permissão não encontrada exatamente uma vez.")
if source.count(old_compact) != 1:
    raise SystemExit("Patch abortado: trecho de altura compacta não encontrado exatamente uma vez.")
if source.count(old_view_height) != 1:
    raise SystemExit("Patch abortado: altura da área de conteúdo não encontrada exatamente uma vez.")
if source.count(old_window_height) != 1:
    raise SystemExit("Patch abortado: altura inicial da janela não encontrada exatamente uma vez.")
if source.count(old_width) != 1:
    raise SystemExit("Patch abortado: trecho de cálculo da largura não encontrado exatamente uma vez.")
if source.count(old_drag) != 1:
    raise SystemExit("Patch abortado: trecho de arraste não encontrado exatamente uma vez.")

source = (source.replace(old_width, new_width, 1)
          .replace(old_view_marker, new_view_marker, 1)
          .replace(old_start_guard, new_start_guard, 1)
          .replace(old_add_guard, new_add_guard, 1)
          .replace(old_drag, new_drag, 1)
          .replace(old_compact, new_compact, 1)
          .replace(old_view_height, new_view_height, 1)
          .replace(old_window_height, new_window_height, 1))
target.write_text(source, encoding="utf-8")
print("Overlay patch applied: responsive width and bounded drag.")
