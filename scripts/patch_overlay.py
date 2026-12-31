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
        val screenHeightDp = (resources.displayMetrics.heightPixels / resources.displayMetrics.density).toInt().coerceAtLeast(1)
        val widthDp = OverlaySizing.windowWidthDp(screenWidthDp)
        val maxHorizontalOffsetDp = OverlaySizing.maxHorizontalOffsetDp(screenWidthDp, widthDp)
        val expandedContentHeightDp = OverlaySizing.expandedContentHeightDp(screenHeightDp)
        val compactContentHeightDp = OverlaySizing.compactContentHeightDp(expandedContentHeightDp)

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

# Harden app backup policy and provide an explicit launcher icon.
manifest_path = ROOT.parents[3] / "AndroidManifest.xml"
manifest = manifest_path.read_text(encoding="utf-8")
old_app = """    <application
        android:allowBackup="false"
"""
new_app = """    <application
        android:allowBackup="false"
        android:icon="@drawable/ic_vexyron"
        android:dataExtractionRules="@xml/data_extraction_rules"
        android:fullBackupContent="@xml/backup_rules"
"""
if manifest.count(old_app) != 1:
    raise SystemExit("Patch abortado: bloco application do manifesto não encontrado exatamente uma vez.")
manifest_path.write_text(manifest.replace(old_app, new_app, 1), encoding="utf-8")

res_root = ROOT.parents[3] / "res"
drawable_dir = res_root / "drawable"
xml_dir = res_root / "xml"
drawable_dir.mkdir(parents=True, exist_ok=True)
xml_dir.mkdir(parents=True, exist_ok=True)

icon_path = drawable_dir / "ic_vexyron.xml"
icon_path.write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="48dp"
    android:height="48dp"
    android:viewportWidth="48"
    android:viewportHeight="48">
    <path android:fillColor="#111116" android:pathData="M0,0h48v48h-48z" />
    <path android:fillColor="#B91C26" android:pathData="M7,8h8l9,23 9,-23h8L27,40h-6z" />
    <path android:fillColor="#FFFFFF" android:pathData="M20,8h8l-4,10z" />
</vector>
''', encoding="utf-8")

(xml_dir / "data_extraction_rules.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<data-extraction-rules>
    <cloud-backup>
        <exclude domain="root" path="." />
    </cloud-backup>
    <device-transfer>
        <exclude domain="root" path="." />
    </device-transfer>
</data-extraction-rules>
''', encoding="utf-8")

(xml_dir / "backup_rules.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<full-backup-content>
    <exclude domain="root" path="." />
</full-backup-content>
''', encoding="utf-8")

print("App hardening applied: backup exclusions and launcher icon.")

# minSdk is 23, so overlay-permission and immutable-PendingIntent guards are unconditional.
main_activity = ROOT / "MainActivity.kt"
main_source = main_activity.read_text(encoding="utf-8")
main_source = main_source.replace(
    "Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && !Settings.canDrawOverlays(this)",
    "!Settings.canDrawOverlays(this)"
)
main_source = main_source.replace(
    "Build.VERSION.SDK_INT < Build.VERSION_CODES.M || Settings.canDrawOverlays(this)",
    "Settings.canDrawOverlays(this)"
)
main_activity.write_text(main_source, encoding="utf-8")

service_source = target.read_text(encoding="utf-8")
service_source = service_source.replace(
    "Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && !Settings.canDrawOverlays(this)",
    "!Settings.canDrawOverlays(this)"
)
service_source = service_source.replace(
    "PendingIntent.FLAG_UPDATE_CURRENT or (if (Build.VERSION.SDK_INT >= 23) PendingIntent.FLAG_IMMUTABLE else 0)",
    "PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE"
)
target.write_text(service_source, encoding="utf-8")
print("Removed SDK checks already guaranteed by minSdk 23.")

# Keep responsive sizing in a pure helper with executable unit tests.
(ROOT / "OverlaySizing.kt").write_text('''package com.example.painel

internal object OverlaySizing {
    fun windowWidthDp(screenWidthDp: Int): Int =
        (screenWidthDp - 16).coerceAtLeast(1).coerceAtMost(400)

    fun maxHorizontalOffsetDp(screenWidthDp: Int, widthDp: Int): Int =
        ((screenWidthDp - widthDp) / 2).coerceAtLeast(0)

    fun expandedContentHeightDp(screenHeightDp: Int): Int =
        (screenHeightDp - 96).coerceAtLeast(160).coerceAtMost(610)

    fun compactContentHeightDp(expandedContentHeightDp: Int): Int =
        (expandedContentHeightDp - 50).coerceAtLeast(120)
}
''', encoding="utf-8")

app_gradle = ROOT.parents[5] / "build.gradle"
gradle_text = app_gradle.read_text(encoding="utf-8")
if "testImplementation 'junit:junit:4.13.2'" not in gradle_text:
    gradle_text += "\n\ndependencies {\n    testImplementation 'junit:junit:4.13.2'\n}\n"
app_gradle.write_text(gradle_text, encoding="utf-8")

test_dir = ROOT.parents[4] / "test/java/com/example/painel"
test_dir.mkdir(parents=True, exist_ok=True)
(test_dir / "OverlaySizingTest.kt").write_text('''package com.example.painel

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class OverlaySizingTest {
    @Test
    fun windowWidthNeverExceedsCompactScreenOrMaximum() {
        assertEquals(1, OverlaySizing.windowWidthDp(1))
        assertEquals(304, OverlaySizing.windowWidthDp(320))
        assertEquals(400, OverlaySizing.windowWidthDp(800))
    }

    @Test
    fun horizontalOffsetNeverBecomesNegative() {
        assertEquals(0, OverlaySizing.maxHorizontalOffsetDp(320, 400))
        assertEquals(8, OverlaySizing.maxHorizontalOffsetDp(320, 304))
    }

    @Test
    fun expandedHeightStaysWithinSafeBounds() {
        assertEquals(160, OverlaySizing.expandedContentHeightDp(100))
        assertEquals(504, OverlaySizing.expandedContentHeightDp(600))
        assertEquals(610, OverlaySizing.expandedContentHeightDp(1000))
    }

    @Test
    fun compactHeightRemainsUsableAndBelowExpandedHeight() {
        val compact = OverlaySizing.compactContentHeightDp(504)
        assertEquals(454, compact)
        assertTrue(compact < 504)
        assertTrue(OverlaySizing.compactContentHeightDp(160) >= 120)
    }
}
''', encoding="utf-8")
print("Responsive sizing helper and unit tests added.")




# Resolve safe Lint findings without changing the panel's visual design.
manifest_path = ROOT.parents[3] / "AndroidManifest.xml"
manifest = manifest_path.read_text(encoding="utf-8")
portrait = '            android:screenOrientation="portrait">'
if manifest.count(portrait) != 1:
    raise SystemExit("Patch abortado: orientação fixa da Activity não encontrada exatamente uma vez.")
manifest_path.write_text(manifest.replace(portrait, '            android:screenOrientation="unspecified">', 1), encoding="utf-8")

main_activity = ROOT / "MainActivity.kt"
main_source = main_activity.read_text(encoding="utf-8")
login_marker = "    private fun showLogin() {"
if main_source.count(login_marker) != 1:
    raise SystemExit("Patch abortado: método showLogin não encontrado exatamente uma vez.")
main_source = main_source.replace(login_marker, '    @android.annotation.SuppressLint("SetTextI18n")\n' + login_marker, 1)

panel_marker = "class PanelView("
if main_source.count(panel_marker) != 1:
    raise SystemExit("Patch abortado: declaração PanelView não encontrada exatamente uma vez.")
main_source = main_source.replace(panel_marker, '@android.annotation.SuppressLint("ViewConstructor")\n' + panel_marker, 1)

touch_marker = "    override fun onTouchEvent(event: MotionEvent): Boolean {"
if main_source.count(touch_marker) != 1:
    raise SystemExit("Patch abortado: onTouchEvent de PanelView não encontrado exatamente uma vez.")
main_source = main_source.replace(
    touch_marker,
    '    override fun performClick(): Boolean {\n        super.performClick()\n        return true\n    }\n\n' + touch_marker,
    1
)
up_marker = "            MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {\n                dragging = false\n                return true\n            }"
if main_source.count(up_marker) != 1:
    raise SystemExit("Patch abortado: finalização do toque de PanelView não encontrada exatamente uma vez.")
main_source = main_source.replace(
    up_marker,
    "            MotionEvent.ACTION_UP -> {\n                dragging = false\n                performClick()\n                return true\n            }\n            MotionEvent.ACTION_CANCEL -> {\n                dragging = false\n                return true\n            }",
    1
)
main_activity.write_text(main_source, encoding="utf-8")

service_source = target.read_text(encoding="utf-8")
title_marker = '            gravity = Gravity.CENTER_VERTICAL\n        }\n        val collapse = actionButton("−")'
if service_source.count(title_marker) != 1:
    raise SystemExit("Patch abortado: configuração do título arrastável não encontrada exatamente uma vez.")
service_source = service_source.replace(
    title_marker,
    '            gravity = Gravity.CENTER_VERTICAL\n            contentDescription = "Arrastar painel flutuante"\n            isClickable = true\n            isFocusable = true\n        }\n        val collapse = actionButton("−")',
    1
)
drag_up = "                    MotionEvent.ACTION_UP -> return true"
if service_source.count(drag_up) != 1:
    raise SystemExit("Patch abortado: finalização do arraste do título não encontrada exatamente uma vez.")
service_source = service_source.replace(drag_up, "                    MotionEvent.ACTION_UP -> { v.performClick(); return true }", 1)
target.write_text(service_source, encoding="utf-8")
print("Lint fixes applied: flexible activity orientation and accessible touch handling.")

print("Overlay patch applied: responsive width and bounded drag.")

# Preserve accessibility semantics for the draggable title while retaining drag gestures.
service_source = target.read_text(encoding="utf-8")
touch_end = """        })
        collapse.setOnClickListener {"""
if service_source.count(touch_end) != 1:
    raise SystemExit("Patch abortado: fim do gesto de arraste do título não encontrado exatamente uma vez.")
service_source = service_source.replace(
    touch_end,
    """        })
        title.setOnClickListener { /* A área também expõe a ação de clique para acessibilidade. */ }
        collapse.setOnClickListener {""",
    1
)
target.write_text(service_source, encoding="utf-8")
print("Accessible click action added to draggable title.")



# Correct the remaining actionable Lint findings and keep collapse sizing responsive.
service_source = target.read_text(encoding="utf-8")
old_title = '            text = "VEXYRON  •  FLUTUANTE"'
if service_source.count(old_title) != 1:
    raise SystemExit("Patch abortado: texto do título flutuante não encontrado exatamente uma vez.")
service_source = service_source.replace(old_title, "            text = getString(R.string.overlay_floating_title)", 1)

show_overlay_marker = "    @Suppress(\"DEPRECATION\")\n    private fun showOverlay() {"
if service_source.count(show_overlay_marker) != 1:
    raise SystemExit("Patch abortado: método showOverlay não encontrado exatamente uma vez.")
service_source = service_source.replace(
    show_overlay_marker,
    '    @android.annotation.SuppressLint("ClickableViewAccessibility")\n' + show_overlay_marker,
    1
)

old_collapse_height = '                params.height = dp(if (expanded) 660 else 48)'
if service_source.count(old_collapse_height) != 1:
    raise SystemExit("Patch abortado: altura do botão recolher não encontrada exatamente uma vez.")
service_source = service_source.replace(
    old_collapse_height,
    '                params.height = dp(if (expanded) expandedContentHeightDp + 48 else 48)',
    1
)
target.write_text(service_source, encoding="utf-8")

values_dir = ROOT.parents[3] / "res" / "values"
values_dir.mkdir(parents=True, exist_ok=True)
strings_path = values_dir / "strings.xml"
if strings_path.exists():
    strings_xml = strings_path.read_text(encoding="utf-8")
    if 'name="overlay_floating_title"' in strings_xml:
        raise SystemExit("Patch abortado: recurso overlay_floating_title já existe; revisar antes de sobrescrever.")
    if "</resources>" not in strings_xml:
        raise SystemExit("Patch abortado: strings.xml existente não possui fechamento resources.")
    strings_xml = strings_xml.replace(
        "</resources>",
        '    <string name="overlay_floating_title">VEXYRON  •  FLUTUANTE</string>\n</resources>',
        1
    )
else:
    strings_xml = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="overlay_floating_title">VEXYRON  •  FLUTUANTE</string>
</resources>
'''
strings_path.write_text(strings_xml, encoding="utf-8")
print("Lint follow-up applied: title moved to Android resources and drag accessibility explicitly handled.")
print("Responsive collapse height now follows the available screen height.")


# Let Android use its default unspecified orientation; the explicit attribute itself
# triggers Lint's discouraged-orientation check even when set to "unspecified".
manifest_path = ROOT.parents[3] / "AndroidManifest.xml"
manifest = manifest_path.read_text(encoding="utf-8")
orientation_attr = '            android:screenOrientation="unspecified">'
if manifest.count(orientation_attr) != 1:
    raise SystemExit("Patch abortado: atributo screenOrientation não encontrado exatamente uma vez.")
manifest_path.write_text(manifest.replace(orientation_attr, "        >", 1), encoding="utf-8")
print("Removed redundant screenOrientation attribute; Android default remains flexible.")


# Migrate the Android build to API 36 using the minimum supported stable toolchain.
project_root = ROOT.parents[6]
root_gradle = project_root / "build.gradle"
root_gradle_text = root_gradle.read_text(encoding="utf-8")
old_agp = "id 'com.android.application' version '8.6.1' apply false"
new_agp = "id 'com.android.application' version '8.9.1' apply false"
if root_gradle_text.count(old_agp) != 1:
    raise SystemExit("Migração abortada: versão original do Android Gradle Plugin não encontrada exatamente uma vez.")
root_gradle.write_text(root_gradle_text.replace(old_agp, new_agp, 1), encoding="utf-8")

wrapper_path = project_root / "gradle" / "wrapper" / "gradle-wrapper.properties"
wrapper_text = wrapper_path.read_text(encoding="utf-8")
old_distribution = r"distributionUrl=https\://services.gradle.org/distributions/gradle-8.7-bin.zip"
new_distribution = r"distributionUrl=https\://services.gradle.org/distributions/gradle-8.11.1-bin.zip"
old_checksum = "distributionSha256Sum=544c35d6bd849ae8a5ed0bcea39ba677dc40f49df7d1835561582da2009b961d"
new_checksum = "distributionSha256Sum=f397b287023acdba1e9f6fc5ea72d22dd63669d59ed4a289a29b1a76eee151c6"
if wrapper_text.count(old_distribution) != 1 or wrapper_text.count(old_checksum) != 1:
    raise SystemExit("Migração abortada: configuração original ou checksum do Gradle Wrapper não confere.")
wrapper_text = wrapper_text.replace(old_distribution, new_distribution, 1)
wrapper_text = wrapper_text.replace(old_checksum, new_checksum, 1)
wrapper_path.write_text(wrapper_text, encoding="utf-8")

app_gradle = ROOT.parents[5] / "build.gradle"
app_gradle_text = app_gradle.read_text(encoding="utf-8")
if app_gradle_text.count("compileSdk 35") != 1 or app_gradle_text.count("targetSdk 35") != 1:
    raise SystemExit("Migração abortada: compileSdk/targetSdk originais não encontrados exatamente uma vez.")
app_gradle_text = app_gradle_text.replace("compileSdk 35", "compileSdk 36", 1)
app_gradle_text = app_gradle_text.replace("targetSdk 35", "targetSdk 36", 1)
app_gradle.write_text(app_gradle_text, encoding="utf-8")

print("Android API 36 migration applied: AGP 8.9.1, Gradle 8.11.1 (official SHA-256 pinned), compileSdk 36, targetSdk 36.")


# Keep the AIM training hit area below the "hide demo target" toggle.
# The old rectangles overlapped from y=473..492, so taps on the lower part
# of that toggle were incorrectly consumed by the training area.
main_activity = ROOT / "MainActivity.kt"
main_source = main_activity.read_text(encoding="utf-8")
old_training_hitbox = "if (page == 3 && x in 230f..370f && y in 473f..550f) {"
new_training_hitbox = "if (page == 3 && x in 230f..370f && y in 493f..550f) {"
if main_source.count(old_training_hitbox) != 1:
    raise SystemExit("Patch abortado: área antiga de toque do treino AIM não encontrada exatamente uma vez.")
main_activity.write_text(main_source.replace(old_training_hitbox, new_training_hitbox, 1), encoding="utf-8")
print("AIM interaction fix applied: training hitbox no longer overlaps the hide-target toggle.")
