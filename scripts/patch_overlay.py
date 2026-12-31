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

# Keep the local training level discrete and bounded (0..4), with executable tests.
(ROOT / "TrainingLevel.kt").write_text("""package com.example.painel

internal object TrainingLevel {
    fun clamp(level: Int): Int = level.coerceIn(0, 4)

    fun targetRadius(level: Int): Float = (14f - clamp(level) * 2f).coerceAtLeast(6f)
}
""", encoding="utf-8")
(test_dir / "TrainingLevelTest.kt").write_text("""package com.example.painel

import org.junit.Assert.assertEquals
import org.junit.Test

class TrainingLevelTest {
    @Test
    fun clampsValuesToTheSupportedFiveLevels() {
        assertEquals(0, TrainingLevel.clamp(-1))
        assertEquals(0, TrainingLevel.clamp(0))
        assertEquals(1, TrainingLevel.clamp(1))
        assertEquals(2, TrainingLevel.clamp(2))
        assertEquals(3, TrainingLevel.clamp(3))
        assertEquals(4, TrainingLevel.clamp(4))
        assertEquals(4, TrainingLevel.clamp(5))
        assertEquals(4, TrainingLevel.clamp(100))
    }

    @Test
    fun higherTrainingLevelMakesTheFictionalTargetSmaller() {
        assertEquals(14f, TrainingLevel.targetRadius(0), 0.001f)
        assertEquals(12f, TrainingLevel.targetRadius(1), 0.001f)
        assertEquals(10f, TrainingLevel.targetRadius(2), 0.001f)
        assertEquals(8f, TrainingLevel.targetRadius(3), 0.001f)
        assertEquals(6f, TrainingLevel.targetRadius(4), 0.001f)
        assertEquals(6f, TrainingLevel.targetRadius(99), 0.001f)
    }
}
""", encoding="utf-8")

# Calculate local training accuracy without division-by-zero or integer overflow.
(ROOT / "TrainingStats.kt").write_text("""package com.example.painel

internal object TrainingStats {
    fun accuracyPercent(hits: Int, attempts: Int): Int {
        if (attempts <= 0) return 0
        val safeHits = hits.coerceIn(0, attempts)
        return ((safeHits.toLong() * 100L) / attempts.toLong()).toInt()
    }

    fun accuracyLabel(percent: Int): String = when (percent.coerceIn(0, 100)) {
        in 90..100 -> "EXCELENTE"
        in 75..89 -> "MUITO BOM"
        in 60..74 -> "BOM"
        in 40..59 -> "EM EVOLUÇÃO"
        else -> "INICIANTE"
    }
}
""", encoding="utf-8")
(test_dir / "TrainingStatsTest.kt").write_text("""package com.example.painel

import org.junit.Assert.assertEquals
import org.junit.Test
class TrainingStatsTest {
    @Test
    fun emptyOrInvalidAttemptsReturnZero() {
        assertEquals(0, TrainingStats.accuracyPercent(0, 0))
        assertEquals(0, TrainingStats.accuracyPercent(5, 0))
        assertEquals(0, TrainingStats.accuracyPercent(5, -2))
    }

    @Test
    fun calculatesWholeNumberAccuracy() {
        assertEquals(0, TrainingStats.accuracyPercent(0, 10))
        assertEquals(70, TrainingStats.accuracyPercent(7, 10))
        assertEquals(100, TrainingStats.accuracyPercent(10, 10))
        assertEquals(33, TrainingStats.accuracyPercent(1, 3))
    }

    @Test
    fun clampsHitsToValidAttemptRange() {
        assertEquals(0, TrainingStats.accuracyPercent(-3, 10))
        assertEquals(100, TrainingStats.accuracyPercent(15, 10))
    }

    @Test
    fun classifiesAccuracyAtEveryBoundary() {
        assertEquals("INICIANTE", TrainingStats.accuracyLabel(-1))
        assertEquals("INICIANTE", TrainingStats.accuracyLabel(39))
        assertEquals("EM EVOLUÇÃO", TrainingStats.accuracyLabel(40))
        assertEquals("EM EVOLUÇÃO", TrainingStats.accuracyLabel(59))
        assertEquals("BOM", TrainingStats.accuracyLabel(60))
        assertEquals("BOM", TrainingStats.accuracyLabel(74))
        assertEquals("MUITO BOM", TrainingStats.accuracyLabel(75))
        assertEquals("MUITO BOM", TrainingStats.accuracyLabel(89))
        assertEquals("EXCELENTE", TrainingStats.accuracyLabel(90))
        assertEquals("EXCELENTE", TrainingStats.accuracyLabel(101))
    }
}
""", encoding="utf-8")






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
        '    <string name="overlay_floating_title">07 TEAM  •  FLUTUANTE</string>\n</resources>',
        1
    )
else:
    strings_xml = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="overlay_floating_title">07 TEAM  •  FLUTUANTE</string>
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


# Add safe, configurable controls for the independent training preview.
main_activity = ROOT / "MainActivity.kt"
main_source = main_activity.read_text(encoding="utf-8")
old_cb = "onStateChanged = { enabled, intensity, fovRadius, headshotRate, chestRate, flags ->"
if main_source.count(old_cb) != 1:
    raise SystemExit("Visual patch: Activity callback mismatch.")
main_source = main_source.replace(old_cb, "onStateChanged = { enabled, intensity, fovRadius, headshotRate, chestRate, flags, visualSettings ->", 1)
flags_anchor = """        val initialFlags = flagKeys.associateWith { key ->
            prefs.getBoolean(key, key == "hide_info")
        }
"""
flags_extra = """        val initialFlags = flagKeys.associateWith { key ->
            prefs.getBoolean(key, key == "hide_info")
        }.toMutableMap().apply {
            this["aim_silent_demo"] = prefs.getBoolean("aim_silent_demo", false)
            this["aim_lock_demo"] = prefs.getBoolean("aim_lock_demo", false)
            this["esp_health"] = prefs.getBoolean("esp_health", true)
        }
        val initialVisualSettings = mapOf(
            "esp_color" to prefs.getFloat("esp_color", 0f),
            "esp_thickness" to prefs.getFloat("esp_thickness", 2f),
            "esp_position" to prefs.getFloat("esp_position", 0f),
            "fov_color" to prefs.getFloat("fov_color", 2f),
            "fov_thickness" to prefs.getFloat("fov_thickness", 2f)
        )
"""
if main_source.count(flags_anchor) != 1:
    raise SystemExit("Visual patch: Activity preferences anchor mismatch.")
main_source = main_source.replace(flags_anchor, flags_extra, 1)
main_source = main_source.replace("            initialFlags = initialFlags,\n", "            initialFlags = initialFlags,\n            initialVisualSettings = initialVisualSettings,\n", 1)
save_anchor = "                flags.forEach { (key, value) -> edit.putBoolean(key, value) }\n                edit.apply()\n"
if main_source.count(save_anchor) != 1:
    raise SystemExit("Visual patch: Activity save anchor mismatch.")
main_source = main_source.replace(save_anchor, "                flags.forEach { (key, value) -> edit.putBoolean(key, value) }\n                visualSettings.forEach { (key, value) -> edit.putFloat(key, value) }\n                edit.apply()\n", 1)
main_activity.write_text(main_source, encoding="utf-8")

service_source = target.read_text(encoding="utf-8")
old_service_cb = "onStateChanged = { enabled, intensity, fov, headshot, chest, updatedFlags ->"
if service_source.count(old_service_cb) != 1:
    raise SystemExit("Visual patch: service callback mismatch.")
service_source = service_source.replace(old_service_cb, "onStateChanged = { enabled, intensity, fov, headshot, chest, updatedFlags, visualSettings ->", 1)
service_flags_anchor = '        val flags = flagKeys.associateWith { key -> prefs.getBoolean(key, key == "hide_info") }\n'
service_flags_extra = """        val flags = flagKeys.associateWith { key -> prefs.getBoolean(key, key == "hide_info") }.toMutableMap().apply {
            this["aim_silent_demo"] = prefs.getBoolean("aim_silent_demo", false)
            this["aim_lock_demo"] = prefs.getBoolean("aim_lock_demo", false)
            this["esp_health"] = prefs.getBoolean("esp_health", true)
        }
        val initialVisualSettings = mapOf(
            "esp_color" to prefs.getFloat("esp_color", 0f),
            "esp_thickness" to prefs.getFloat("esp_thickness", 2f),
            "esp_position" to prefs.getFloat("esp_position", 0f),
            "fov_color" to prefs.getFloat("fov_color", 2f),
            "fov_thickness" to prefs.getFloat("fov_thickness", 2f)
        )
"""
if service_source.count(service_flags_anchor) != 1:
    raise SystemExit("Visual patch: service preferences anchor mismatch.")
service_source = service_source.replace(service_flags_anchor, service_flags_extra, 1)
service_source = service_source.replace("            initialFlags = flags,\n", "            initialFlags = flags,\n            initialVisualSettings = initialVisualSettings,\n", 1)
service_save_anchor = "                updatedFlags.forEach { (key, value) -> edit.putBoolean(key, value) }\n                edit.apply()\n"
if service_source.count(service_save_anchor) != 1:
    raise SystemExit("Visual patch: service save anchor mismatch.")
service_source = service_source.replace(service_save_anchor, "                updatedFlags.forEach { (key, value) -> edit.putBoolean(key, value) }\n                visualSettings.forEach { (key, value) -> edit.putFloat(key, value) }\n                edit.apply()\n", 1)
target.write_text(service_source, encoding="utf-8")

main_source = main_activity.read_text(encoding="utf-8")
main_source = main_source.replace(
    "    initialFlags: Map<String, Boolean>,\n    displayRefreshRateHz: Int,",
    "    initialFlags: Map<String, Boolean>,\n    initialVisualSettings: Map<String, Float>,\n    displayRefreshRateHz: Int,", 1)
main_source = main_source.replace(
    "private val onStateChanged: (Boolean, Float, Float, Float, Float, Map<String, Boolean>) -> Unit",
    "private val onStateChanged: (Boolean, Float, Float, Float, Float, Map<String, Boolean>, Map<String, Float>) -> Unit", 1)
main_source = main_source.replace(
    "    private val flags = initialFlags.toMutableMap()\n",
    "    private val flags = initialFlags.toMutableMap()\n    private val visualSettings = initialVisualSettings.toMutableMap()\n", 1)
main_source = main_source.replace(
    "    private var headshotRate = initialHeadshotRate.coerceIn(0f, 100f)",
    "    private var headshotRate = initialHeadshotRate.coerceIn(0f, 100f)", 1)
helper_anchor = "    private fun flag(key: String) = flags[key] == true\n"
helper_code = helper_anchor + """    private fun setFlag(key: String) {
        flags[key] = !flag(key)
        saveState()
        invalidate()
    }
    private fun visual(key: String, fallback: Float) = visualSettings[key] ?: fallback
    private fun paletteColor(index: Float): Int = when (index.toInt()) {
        0 -> 0xFFE53945.toInt()
        1 -> 0xFFFFD54F.toInt()
        2 -> 0xFF40C4FF.toInt()
        3 -> 0xFF69F0AE.toInt()
        4 -> 0xFF42A5F5.toInt()
        5 -> 0xFFAB47BC.toInt()
        6 -> 0xFFFF8A65.toInt()
        else -> 0xFFF4F4F5.toInt()
    }
    private fun setVisual(key: String, value: Float) {
        visualSettings[key] = value
        saveState()
        invalidate()
    }
    private fun setChestTrainingLevel(level: Int) {
        chestRate = TrainingLevel.clamp(level).toFloat()
        saveState()
        invalidate()
    }
    private fun trainingTargetRadius(): Float = TrainingLevel.targetRadius(chestRate.toInt())
"""
if main_source.count(helper_anchor) != 1:
    raise SystemExit("Visual patch: PanelView helper anchor mismatch.")
main_source = main_source.replace(helper_anchor, helper_code, 1)

if main_source.count("if (sqrt(dx * dx + dy * dy) <= 20f) {") != 1:
    raise SystemExit("Visual patch: training hit radius mismatch.")
main_source = main_source.replace("if (sqrt(dx * dx + dy * dy) <= 20f) {", "if (sqrt(dx * dx + dy * dy) <= (trainingTargetRadius() + 1f + headshotRate * 0.02f + intensity * 0.01f)) {", 1)

# Editable ESP palette, stroke, and four line alignments in the local sample scene.
esp_start = main_source.index("    private fun drawEsp(c: Canvas) {")
esp_end = main_source.index("\n    private fun drawAim(c: Canvas) {", esp_start)
esp_code = """    private fun drawEsp(c: Canvas) {
        section(c, "ESP • DEMONSTRAÇÃO LOCAL", 108f, 180f)
        round(c, 108f, 198f, 378f, 390f, card, 14f)
        toggleRow(c, "ESP LINHA", "esp_line", 222f, 122f)
        toggleRow(c, "ESP VIDA", "esp_health", 264f, 122f)
        toggleRow(c, "ESP DISTÂNCIA", "esp_distance", 306f, 122f)
        toggleRow(c, "ESP NOME", "esp_name", 348f, 122f)
        text(c, "COR", 112f, 414f, 7.5f, white, true)
        (0..7).forEach { index ->
            p.color = paletteColor(index.toFloat())
            c.drawCircle(154f + index * 27f, 410f, 6f, p)
            if (visual("esp_color", 0f).toInt() == index) {
                p.color = white
                p.style = Paint.Style.STROKE
                p.strokeWidth = 1.3f
                c.drawCircle(154f + index * 27f, 410f, 8.5f, p)
                p.style = Paint.Style.FILL
            }
        }
        text(c, "ESPESSURA  " + visual("esp_thickness", 2f).toInt(), 112f, 445f, 7.5f, white)
        slider(c, 122f, 462f, 362f, ((visual("esp_thickness", 2f) - 1f) / 5f) * 100f)
        text(c, "POSIÇÃO DA LINHA", 112f, 488f, 7.5f, white, true)
        val labels = listOf("BAIXO", "CENTRO", "LADO", "RETA")
        val pos = visual("esp_position", 0f).toInt().coerceIn(0, 3)
        labels.forEachIndexed { index, label ->
            val left = 112f + index * 66f
            round(c, left, 497f, left + 60f, 520f, if (pos == index) red else line, 6f)
            centered(c, label, left + 30f, 512f, 6.2f, white, true)
        }
        section(c, "PRÉVIA AJUSTÁVEL • ALVO FICTÍCIO", 108f, 548f)
        round(c, 108f, 558f, 378f, 650f, card, 12f)
        if (flag("hide_demo_target")) {
            centered(c, "ALVO DE TESTE OCULTO", 243f, 610f, 8f, muted)
            return
        }
        val color = paletteColor(visual("esp_color", 0f))
        val width = visual("esp_thickness", 2f).coerceIn(1f, 6f)
        if (flag("esp_line")) {
            p.color = color
            p.strokeWidth = width
            when (pos) {
                0 -> c.drawLine(243f, 646f, 243f, 610f, p)
                1 -> c.drawLine(243f, 625f, 243f, 585f, p)
                2 -> c.drawLine(120f, 612f, 208f, 612f, p)
                else -> c.drawLine(120f, 612f, 330f, 612f, p)
            }
        }
        if (flag("esp_health")) {
            val healthLeft = 278f
            val healthTop = 572f
            val healthWidth = 76f
            round(c, healthLeft, healthTop, healthLeft + healthWidth, healthTop + 7f, line, 3f)
            round(c, healthLeft, healthTop, healthLeft + healthWidth * 0.75f, healthTop + 7f, 0xFF69F0AE.toInt(), 3f)
            text(c, "VIDA 75% (fictícia)", healthLeft, healthTop + 19f, 6.5f, white, false)
        }
        if (flag("esp_name") && !flag("hide_info")) text(c, "ALVO DEMO", 278f, 594f, 7f, white, false)
        else if (flag("esp_name")) text(c, "NOME OCULTO", 278f, 594f, 7f, white, false)
        if (flag("esp_distance")) text(c, "12 m (fictício)", 278f, 610f, 7f, white, false)
        if (!flag("esp_line") && !flag("esp_health") && !flag("esp_name") && !flag("esp_distance")) {
            centered(c, "Ative uma opção para ver a prévia", 243f, 610f, 7.5f, muted)
        }
    }
"""
main_source = main_source[:esp_start] + esp_code + main_source[esp_end:]

# Replace the old FOV/contrast controls block without embedding Kotlin string interpolation.
fov_start = main_source.index('        text(c, "FOV Radius • DEMO"')
fov_end_marker = '        pill(c, 282f, 464f, flag("hide_demo_target"), "ON", "OFF")'
fov_end = main_source.index(fov_end_marker, fov_start) + len(fov_end_marker)
fov_code = """        toggleRow(c, "AIM SILENT", "aim_silent_demo", 320f, 88f)
        toggleRow(c, "AIM LOCK", "aim_lock_demo", 360f, 88f)
        text(c, "SIMULAÇÃO LOCAL • NÃO CONTROLA O JOGO", 88f, 400f, 5.8f, muted)
        text(c, "FOV Radius • PRÉVIA LOCAL", 234f, 350f, 7.5f, white)
        text(c, fovRadius.toInt().toString(), 342f, 350f, 7.5f, red, true)
        slider(c, 234f, 362f, 360f, fovRadius / 3.6f)
        text(c, "COR DO FOV", 234f, 390f, 7.2f, white)
        (0..7).forEach { index ->
            p.color = paletteColor(index.toFloat())
            c.drawCircle(246f + index * 16f, 405f, 5f, p)
            if (visual("fov_color", 2f).toInt() == index) {
                p.color = white
                p.style = Paint.Style.STROKE
                p.strokeWidth = 1f
                c.drawCircle(246f + index * 16f, 405f, 7.5f, p)
                p.style = Paint.Style.FILL
            }
        }
        text(c, "ESPESSURA  " + visual("fov_thickness", 2f).toInt(), 234f, 430f, 7.2f, white)
        slider(c, 234f, 442f, 360f, ((visual("fov_thickness", 2f) - 1f) / 5f) * 100f)
        text(c, "Ocultar alvo de teste", 234f, 475f, 7.2f, white)
        pill(c, 282f, 484f, flag("hide_demo_target"), "ON", "OFF")"""
main_source = main_source[:fov_start] + fov_code + main_source[fov_end:]

# Add the 15%-100% training precision slider to the left-hand training card.
stats_start = main_source.index('        text(c, if (trainingLastMs > 0L)', main_source.index("    private fun drawAim(c: Canvas) {"))
stats_end_marker = '        text(c, trainingMessage.take(23), 88f, 533f, 6.2f, muted)'
stats_end = main_source.index(stats_end_marker, stats_start) + len(stats_end_marker)
stats_code = """        text(c, if (trainingLastMs > 0L) "Reação: " + trainingLastMs + " ms" else "Reação: --", 88f, 454f, 7.2f, white)
        text(c, "PRECISÃO DO TREINO", 88f, 480f, 7.0f, white, true)
        text(c, headshotRate.toInt().toString() + "%", 174f, 480f, 7.0f, red, true)
        slider(c, 88f, 496f, 206f, headshotRate)
        text(c, "0%  —  100%", 88f, 514f, 6.3f, muted)
        text(c, if (attempts > 0) "Acertos " + trainingHits + " • Erros " + trainingMisses + " • " + TrainingStats.accuracyPercent(trainingHits, attempts) + "% • " + TrainingStats.accuracyLabel(TrainingStats.accuracyPercent(trainingHits, attempts)) else "Treino de alvo fictício • 0% • INICIANTE", 88f, 533f, 6.0f, muted)
        text(c, "SENSIBILIDADE DO TREINO", 88f, 540f, 6.8f, white, true)
        text(c, intensity.toInt().toString() + "%", 174f, 540f, 6.8f, red, true)
        slider(c, 88f, 554f, 206f, intensity)
        text(c, "NÍVEL DO TREINO (0–4)", 88f, 578f, 6.8f, white, true)
        (0..4).forEach { level ->
            val left = 88f + level * 24f
            round(c, left, 584f, left + 20f, 606f, if (TrainingLevel.clamp(chestRate.toInt()) == level) red else line, 6f)
            centered(c, level.toString(), left + 10f, 599f, 7f, white, true)
        }"""
main_source = main_source[:stats_start] + stats_code + main_source[stats_end:]

old_preview = """            p.color = if (flag("visual_assist")) red else muted
            p.style = Paint.Style.STROKE
            p.strokeWidth = 1.5f
            c.drawCircle(298f, 510f, 18f, p)
            c.drawLine(274f, 510f, 322f, 510f, p)
            c.drawLine(298f, 486f, 298f, 534f, p)
"""
new_preview = """            p.color = paletteColor(visual("fov_color", 2f))
            p.style = Paint.Style.STROKE
            p.strokeWidth = visual("fov_thickness", 2f).coerceIn(1f, 6f)
            val previewRadius = 8f + (fovRadius / 360f) * 28f
            c.drawCircle(298f, 520f, previewRadius, p)
            c.drawLine(298f - previewRadius - 5f, 520f, 298f - previewRadius + 5f, 520f, p)
            c.drawLine(298f, 520f - previewRadius - 5f, 298f, 520f - previewRadius + 5f, p)
"""
if main_source.count(old_preview) != 1:
    raise SystemExit("Visual patch: FOV preview circle mismatch.")
main_source = main_source.replace(old_preview, new_preview, 1)

touch_anchor = """                if (page == 3 && x in 230f..370f && y in 493f..550f) {
                    tapTrainingArea(x, y)
                    return true
                }
"""
touch_code = touch_anchor + """                if (page == 3 && x in 88f..206f && y in 304f..344f) {
                    setFlag("aim_silent_demo")
                    return true
                }
                if (page == 3 && x in 88f..206f && y in 344f..384f) {
                    setFlag("aim_lock_demo")
                    return true
                }
                if (page == 3 && x in 88f..206f && y in 486f..506f) {
                    sliderTarget = "headshot_rate"
                    dragging = true
                    updateSlider(x)
                    return true
                }
                if (page == 3 && x in 88f..206f && y in 544f..566f) {
                    sliderTarget = "aim_training_sensitivity"
                    dragging = true
                    updateSlider(x)
                    return true
                }
                if (page == 3 && x in 88f..206f && y in 582f..608f) {
                    val selected = (((x - 88f) / 24f).toInt()).coerceIn(0, 4)
                    setChestTrainingLevel(selected)
                    return true
                }
                if (page == 2 && y in 398f..422f && x in 140f..355f) {
                    val selected = (((x - 154f) / 27f).roundToInt()).coerceIn(0, 7)
                    setVisual("esp_color", selected.toFloat())
                    return true
                }
                if (page == 2 && x in 122f..362f && y in 452f..472f) {
                    sliderTarget = "esp_thickness"
                    dragging = true
                    updateSlider(x)
                    return true
                }
                if (page == 2 && x in 112f..376f && y in 494f..522f) {
                    val selected = (((x - 112f) / 66f).toInt()).coerceIn(0, 3)
                    setVisual("esp_position", selected.toFloat())
                    return true
                }
                if (page == 3 && x in 238f..365f && y in 394f..416f) {
                    val selected = (((x - 246f) / 16f).roundToInt()).coerceIn(0, 7)
                    setVisual("fov_color", selected.toFloat())
                    return true
                }
"""
if main_source.count(touch_anchor) != 1:
    raise SystemExit("Visual patch: touch insertion anchor mismatch.")
main_source = main_source.replace(touch_anchor, touch_code, 1)

old_route = """                    sliderTarget = when {
                        x in 234f..370f && y in 350f..374f -> "fov_radius"
                        else -> ""
                    }
"""
new_route = """                    sliderTarget = when {
                        x in 234f..370f && y in 350f..374f -> "fov_radius"
                        x in 234f..370f && y in 430f..452f -> "fov_thickness"
                        else -> ""
                    }
"""
if main_source.count(old_route) != 1:
    raise SystemExit("Visual patch: slider routing mismatch.")
main_source = main_source.replace(old_route, new_route, 1)

old_esp_rows = """                        y in 212f..252f -> "esp_line"
                        y in 256f..296f -> "esp_box"
                        y in 300f..340f -> "esp_distance"
                        y in 344f..384f -> "esp_name"
"""
new_esp_rows = """                        y in 202f..242f -> "esp_line"
                        y in 244f..284f -> "esp_health"
                        y in 286f..326f -> "esp_distance"
                        y in 328f..368f -> "esp_name"
"""
if main_source.count(old_esp_rows) != 1:
    raise SystemExit("Visual patch: ESP row hitboxes mismatch.")
main_source = main_source.replace(old_esp_rows, new_esp_rows, 1)

old_limits = """        val left = when (sliderTarget) {
            "intensity" -> 122f
            "headshot_rate", "chest_rate" -> 88f
            else -> 234f
        }
        val right = when (sliderTarget) {
            "intensity" -> 362f
            "headshot_rate", "chest_rate" -> 206f
            else -> 360f
        }
"""
new_limits = """        val left = when (sliderTarget) {
            "intensity" -> 122f
            "headshot_rate", "chest_rate", "aim_training_sensitivity" -> 88f
            "esp_thickness" -> 122f
            else -> 234f
        }
        val right = when (sliderTarget) {
            "intensity" -> 362f
            "headshot_rate", "chest_rate", "aim_training_sensitivity" -> 206f
            "esp_thickness" -> 362f
            else -> 360f
        }
"""
if main_source.count(old_limits) != 1:
    raise SystemExit("Visual patch: slider bounds mismatch.")
main_source = main_source.replace(old_limits, new_limits, 1)

old_update = """        when (sliderTarget) {
            "fov_radius" -> fovRadius = percent * 3.6f
            "headshot_rate" -> headshotRate = percent
            "chest_rate" -> chestRate = percent
            else -> intensity = percent
        }
"""
new_update = """        when (sliderTarget) {
            "fov_radius" -> fovRadius = percent * 3.6f
            "headshot_rate" -> headshotRate = percent
            "chest_rate" -> chestRate = percent
            "aim_training_sensitivity" -> intensity = percent
            "esp_thickness" -> visualSettings["esp_thickness"] = 1f + percent * 0.05f
            "fov_thickness" -> visualSettings["fov_thickness"] = 1f + percent * 0.05f
            else -> intensity = percent
        }
"""
if main_source.count(old_update) != 1:
    raise SystemExit("Visual patch: slider value mapping mismatch.")
main_source = main_source.replace(old_update, new_update, 1)
main_source = main_source.replace(
    "        onStateChanged(enabled, intensity, fovRadius, headshotRate, chestRate, flags.toMap())",
    "        onStateChanged(enabled, intensity, fovRadius, headshotRate, chestRate, flags.toMap(), visualSettings.toMap())", 1)
main_activity.write_text(main_source, encoding="utf-8")
print("Added local training percentage, FOV color/thickness, ESP color/thickness/position, and persistent settings.")

# Final review fixes for the local 0..4 training control and preview behavior.
main_source = main_activity.read_text(encoding="utf-8")
migration_anchor = """        if (prefs.getInt("panel_schema_version", 0) < 10) {
            prefs.edit()
                .putFloat("fov_radius", 360f)
                .putInt("panel_schema_version", 10)
                .apply()
        }
"""
migration = migration_anchor + """        if (prefs.getInt("panel_schema_version", 0) < 11) {
            val storedChestLevel = prefs.getFloat("chest_rate", 2f)
            val normalizedChestLevel = if (storedChestLevel in 0f..4f) {
                TrainingLevel.clamp(storedChestLevel.toInt()).toFloat()
            } else {
                2f
            }
            prefs.edit()
                .putFloat("chest_rate", normalizedChestLevel)
                .putInt("panel_schema_version", 11)
                .apply()
        }
"""
if main_source.count(migration_anchor) != 1:
    raise SystemExit("Final review: schema migration anchor mismatch.")
main_source = main_source.replace(migration_anchor, migration, 1)
if main_source.count('initialChestRate = prefs.getFloat("chest_rate", 45f),') != 1:
    raise SystemExit("Final review: Activity chest default mismatch.")
main_source = main_source.replace('initialChestRate = prefs.getFloat("chest_rate", 45f),',
                                  'initialChestRate = prefs.getFloat("chest_rate", 2f),', 1)
if main_source.count('private var chestRate = initialChestRate.coerceIn(0f, 100f)') != 1:
    raise SystemExit("Final review: PanelView chest state mismatch.")
main_source = main_source.replace('private var chestRate = initialChestRate.coerceIn(0f, 100f)',
                                  'private var chestRate = TrainingLevel.clamp(initialChestRate.toInt()).toFloat()', 1)
# The visual-assist switch must visibly affect only the local FOV preview.
if main_source.count('p.color = paletteColor(visual("fov_color", 2f))') != 1:
    raise SystemExit("Final review: local FOV preview color anchor mismatch.")
main_source = main_source.replace('p.color = paletteColor(visual("fov_color", 2f))',
                                  'p.color = if (flag("visual_assist")) red else paletteColor(visual("fov_color", 2f))', 1)
# The level changes only the radius of the fictional offline training target.
if main_source.count('c.drawCircle(trainingTargetX, trainingTargetY, 12f, p)') != 1:
    raise SystemExit("Final review: fictional target draw anchor mismatch.")
main_source = main_source.replace('c.drawCircle(trainingTargetX, trainingTargetY, 12f, p)',
                                  'c.drawCircle(trainingTargetX, trainingTargetY, trainingTargetRadius(), p)', 1)
# Keep the full target inside its tappable preview area and move its caption below it.
if main_source.count('trainingTargetY = 493f + Random.nextFloat() * 35f') != 1:
    raise SystemExit("Final review: training target Y range mismatch.")
main_source = main_source.replace('trainingTargetY = 493f + Random.nextFloat() * 35f',
                                  'trainingTargetY = 507f + Random.nextFloat() * 28f', 1)
old_target_caption = 'text(c, if (flag("hide_demo_target")) "ALVO OCULTO" else "TOQUE NO ALVO", 234f, 535f, 6.5f, muted)'
new_target_caption = 'text(c, if (flag("hide_demo_target")) "ALVO OCULTO" else "TOQUE NO ALVO", 234f, 565f, 6.5f, muted)'
if main_source.count(old_target_caption) != 1:
    raise SystemExit("Final review: target caption anchor mismatch.")
main_source = main_source.replace(old_target_caption, new_target_caption, 1)
# Keep both AIM cards inside the 610dp maximum content viewport.
for old, new in [
    ('round(c, 78f, 292f, 216f, 540f, 0xFF111116.toInt(), 13f)',
     'round(c, 78f, 292f, 216f, 610f, 0xFF111116.toInt(), 13f)'),
    ('round(c, 224f, 292f, 370f, 540f, 0xFF111116.toInt(), 13f)',
     'round(c, 224f, 292f, 370f, 610f, 0xFF111116.toInt(), 13f)')
]:
    if main_source.count(old) != 1:
        raise SystemExit("Final review: AIM card boundary mismatch.")
    main_source = main_source.replace(old, new, 1)
main_activity.write_text(main_source, encoding="utf-8")

service_source = target.read_text(encoding="utf-8")
if service_source.count('initialChestRate = prefs.getFloat("chest_rate", 45f),') != 1:
    raise SystemExit("Final review: Service chest default mismatch.")
service_source = service_source.replace('initialChestRate = prefs.getFloat("chest_rate", 45f),',
                                        'initialChestRate = prefs.getFloat("chest_rate", 2f),', 1)
target.write_text(service_source, encoding="utf-8")
print("Final review fixes applied: migrate chest level to 0..4, apply level to the fictional target radius, show visual-assist preview, and contain AIM controls within their cards.")
 
# Keep the ESP demo preview inside the compact overlay's vertical viewport.
# The previous card ended at y=650 while the responsive content cap is 610dp.
main_source = main_activity.read_text(encoding="utf-8")
esp_layout_replacements = [
    ('section(c, "PRÉVIA AJUSTÁVEL • ALVO FICTÍCIO", 108f, 548f)',
     'section(c, "PRÉVIA AJUSTÁVEL • ALVO FICTÍCIO", 108f, 526f)'),
    ('round(c, 108f, 558f, 378f, 650f, card, 12f)',
     'round(c, 108f, 536f, 378f, 610f, card, 12f)'),
    ('centered(c, "ALVO DE TESTE OCULTO", 243f, 610f, 8f, muted)',
     'centered(c, "ALVO DE TESTE OCULTO", 243f, 576f, 8f, muted)'),
    ('c.drawLine(243f, 646f, 243f, 610f, p)',
     'c.drawLine(243f, 604f, 243f, 558f, p)'),
    ('c.drawLine(243f, 625f, 243f, 585f, p)',
     'c.drawLine(243f, 588f, 243f, 550f, p)'),
    ('c.drawLine(120f, 612f, 208f, 612f, p)',
     'c.drawLine(120f, 574f, 208f, 574f, p)'),
    ('c.drawLine(120f, 612f, 330f, 612f, p)',
     'c.drawLine(120f, 574f, 330f, 574f, p)'),
    ('text(c, "ALVO DEMO", 278f, 594f, 7f, white, false)',
     'text(c, "ALVO DEMO", 278f, 568f, 7f, white, false)'),
    ('text(c, "NOME OCULTO", 278f, 594f, 7f, white, false)',
     'text(c, "NOME OCULTO", 278f, 568f, 7f, white, false)'),
    ('text(c, "12 m (fictício)", 278f, 610f, 7f, white, false)',
     'text(c, "12 m (fictício)", 278f, 584f, 7f, white, false)'),
    ('centered(c, "Ative uma opção para ver a prévia", 243f, 610f, 7.5f, muted)',
     'centered(c, "Ative uma opção para ver a prévia", 243f, 576f, 7.5f, muted)'),
]
for old, new in esp_layout_replacements:
    if main_source.count(old) != 1:
        raise SystemExit("ESP layout correction aborted: expected drawing anchor not found exactly once: " + old)
    main_source = main_source.replace(old, new, 1)
main_activity.write_text(main_source, encoding="utf-8")
print("ESP preview layout corrected: preview card and all demo marks fit within y=610dp.")

# Release metadata is the single source of truth for Android and the visible panel label.
release_file = Path("release.properties")
if not release_file.is_file():
    raise SystemExit("Release validation failed: release.properties is missing.")
release_values = {}
for line in release_file.read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        key, value = line.split("=", 1)
        release_values[key.strip()] = value.strip()
release_version = release_values.get("versionName", "")
release_code_text = release_values.get("versionCode", "")
if not release_version or not release_code_text.isdigit():
    raise SystemExit("Release validation failed: versionName/versionCode are invalid.")
release_code = int(release_code_text)
if not release_version.startswith("1.") or release_code < 28:
    raise SystemExit("Release validation failed: expected a new 1.2.x release with versionCode >= 28.")

app_gradle = ROOT.parents[5] / "build.gradle"
app_gradle_text = app_gradle.read_text(encoding="utf-8")
if app_gradle_text.count("versionCode 23") != 1 or app_gradle_text.count("versionName '1.2.11'") != 1:
    raise SystemExit("Version bump aborted: expected source archive v1.2.11 / code 23 exactly once.")
app_gradle_text = app_gradle_text.replace("versionCode 23", f"versionCode {release_code}", 1)
app_gradle_text = app_gradle_text.replace("versionName '1.2.11'", f"versionName '{release_version}'", 1)
if app_gradle_text.count("applicationId 'com.example.painel'") != 1:
    raise SystemExit("Application ID patch aborted: expected original app ID exactly once.")
app_gradle_text = app_gradle_text.replace("applicationId 'com.example.painel'", "applicationId 'com.darkteam.seventeam'", 1)
app_gradle.write_text(app_gradle_text, encoding="utf-8")

main_source = main_activity.read_text(encoding="utf-8")
old_version_label = 'text(c, "PREMIUM PANEL  •  1.2.11", 24f, 57f, 9f, muted)'
new_version_label = f'text(c, "07 TEAM  •  {release_version}", 24f, 57f, 9f, muted)'
if main_source.count(old_version_label) != 1:
    raise SystemExit("Version bump aborted: panel version label mismatch.")
main_activity.write_text(main_source.replace(old_version_label, new_version_label, 1), encoding="utf-8")
print(f"App version bumped to {release_version} (versionCode {release_code}); release.properties is authoritative.")


# Fail the build if the safe visual/training controls lose their wiring.
# These assertions validate the generated source after every patch application.
main_source = main_activity.read_text(encoding="utf-8")
service_source = target.read_text(encoding="utf-8")
app_gradle_text = (ROOT.parents[5] / "build.gradle").read_text(encoding="utf-8")
if f"versionCode {release_code}" not in app_gradle_text or f"versionName '{release_version}'" not in app_gradle_text:
    raise SystemExit("Post-patch validation failed: APK Gradle version does not match release.properties.")
if "applicationId 'com.darkteam.seventeam'" not in app_gradle_text:
    raise SystemExit("Post-patch validation failed: 07 Team applicationId is not isolated from Dark Team.")
if new_version_label not in main_source:
    raise SystemExit("Post-patch validation failed: visible panel version label does not match release.properties.")
if 'round(c, 78f, 292f, 216f, 610f, 0xFF111116.toInt(), 13f)' not in main_source or 'round(c, 224f, 292f, 370f, 610f, 0xFF111116.toInt(), 13f)' not in main_source:
    raise SystemExit("Post-patch validation failed: AIM cards exceed the 610dp content viewport.")
if 'round(c, 78f, 292f, 216f, 620f, 0xFF111116.toInt(), 13f)' in main_source or 'round(c, 224f, 292f, 370f, 620f, 0xFF111116.toInt(), 13f)' in main_source:
    raise SystemExit("Post-patch validation failed: legacy oversized AIM card boundary remains.")

required_main_markers = {
    "Aim Silent local demo toggle": 'toggleRow(c, "AIM SILENT", "aim_silent_demo", 320f, 88f)',
    "Aim Silent local state persistence": 'this["aim_silent_demo"] = prefs.getBoolean("aim_silent_demo", false)',
    "Aim Silent local touch action": 'setFlag("aim_silent_demo")',
    "Aim Lock local demo toggle": 'toggleRow(c, "AIM LOCK", "aim_lock_demo", 360f, 88f)',
    "Aim Lock local state persistence": 'this["aim_lock_demo"] = prefs.getBoolean("aim_lock_demo", false)',
    "Aim Lock local touch action": 'setFlag("aim_lock_demo")',
    "local ESP preview renderer": "private fun drawEsp(c: Canvas)",
    "ESP line control": '"esp_line"',
    "ESP health control": '"esp_health"',
    "ESP health preview": 'if (flag("esp_health")) {',
    "ESP health preference": 'this["esp_health"] = prefs.getBoolean("esp_health", true)',
    "ESP distance control": '"esp_distance"',
    "ESP name control": '"esp_name"',
    "ESP color persistence": '"esp_color" to prefs.getFloat',
    "ESP thickness persistence": '"esp_thickness" to prefs.getFloat',
    "ESP position persistence": '"esp_position" to prefs.getFloat',
    "FOV color persistence": '"fov_color" to prefs.getFloat',
    "FOV thickness persistence": '"fov_thickness" to prefs.getFloat',
    "training sensitivity input": '"aim_training_sensitivity"',
    "training level selector": "setChestTrainingLevel(selected)",
    "training accuracy percentage": "TrainingStats.accuracyPercent(trainingHits, attempts)",
    "training performance classification": "TrainingStats.accuracyLabel(TrainingStats.accuracyPercent(trainingHits, attempts))",
    "fictional target radius": "trainingTargetRadius()",
    "settings callback persistence": "visualSettings.forEach { (key, value) -> edit.putFloat(key, value) }",
}
missing = [label for label, marker in required_main_markers.items() if marker not in main_source]
if missing:
    raise SystemExit("Post-patch validation failed; missing UI wiring: " + ", ".join(missing))

if "initialVisualSettings = initialVisualSettings" not in main_source:
    raise SystemExit("Post-patch validation failed: Activity visual settings are not passed to PanelView.")
if "initialVisualSettings = initialVisualSettings" not in service_source:
    raise SystemExit("Post-patch validation failed: overlay service visual settings are not passed to PanelView.")
if "onStateChanged = { enabled, intensity, fov, headshot, chest, updatedFlags, visualSettings ->" not in service_source:
    raise SystemExit("Post-patch validation failed: overlay service callback does not include visual settings.")
if "getLaunchIntentForPackage(freeFirePackage)" not in service_source:
    raise SystemExit("Post-patch validation failed: official game launcher intent is missing.")

# Reject implementation primitives associated with injection, process memory access,
# or dynamic code loading. The app remains a standalone companion overlay.
forbidden_markers = (
    "DexClassLoader",
    "InMemoryDexClassLoader",
    "ptrace(",
    "/proc/self/mem",
    "Memory.write",
    "Memory.read",
    "Runtime.getRuntime().exec",
    "ProcessBuilder(",
)
combined_source = main_source + "\n" + service_source
present_forbidden = [marker for marker in forbidden_markers if marker in combined_source]
if present_forbidden:
    raise SystemExit("Safety validation failed; forbidden implementation marker found: " + ", ".join(present_forbidden))

print("Post-patch validation passed: 07 Team branding, ESP/FOV/training demo controls, preference wiring, official launcher, and standalone-overlay safety markers.")

# Normalize persisted visual settings at both load and edit boundaries.
# This prevents malformed or legacy preference values from escaping the UI ranges.
visual_helper = ROOT / "VisualSetting.kt"
visual_helper.write_text("""package com.example.painel

internal object VisualSetting {
    fun normalize(key: String, value: Float): Float {
        if (!value.isFinite()) return defaultValue(key)
        return when (key) {
            "esp_color", "fov_color" -> value.toInt().coerceIn(0, 7).toFloat()
            "esp_thickness", "fov_thickness" -> value.coerceIn(1f, 6f)
            "esp_position" -> value.toInt().coerceIn(0, 3).toFloat()
            else -> value
        }
    }

    private fun defaultValue(key: String): Float = when (key) {
        "esp_color" -> 0f
        "fov_color" -> 2f
        "esp_thickness", "fov_thickness" -> 2f
        "esp_position" -> 0f
        else -> 0f
    }
}
""", encoding="utf-8")

main_source = main_activity.read_text(encoding="utf-8")
old_state = "    private val visualSettings = initialVisualSettings.toMutableMap()"
new_state = "    private val visualSettings = initialVisualSettings.mapValues { (key, value) -> VisualSetting.normalize(key, value) }.toMutableMap()"
if main_source.count(old_state) != 1:
    raise SystemExit("Visual settings hardening aborted: initial state anchor mismatch.")
main_source = main_source.replace(old_state, new_state, 1)
old_set = "        visualSettings[key] = value"
new_set = "        visualSettings[key] = VisualSetting.normalize(key, value)"
if main_source.count(old_set) != 1:
    raise SystemExit("Visual settings hardening aborted: update anchor mismatch.")
main_source = main_source.replace(old_set, new_set, 1)
main_activity.write_text(main_source, encoding="utf-8")

(test_dir / "VisualSettingTest.kt").write_text("""package com.example.painel

import org.junit.Assert.assertEquals
import org.junit.Test

class VisualSettingTest {
    @Test
    fun colorIndexesStayInsideTheEightColorPalette() {
        assertEquals(0f, VisualSetting.normalize("esp_color", -5f), 0.001f)
        assertEquals(7f, VisualSetting.normalize("esp_color", 99f), 0.001f)
        assertEquals(0f, VisualSetting.normalize("fov_color", 0f), 0.001f)
        assertEquals(7f, VisualSetting.normalize("fov_color", 7f), 0.001f)
    }

    @Test
    fun strokeThicknessStaysInsideTheSupportedRange() {
        assertEquals(1f, VisualSetting.normalize("esp_thickness", -1f), 0.001f)
        assertEquals(6f, VisualSetting.normalize("esp_thickness", 99f), 0.001f)
        assertEquals(2f, VisualSetting.normalize("fov_thickness", 2f), 0.001f)
    }

    @Test
    fun linePositionStaysInsideFourLayouts() {
        assertEquals(0f, VisualSetting.normalize("esp_position", -1f), 0.001f)
        assertEquals(3f, VisualSetting.normalize("esp_position", 8f), 0.001f)
    }

    @Test
    fun nonFiniteValuesUseSafeDefaults() {
        assertEquals(0f, VisualSetting.normalize("esp_color", Float.NaN), 0.001f)
        assertEquals(2f, VisualSetting.normalize("fov_color", Float.POSITIVE_INFINITY), 0.001f)
        assertEquals(2f, VisualSetting.normalize("esp_thickness", Float.NEGATIVE_INFINITY), 0.001f)
    }
}
""", encoding="utf-8")

if "VisualSetting.normalize(key, value)" not in main_source:
    raise SystemExit("Visual settings hardening failed post-check.")
print("Visual settings hardening applied: persisted and edited values are normalized, with unit tests for bounds and non-finite values.")


# Install the screenshot-based 07 Kernel entry screens as the Android launcher.
# The license field is a local UI demonstration only; no remote license service is impersonated.
screens = ROOT / "KernelScreens.kt"
screens.write_text(r'''package com.example.painel

import android.app.Activity
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import android.view.Gravity
import android.view.View
import android.view.WindowManager
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast

private object KernelUi {
    val bg = Color.rgb(13, 14, 17)
    val panel = Color.rgb(29, 30, 34)
    val red = Color.rgb(190, 28, 42)
    val white = Color.rgb(248, 248, 248)
    val muted = Color.rgb(185, 188, 194)
    fun shape(color: Int, stroke: Int = red, radius: Float = 22f): GradientDrawable =
        GradientDrawable().apply { setColor(color); cornerRadius = radius; setStroke(2, stroke) }
    fun label(text: String, size: Float, color: Int = white, bold: Boolean = false): TextView =
        TextView(current).apply {
            this.text = text; textSize = size; setTextColor(color)
            if (bold) setTypeface(Typeface.DEFAULT, Typeface.BOLD)
            gravity = Gravity.CENTER_VERTICAL
        }
    lateinit var current: Context
    fun button(text: String, click: () -> Unit) = Button(current).apply {
        this.text = text; textSize = 15f; isAllCaps = false
        setTextColor(white); background = shape(red, Color.rgb(255, 90, 100), 30f)
        setOnClickListener { click() }
    }
    fun page(activity: Activity, title: String): LinearLayout {
        current = activity
        activity.window.statusBarColor = bg
        activity.window.navigationBarColor = bg
        val root = LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL; setPadding(22, 18, 22, 18)
            setBackgroundColor(bg)
        }
        root.addView(label("07 Kernel", 30f, red, true), LinearLayout.LayoutParams(-1, 58))
        root.addView(label(title, 11f, muted, true), LinearLayout.LayoutParams(-1, 30))
        val holiday = label("✦  Boas Festas • 07 TEAM  ✦", 12f, white, true)
        root.addView(holiday, LinearLayout.LayoutParams(-1, 28))
        android.animation.ObjectAnimator.ofFloat(holiday, "alpha", 0.45f, 1f).apply {
            duration = 1100L; repeatCount = android.animation.ValueAnimator.INFINITE
            repeatMode = android.animation.ValueAnimator.REVERSE; start()
        }
        return root
    }
    fun card(context: Context): LinearLayout = LinearLayout(context).apply {
        orientation = LinearLayout.VERTICAL; setPadding(16, 14, 16, 14)
        background = shape(panel, red, 24f)
    }
}

class LoginActivity : Activity() {
    private val prefs by lazy { getSharedPreferences("07_kernel_login", Context.MODE_PRIVATE) }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val root = KernelUi.page(this, "LOGIN")
        root.gravity = Gravity.CENTER_HORIZONTAL
        root.addView(View(this), LinearLayout.LayoutParams(1, 0, 1f))

        val fieldRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            background = KernelUi.shape(Color.rgb(8, 5, 7), Color.rgb(115, 45, 55), 15f)
            setPadding(10, 0, 6, 0)
        }
        val field = EditText(this).apply {
            hint = "Digite sua key"
            setHintTextColor(KernelUi.muted)
            setTextColor(KernelUi.white)
            textSize = 15f
            background = null
            setSingleLine(true)
            setPadding(8, 10, 8, 10)
            inputType = 0x00000081
            setText(prefs.getString("saved_key", "") ?: "")
        }
        fieldRow.addView(field, LinearLayout.LayoutParams(0, 58, 1f))

        val eye = TextView(this).apply {
            text = "◉"
            textSize = 21f
            setTextColor(KernelUi.white)
            gravity = Gravity.CENTER
            contentDescription = "Mostrar ou esconder key"
        }
        var visible = false
        eye.setOnClickListener {
            visible = !visible
            field.inputType = if (visible) 0x00000001 else 0x00000081
            field.setSelection(field.text.length)
            eye.text = if (visible) "◎" else "◉"
        }
        val paste = TextView(this).apply {
            text = "▣"
            textSize = 22f
            setTextColor(KernelUi.white)
            gravity = Gravity.CENTER
            contentDescription = "Colar key"
            setOnClickListener {
                val clipboard = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                if (clipboard.hasPrimaryClip()) {
                    val value = clipboard.primaryClip?.getItemAt(0)?.coerceToText(this@LoginActivity)?.toString()
                    if (!value.isNullOrBlank()) {
                        field.setText(value.trim())
                        field.setSelection(field.text.length)
                    }
                } else {
                    Toast.makeText(this@LoginActivity, "Área de transferência vazia.", Toast.LENGTH_SHORT).show()
                }
            }
        }
        fieldRow.addView(eye, LinearLayout.LayoutParams(42, 58))
        fieldRow.addView(paste, LinearLayout.LayoutParams(42, 58))
        root.addView(fieldRow, LinearLayout.LayoutParams(-1, 60))

        // Save every edit locally so the key is restored on the next app launch.
        field.addTextChangedListener(object : android.text.TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {
                prefs.edit().putString("saved_key", s?.toString().orEmpty()).apply()
            }
            override fun afterTextChanged(s: android.text.Editable?) {}
        })

        root.addView(KernelUi.button("LOGIN") {
            val key = field.text.toString().trim()
            if (key.isEmpty()) {
                field.error = "Digite sua key"
            } else {
                prefs.edit().putString("saved_key", key).apply()
                startActivity(Intent(this, HomeActivity::class.java))
                finish()
            }
        }, LinearLayout.LayoutParams(-1, 54).apply { topMargin = 12 })

        root.addView(View(this), LinearLayout.LayoutParams(1, 0, 1f))
        setContentView(root)
    }
}

class HomeActivity : Activity() {
    private val gamePackage = "com.dts.freefireth"
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val root = KernelUi.page(this, "FREE FIRE")
        val scroll = ScrollView(this)
        val content = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        fun gameCard(name: String, region: String, version: String, pkg: String) {
            val card = KernelUi.card(this)
            val heading = KernelUi.label(name, 19f, KernelUi.white, true)
            card.addView(heading)
            card.addView(KernelUi.label(region, 12f, KernelUi.muted))
            card.addView(KernelUi.label("Version: $version", 11f, KernelUi.white))
            card.addView(KernelUi.label("Status: verificação local", 10f, Color.rgb(90, 220, 130)))
            card.addView(KernelUi.button("▶  LAUNCH") {
                val launch = if (pkg == gamePackage) packageManager.getLaunchIntentForPackage(gamePackage)
                    else packageManager.getLaunchIntentForPackage(pkg)
                if (launch == null) {
                    try {
                        startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=$pkg")))
                    } catch (_: Exception) {
                        startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=$pkg")))
                    }
                    Toast.makeText(this, "Free Fire não está instalado; abrindo a Play Store.", Toast.LENGTH_LONG).show()
                } else {
                    if (!Settings.canDrawOverlays(this)) {
                        Toast.makeText(this, "Autorize a sobreposição do 07 TEAM e toque em LAUNCH novamente.", Toast.LENGTH_LONG).show()
                        try {
                            startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName")))
                        } catch (_: Exception) {
                            startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")))
                        }
                        return@button
                    }
                    try {
                        startService(Intent(this, PanelOverlayService::class.java))
                    } catch (_: Exception) {
                        Toast.makeText(this, "O Android bloqueou o início do painel. Confira a permissão de sobreposição.", Toast.LENGTH_LONG).show()
                    }
                    startActivity(launch)
                }
            })
            content.addView(card, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = 14 })
        }
        gameCard("Free Fire", "Oficial • Google Play / Garena", "Versão da Play Store", gamePackage)
        gameCard("Free Fire MAX", "1FF Max • Global", "Versão da Play Store", "com.dts.freefiremax")
        scroll.addView(content)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        val nav = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        listOf("⌂\nHome", "⚙\nSistema", "✦\nSuporte").forEach { item ->
            val tab = TextView(this).apply {
                text = item; gravity = Gravity.CENTER; textSize = 13f
                setTextColor(KernelUi.white); setPadding(8, 12, 8, 8)
                setOnClickListener {
                    when (item.substringAfter('\n')) {
                        "Sistema" -> startActivity(Intent(this@HomeActivity, SystemActivity::class.java))
                        "Suporte" -> Toast.makeText(this@HomeActivity, "Suporte do projeto 07 Kernel", Toast.LENGTH_SHORT).show()
                        else -> { /* Home já está visível. */ }
                    }
                }
            }
            nav.addView(tab, LinearLayout.LayoutParams(0, -2, 1f))
        }
        root.addView(nav)
        setContentView(root)
    }
}

 
class SystemActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val root = KernelUi.page(this, "SISTEMA • PERMISSÕES")
        val scroll = ScrollView(this)
        val content = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val intro = KernelUi.card(this).apply {
            addView(KernelUi.label("CONTROLE COM AUTORIZAÇÃO", 15f, KernelUi.white, true))
            addView(KernelUi.label("O Android mantém as permissões sob seu controle. Escolha o que abrir e confirme cada autorização nas configurações do aparelho.", 12f, KernelUi.muted))
        }
        content.addView(intro, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = 12 })
        val wireless = KernelUi.card(this).apply {
            addView(KernelUi.label("DEPURAÇÃO POR WI-FI", 16f, KernelUi.white, true))
            addView(KernelUi.label("Android 11 ou superior: ative Opções do desenvolvedor > Depuração sem fio. Depois use Emparelhar dispositivo com código e confirme o código no Shizuku.", 12f, KernelUi.muted))
            addView(KernelUi.button("ABRIR OPÇÕES DO DESENVOLVEDOR") {
                try { startActivity(Intent(Settings.ACTION_APPLICATION_DEVELOPMENT_SETTINGS)) }
                catch (_: Exception) { Toast.makeText(this@SystemActivity, "Abra Configurações > Sistema > Opções do desenvolvedor.", Toast.LENGTH_LONG).show() }
            }, LinearLayout.LayoutParams(-1, 48).apply { topMargin = 10 })
        }
        content.addView(wireless, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = 12 })
        val shizuku = KernelUi.card(this).apply {
            addView(KernelUi.label("SHIZUKU • SEM ROOT", 16f, KernelUi.white, true))
            addView(KernelUi.label("O Shizuku permite que apps compatíveis solicitem APIs de nível ADB. Autorize somente aplicativos confiáveis. O serviço pode precisar ser iniciado novamente após reiniciar o telefone.", 12f, KernelUi.muted))
            addView(KernelUi.button("ABRIR / INSTALAR SHIZUKU") {
                val launch = packageManager.getLaunchIntentForPackage("moe.shizuku.privileged.api")
                try {
                    if (launch != null) startActivity(launch)
                    else startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=moe.shizuku.privileged.api")))
                } catch (_: Exception) {
                    Toast.makeText(this@SystemActivity, "Não foi possível abrir o Shizuku ou a Play Store. Abra manualmente e tente novamente.", Toast.LENGTH_LONG).show()
                }
            }, LinearLayout.LayoutParams(-1, 48).apply { topMargin = 10 })
        }
        content.addView(shizuku, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = 12 })
        val permissions = KernelUi.card(this).apply {
            addView(KernelUi.label("PERMISSÕES DO 07 TEAM", 16f, KernelUi.white, true))
            addView(KernelUi.label("Veja e altere manualmente as permissões concedidas ao próprio painel. Para outros aplicativos, o Android abre a tela oficial de informações de cada app.", 12f, KernelUi.muted))
            addView(KernelUi.button("ABRIR PERMISSÕES DO PAINEL") {
                startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")))
            }, LinearLayout.LayoutParams(-1, 48).apply { topMargin = 10 })
        }
        content.addView(permissions, LinearLayout.LayoutParams(-1, -2))
        scroll.addView(content)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        root.addView(KernelUi.button("VOLTAR") { finish() }, LinearLayout.LayoutParams(-1, 48))
        setContentView(root)
    }
}
''', encoding="utf-8")

# Make HomeActivity the only launcher: the legacy portrait login must never appear.
import xml.etree.ElementTree as ET
manifest_path = ROOT.parents[3] / "AndroidManifest.xml"
tree = ET.parse(manifest_path)
manifest = tree.getroot()
android_ns = "{http://schemas.android.com/apk/res/android}"
application = manifest.find("application")
if application is None:
    raise SystemExit("Kernel screens: application node missing from AndroidManifest.xml.")
# Android 13+ requires explicit permission before posting notifications.
notification_permission = "android.permission.POST_NOTIFICATIONS"
if not any(node.get(android_ns + "name") == notification_permission for node in manifest.findall("uses-permission")):
    ET.SubElement(manifest, "uses-permission", {android_ns + "name": notification_permission})
for activity in list(application.findall("activity")):
    for filt in list(activity.findall("intent-filter")):
        actions = [x.get(android_ns + "name") for x in filt.findall("action")]
        categories = [x.get(android_ns + "name") for x in filt.findall("category")]
        if "android.intent.action.MAIN" in actions and "android.intent.category.LAUNCHER" in categories:
            activity.remove(filt)
    if activity.get(android_ns + "name") == ".LoginActivity":
        application.remove(activity)
home = application.find("activity[@android:name='.HomeActivity']", {"android": "http://schemas.android.com/apk/res/android"})
if home is None:
    home = ET.SubElement(application, "activity", {
        android_ns + "name": ".HomeActivity",
        android_ns + "exported": "true",
        android_ns + "screenOrientation": "landscape"
    })
else:
    home.set(android_ns + "exported", "true")
    home.set(android_ns + "screenOrientation", "landscape")
filt = ET.SubElement(home, "intent-filter")
ET.SubElement(filt, "action", {android_ns + "name": "android.intent.action.MAIN"})
ET.SubElement(filt, "category", {android_ns + "name": "android.intent.category.LAUNCHER"})
# SystemActivity remains available from the Home screen.
system = application.find("activity[@android:name='.SystemActivity']", {"android": "http://schemas.android.com/apk/res/android"})
if system is None:
    system = ET.SubElement(application, "activity", {
        android_ns + "name": ".SystemActivity",
        android_ns + "exported": "false",
        android_ns + "screenOrientation": "landscape"
    })
system.set(android_ns + "exported", "false")
ET.indent(tree, space="    ")
tree.write(manifest_path, encoding="utf-8", xml_declaration=True)

# Add an explicit notification shortcut to Android's Wireless/Developer settings.
generated = screens.read_text(encoding="utf-8")
notification_method = '''
    private fun postWirelessDebugNotification() {
        if (android.os.Build.VERSION.SDK_INT >= 33 &&
            checkSelfPermission("android.permission.POST_NOTIFICATIONS") != android.content.pm.PackageManager.PERMISSION_GRANTED) {
            requestPermissions(arrayOf("android.permission.POST_NOTIFICATIONS"), 702)
            Toast.makeText(this, "Autorize as notificações e toque novamente para criar o aviso.", Toast.LENGTH_LONG).show()
            return
        }
        val channelId = "07_wireless_debug"
        val manager = getSystemService(Context.NOTIFICATION_SERVICE) as android.app.NotificationManager
        if (android.os.Build.VERSION.SDK_INT >= 26) {
            val channel = android.app.NotificationChannel(
                channelId, "Depuração sem fio", android.app.NotificationManager.IMPORTANCE_DEFAULT
            ).apply { description = "Atalho para as configurações de depuração do Android." }
            manager.createNotificationChannel(channel)
        }
        val settingsIntent = Intent(Settings.ACTION_APPLICATION_DEVELOPMENT_SETTINGS)
        val pendingFlags = android.app.PendingIntent.FLAG_UPDATE_CURRENT or android.app.PendingIntent.FLAG_IMMUTABLE
        val settingsPending = android.app.PendingIntent.getActivity(this, 701, settingsIntent, pendingFlags)
        val builder = if (android.os.Build.VERSION.SDK_INT >= 26) {
            android.app.Notification.Builder(this, channelId)
        } else {
            @Suppress("DEPRECATION") android.app.Notification.Builder(this)
        }
        val notification = builder
            .setSmallIcon(applicationInfo.icon)
            .setContentTitle("07 TEAM • Depuração sem fio")
            .setContentText("Toque para abrir Opções do desenvolvedor e ativar Depuração sem fio.")
            .setContentIntent(settingsPending)
            .setAutoCancel(true)
            .addAction(android.app.Notification.Action.Builder(0, "ABRIR CONFIGURAÇÕES", settingsPending).build())
            .build()
        manager.notify(701, notification)
        Toast.makeText(this, "Aviso criado. Toque na notificação para abrir as configurações.", Toast.LENGTH_LONG).show()
    }

'''
method_anchor = 'class SystemActivity : Activity() {\n    override fun onCreate(savedInstanceState: Bundle?) {'
if generated.count(method_anchor) != 1:
    raise SystemExit("Wireless notification patch aborted: SystemActivity anchor mismatch.")
generated = generated.replace(method_anchor, 'class SystemActivity : Activity() {\n' + notification_method + '    override fun onCreate(savedInstanceState: Bundle?) {', 1)
button_anchor = '''            addView(KernelUi.button("ABRIR OPÇÕES DO DESENVOLVEDOR") {'''
if generated.count(button_anchor) != 1:
    raise SystemExit("Wireless notification patch aborted: developer-settings button anchor mismatch.")
generated = generated.replace(button_anchor, '''            addView(KernelUi.button("CRIAR NOTIFICAÇÃO • DEPURAÇÃO SEM FIO") {
                postWirelessDebugNotification()
            }, LinearLayout.LayoutParams(-1, 48).apply { topMargin = 10 })
            addView(KernelUi.button("ABRIR OPÇÕES DO DESENVOLVEDOR") {''', 1)
screens.write_text(generated, encoding="utf-8")

# Build-time guards: no portrait LoginActivity launcher; HomeActivity is the sole launcher.
check_manifest = ET.parse(manifest_path).getroot()
check_app = check_manifest.find("application")
launchers = []
for act in check_app.findall("activity"):
    for intent_filter in act.findall("intent-filter"):
        acts = [node.get(android_ns + "name") for node in intent_filter.findall("action")]
        cats = [node.get(android_ns + "name") for node in intent_filter.findall("category")]
        if "android.intent.action.MAIN" in acts and "android.intent.category.LAUNCHER" in cats:
            launchers.append(act.get(android_ns + "name"))
if launchers != [".HomeActivity"]:
    raise SystemExit("Launcher validation failed: expected HomeActivity only, found " + repr(launchers))
if "postWirelessDebugNotification()" not in generated or "CRIAR NOTIFICAÇÃO • DEPURAÇÃO SEM FIO" not in generated:
    raise SystemExit("Wireless notification validation failed: action or notification method missing.")
print("07 Team launcher corrected: legacy login removed; wireless debugging notification shortcut added.")

