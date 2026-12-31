package br.com.treinolivre.app;

import android.app.Service;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.graphics.Typeface;
import android.os.IBinder;
import android.provider.Settings;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.LinearLayout;
import android.widget.TextView;

public class OverlayService extends Service {
    private WindowManager wm;
    private View bubble, panel;
    private WindowManager.LayoutParams bubbleParams;

    @Override public void onCreate() {
        super.onCreate();
        if (!Settings.canDrawOverlays(this)) { stopSelf(); return; }
        wm = (WindowManager)getSystemService(WINDOW_SERVICE);
        TextView b = new TextView(this);
        b.setText("TL"); b.setTextColor(Color.WHITE); b.setTextSize(16);
        b.setTypeface(null, Typeface.BOLD); b.setGravity(Gravity.CENTER);
        b.setBackgroundColor(Color.rgb(35,133,107)); bubble = b;
        int type = WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY;
        bubbleParams = new WindowManager.LayoutParams(dp(54), dp(54), type,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE, PixelFormat.TRANSLUCENT);
        bubbleParams.gravity = Gravity.TOP | Gravity.END;
        bubbleParams.x = dp(14); bubbleParams.y = dp(180);
        wm.addView(bubble, bubbleParams);
        bubble.setOnTouchListener(new View.OnTouchListener() {
            float downX, downY; int startX, startY; boolean moved;
            @Override public boolean onTouch(View v, MotionEvent e) {
                if (e.getAction() == MotionEvent.ACTION_DOWN) {
                    downX=e.getRawX(); downY=e.getRawY();
                    startX=bubbleParams.x; startY=bubbleParams.y; moved=false; return true;
                }
                if (e.getAction() == MotionEvent.ACTION_MOVE) {
                    float dx=e.getRawX()-downX, dy=e.getRawY()-downY;
                    if (Math.abs(dx)+Math.abs(dy)>12) moved=true;
                    bubbleParams.x=startX-(int)dx; bubbleParams.y=startY+(int)dy;
                    wm.updateViewLayout(bubble,bubbleParams); return true;
                }
                if (e.getAction() == MotionEvent.ACTION_UP) {
                    if (!moved) togglePanel(); return true;
                }
                return true;
            }
        });
    }

    private int dp(float value) {
        return (int)(value*getResources().getDisplayMetrics().density+0.5f);
    }

    private void togglePanel() {
        if (panel != null) {
            try { wm.removeView(panel); } catch (Exception ignored) {}
            panel=null; return;
        }
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(16),dp(12),dp(16),dp(12));
        box.setBackgroundColor(Color.rgb(24,32,43));
        TextView heading = new TextView(this);
        heading.setText("TREINO LIVRE"); heading.setTextColor(Color.WHITE);
        heading.setTextSize(16); heading.setTypeface(null,Typeface.BOLD); box.addView(heading);
        TextView info = new TextView(this);
        info.setText("Atalho flutuante ativo. Abra o app para usar os calibradores offline.");
        info.setTextColor(Color.LTGRAY); info.setTextSize(13); box.addView(info);
        TextView close = new TextView(this);
        close.setText("FECHAR PAINEL"); close.setTextColor(Color.rgb(90,230,180));
        close.setPadding(0,dp(12),0,0); box.addView(close);
        close.setOnClickListener(v -> togglePanel());
        TextView stop = new TextView(this);
        stop.setText("DESATIVAR BOTÃO FLUTUANTE");
        stop.setTextColor(Color.rgb(255,145,145)); stop.setPadding(0,dp(12),0,0);
        box.addView(stop); stop.setOnClickListener(v -> stopSelf());
        panel=box;
        WindowManager.LayoutParams p = new WindowManager.LayoutParams(dp(240),-2,
                WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE |
                WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN, PixelFormat.TRANSLUCENT);
        p.gravity=Gravity.TOP|Gravity.END; p.x=dp(14); p.y=bubbleParams.y+dp(62);
        wm.addView(panel,p);
    }

    @Override public int onStartCommand(Intent intent,int flags,int startId) { return START_NOT_STICKY; }
    @Override public void onDestroy() {
        if (wm!=null) {
            if (panel!=null) try { wm.removeView(panel); } catch(Exception ignored) {}
            if (bubble!=null) try { wm.removeView(bubble); } catch(Exception ignored) {}
        }
        super.onDestroy();
    }
    @Override public IBinder onBind(Intent intent) { return null; }
}
