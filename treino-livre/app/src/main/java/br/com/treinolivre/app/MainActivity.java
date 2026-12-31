package br.com.treinolivre.app;

import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;
import android.widget.Toast;

public class MainActivity extends Activity {
    private static final String PREFS = "treino_livre_prefs";
    private static final String SAVED_KEY = "saved_key";
    private SharedPreferences prefs;
    private int sensitivity = 50;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.rgb(16,21,29));
        getWindow().setNavigationBarColor(Color.rgb(16,21,29));
        prefs = getSharedPreferences(PREFS, MODE_PRIVATE);
        sensitivity = prefs.getInt("sens_geral", 50);
        showLogin();
    }

    private int dp(float v) { return (int)(v * getResources().getDisplayMetrics().density + 0.5f); }
    private TextView text(String value, int size, int color) {
        TextView t = new TextView(this);
        t.setText(value); t.setTextSize(size); t.setTextColor(color);
        return t;
    }
    private LinearLayout page() {
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(dp(20), dp(24), dp(20), dp(24));
        l.setBackgroundColor(Color.rgb(16,21,29));
        l.setGravity(Gravity.CENTER_HORIZONTAL);
        return l;
    }
    private void space(LinearLayout root, int height) {
        root.addView(new View(this), new LinearLayout.LayoutParams(1, dp(height)));
    }
    private Button button(String label) {
        Button b = new Button(this);
        b.setText(label); b.setAllCaps(false); b.setTextColor(Color.WHITE);
        b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Color.rgb(35,133,107)));
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, dp(50));
        p.bottomMargin = dp(10); b.setLayoutParams(p);
        return b;
    }
    private void showLogin() {
        LinearLayout root = page();
        space(root, 44);
        TextView title = text("TREINO LIVRE", 28, Color.WHITE);
        title.setTypeface(null, Typeface.BOLD); root.addView(title);
        root.addView(text("Calibração e treino offline", 14, Color.LTGRAY));
        space(root, 30);
        EditText key = new EditText(this);
        key.setSingleLine(true); key.setHint("Digite sua chave");
        key.setTextColor(Color.WHITE); key.setHintTextColor(Color.GRAY);
        key.setInputType(android.text.InputType.TYPE_CLASS_NUMBER |
                (prefs.getBoolean("auto_hide", true)
                ? android.text.InputType.TYPE_NUMBER_VARIATION_PASSWORD
                : android.text.InputType.TYPE_NUMBER_VARIATION_NORMAL));
        if (prefs.getBoolean("auto_fill", true) && prefs.contains(SAVED_KEY))
            key.setText(prefs.getString(SAVED_KEY, ""));
        root.addView(key, new LinearLayout.LayoutParams(-1, dp(54)));

        CheckBox save = new CheckBox(this);
        save.setText("Auto salvar chave"); save.setTextColor(Color.WHITE);
        save.setChecked(prefs.getBoolean("auto_save", true)); root.addView(save);
        CheckBox fill = new CheckBox(this);
        fill.setText("Auto preencher chave"); fill.setTextColor(Color.WHITE);
        fill.setChecked(prefs.getBoolean("auto_fill", true)); root.addView(fill);
        CheckBox hide = new CheckBox(this);
        hide.setText("Ocultar chave automaticamente"); hide.setTextColor(Color.WHITE);
        hide.setChecked(prefs.getBoolean("auto_hide", true)); root.addView(hide);
        hide.setOnCheckedChangeListener((v, checked) -> key.setInputType(
                android.text.InputType.TYPE_CLASS_NUMBER |
                (checked ? android.text.InputType.TYPE_NUMBER_VARIATION_PASSWORD
                         : android.text.InputType.TYPE_NUMBER_VARIATION_NORMAL)));
        space(root, 18);
        Button enter = button("Entrar"); root.addView(enter);
        root.addView(text("Chave local de demonstração: 1. Não é autenticação online.", 12, Color.LTGRAY));
        enter.setOnClickListener(v -> {
            String value = key.getText().toString().trim();
            if (!"1".equals(value)) {
                Toast.makeText(this, "Chave inválida", Toast.LENGTH_SHORT).show();
                return;
            }
            prefs.edit().putBoolean("auto_save", save.isChecked())
                    .putBoolean("auto_fill", fill.isChecked())
                    .putBoolean("auto_hide", hide.isChecked()).apply();
            if (save.isChecked()) prefs.edit().putString(SAVED_KEY, value).apply();
            else prefs.edit().remove(SAVED_KEY).apply();
            showHome();
        });
        setContentView(root);
    }

    private void showHome() {
        LinearLayout root = page();
        TextView title = text("Painel de treino", 25, Color.WHITE);
        title.setTypeface(null, Typeface.BOLD); root.addView(title);
        space(root, 8);
        root.addView(text("Ferramentas independentes — não alteram partidas do Free Fire.", 13, Color.LTGRAY));
        space(root, 22);
        Button calibrate = button("Calibrador de mira e sensibilidade");
        root.addView(calibrate); calibrate.setOnClickListener(v -> showTraining());
        Button wardrobe = button("Guarda-roupa e catálogo visual");
        root.addView(wardrobe); wardrobe.setOnClickListener(v -> showWardrobe());
        Button overlay = button("Ativar botão flutuante");
        root.addView(overlay); overlay.setOnClickListener(v -> enableOverlay());
        Button game = button("Abrir Free Fire");
        root.addView(game); game.setOnClickListener(v -> openFreeFire());
        Button performance = button("Opções de desempenho do aparelho");
        root.addView(performance); performance.setOnClickListener(v -> showPerformanceInfo());
        Button logout = button("Sair");
        root.addView(logout); logout.setOnClickListener(v -> showLogin());
        space(root, 8);
        root.addView(text("Treino offline. Não injeta código, não lê memória do jogo e não automatiza mira.", 12, Color.LTGRAY));
        setContentView(root);
    }

    private void enableOverlay() {
        if (!Settings.canDrawOverlays(this)) {
            Intent i = new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                    Uri.parse("package:" + getPackageName()));
            startActivity(i);
            Toast.makeText(this, "Autorize 'Sobrepor a outros apps' e toque novamente.", Toast.LENGTH_LONG).show();
            return;
        }
        startService(new Intent(this, OverlayService.class));
        Toast.makeText(this, "Botão flutuante ativado", Toast.LENGTH_SHORT).show();
    }

    private void openFreeFire() {
        Intent launch = getPackageManager().getLaunchIntentForPackage("com.dts.freefireth");
        if (launch == null) Toast.makeText(this,
                "Free Fire não encontrado. Instale a versão oficial pela Play Store.",
                Toast.LENGTH_LONG).show();
        else startActivity(launch);
    }

    private void showPerformanceInfo() {
        new android.app.AlertDialog.Builder(this).setTitle("Desempenho e tela")
                .setMessage("O aplicativo não consegue forçar 100 Hz ou 120 FPS. A taxa disponível depende da tela, do sistema e das opções oficiais do aparelho e do jogo.")
                .setPositiveButton("Entendi", null).show();
    }

    private void showWardrobe() {
        LinearLayout root = page();
        TextView title = text("Guarda-roupa de treino", 24, Color.WHITE);
        title.setTypeface(null, Typeface.BOLD); root.addView(title);
        space(root, 8);
        root.addView(text("Catálogo demonstrativo local. As escolhas são prévias visuais e não desbloqueiam itens no jogo.", 13, Color.LTGRAY));
        space(root, 18);
        TextView preview = text("VISUAL SELECIONADO\n" + currentLook(), 16, Color.WHITE);
        preview.setGravity(Gravity.CENTER);
        preview.setBackgroundColor(Color.rgb(31,42,56));
        preview.setPadding(dp(12), dp(20), dp(12), dp(20));
        root.addView(preview, new LinearLayout.LayoutParams(-1, dp(126)));
        space(root, 14);
        addWardrobeCategory(root, preview, "Roupa", "look_top",
                new String[]{"Camiseta básica","Jaqueta urbana","Moletom esportivo","Colete de treino"});
        addWardrobeCategory(root, preview, "Calça", "look_bottom",
                new String[]{"Calça cargo","Calça esportiva","Jeans escuro","Bermuda de treino"});
        addWardrobeCategory(root, preview, "Acessório", "look_accessory",
                new String[]{"Boné","Óculos","Máscara","Sem acessório"});
        addWardrobeCategory(root, preview, "Estilo", "look_style",
                new String[]{"Explorador","Urbano","Esportivo","Tático fictício"});
        Button reset = button("Restaurar visual padrão"); root.addView(reset);
        reset.setOnClickListener(v -> {
            prefs.edit().remove("look_top").remove("look_bottom")
                    .remove("look_accessory").remove("look_style").apply();
            preview.setText("VISUAL SELECIONADO\n" + currentLook());
        });
        Button back = button("Voltar ao painel"); root.addView(back);
        back.setOnClickListener(v -> showHome());
        setContentView(root);
    }

    private void addWardrobeCategory(LinearLayout root, TextView preview,
                                     String label, String key, String[] choices) {
        Button choose = button(label + ": " + prefs.getString(key, choices[0]));
        root.addView(choose);
        choose.setOnClickListener(v -> new android.app.AlertDialog.Builder(this)
                .setTitle("Escolher " + label.toLowerCase())
                .setSingleChoiceItems(choices, selectedIndex(choices, prefs.getString(key, choices[0])),
                        (dialog, which) -> {
                            String selected = choices[which];
                            prefs.edit().putString(key, selected).apply();
                            choose.setText(label + ": " + selected);
                            preview.setText("VISUAL SELECIONADO\n" + currentLook());
                            dialog.dismiss();
                        }).setNegativeButton("Cancelar", null).show());
    }

    private int selectedIndex(String[] choices, String selected) {
        for (int i = 0; i < choices.length; i++) if (choices[i].equals(selected)) return i;
        return 0;
    }

    private String currentLook() {
        return "Roupa: " + prefs.getString("look_top", "Camiseta básica")
                + "\nCalça: " + prefs.getString("look_bottom", "Calça cargo")
                + "\nAcessório: " + prefs.getString("look_accessory", "Sem acessório")
                + "\nEstilo: " + prefs.getString("look_style", "Explorador");
    }

    private void showTraining() {
        LinearLayout content = page();
        TextView title = text("Calibrador de mira e sensi", 24, Color.WHITE);
        title.setTypeface(null, Typeface.BOLD); content.addView(title);
        space(content, 8);
        content.addView(text("Ajuste cada perfil, salve seus valores e pratique em um campo offline. Os números são sugestões de treino: não alteram as configurações do jogo automaticamente.", 13, Color.LTGRAY));
        space(content, 14);
        final TrainingView target = new TrainingView(this);
        target.setSensitivity(prefs.getInt("sens_geral", 50));
        TextView section = text("TREINO DE MIRA — toque no alvo móvel", 15, Color.WHITE);
        section.setTypeface(null, Typeface.BOLD); content.addView(section);
        LinearLayout.LayoutParams area = new LinearLayout.LayoutParams(-1, dp(270));
        area.bottomMargin = dp(10); content.addView(target, area);
        Button reset = button("Zerar pontuação e reiniciar alvo");
        content.addView(reset); reset.setOnClickListener(v -> target.resetTraining());
        space(content, 12);
        TextView legitTitle = text("AIMBOT LEGIT — SIMULADOR OFFLINE", 17, Color.rgb(90,230,180));
        legitTitle.setTypeface(null, Typeface.BOLD); content.addView(legitTitle);
        content.addView(text("Este modo não mira nem dispara dentro do Free Fire. Ele simula um treino assistido, ajustando somente o alvo de prática.", 12, Color.LTGRAY));
        int savedIntensity = prefs.getInt("aim_training_intensity", 50);
        TextView intensityValue = text("Intensidade do treino: " + savedIntensity + "%", 14, Color.WHITE);
        content.addView(intensityValue);
        SeekBar intensityBar = new SeekBar(this);
        intensityBar.setMax(100); intensityBar.setProgress(savedIntensity);
        content.addView(intensityBar, new LinearLayout.LayoutParams(-1, dp(42)));
        target.setTrainingIntensity(savedIntensity);
        intensityBar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar b, int progress, boolean fromUser) {
                intensityValue.setText("Intensidade do treino: " + progress + "%");
                prefs.edit().putInt("aim_training_intensity", progress).apply();
                target.setTrainingIntensity(progress);
            }
            @Override public void onStartTrackingTouch(SeekBar b) {}
            @Override public void onStopTrackingTouch(SeekBar b) {}
        });
        space(content, 8);
        TextView sensTitle = text("CALIBRADOR DE SENSIBILIDADE", 17, Color.rgb(90,230,180));
        sensTitle.setTypeface(null, Typeface.BOLD); content.addView(sensTitle);
        content.addView(text("Os seis perfis são salvos automaticamente neste aparelho.", 12, Color.LTGRAY));
        addSensitivityControl(content, target, "Geral", "sens_geral", 50);
        addSensitivityControl(content, target, "Ponto vermelho", "sens_red_dot", 50);
        addSensitivityControl(content, target, "Mira 2x", "sens_2x", 50);
        addSensitivityControl(content, target, "Mira 4x", "sens_4x", 50);
        addSensitivityControl(content, target, "AWM / sniper", "sens_sniper", 35);
        addSensitivityControl(content, target, "Olhadinha", "sens_free_look", 50);
        space(content, 8);
        TextView aim = text("CALIBRADOR DE MIRA", 17, Color.rgb(90,230,180));
        aim.setTypeface(null, Typeface.BOLD); content.addView(aim);
        content.addView(text("Toque dentro do círculo para acertar e fora para registrar erro. O alvo acelera gradualmente conforme seus acertos. A precisão é calculada durante a sessão.", 12, Color.LTGRAY));
        space(content, 10);
        Button back = button("Voltar ao painel"); content.addView(back);
        back.setOnClickListener(v -> showHome());
        android.widget.ScrollView scroll = new android.widget.ScrollView(this);
        scroll.setFillViewport(true); scroll.setBackgroundColor(Color.rgb(16,21,29));
        scroll.addView(content); setContentView(scroll);
    }

    private void addSensitivityControl(LinearLayout root, TrainingView target,
                                       String label, String prefKey, int defaultValue) {
        int saved = prefs.getInt(prefKey, defaultValue);
        TextView value = text(label + ": " + saved + "/100", 14, Color.WHITE);
        root.addView(value);
        SeekBar bar = new SeekBar(this); bar.setMax(100); bar.setProgress(saved);
        root.addView(bar, new LinearLayout.LayoutParams(-1, dp(42)));
        bar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar b, int progress, boolean fromUser) {
                value.setText(label + ": " + progress + "/100");
                prefs.edit().putInt(prefKey, progress).apply();
                if ("sens_geral".equals(prefKey)) {
                    sensitivity = progress;
                    target.setSensitivity(progress);
                }
            }
            @Override public void onStartTrackingTouch(SeekBar b) {}
            @Override public void onStopTrackingTouch(SeekBar b) {}
        });
    }
}
