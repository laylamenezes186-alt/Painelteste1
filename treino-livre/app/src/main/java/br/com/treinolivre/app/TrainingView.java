package br.com.treinolivre.app;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.view.MotionEvent;
import android.view.View;

public class TrainingView extends View {
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private float x = 0.5f, y = 0.5f;
    private float vx = 0.20f, vy = 0.13f;
    private float speedScale = 1.0f;
    private float targetRadiusDp = 22f;
    private int trainingIntensity = 50;
    private long lastFrame;
    private int hits, misses, sensitivity = 50;

    public TrainingView(Context context) {
        super(context);
        setBackgroundColor(Color.rgb(22,30,41));
    }

    public void setSensitivity(int value) {
        sensitivity = Math.max(0, Math.min(100, value));
        updateDifficulty();
    }

    public void setTrainingIntensity(int value) {
        trainingIntensity = Math.max(0, Math.min(100, value));
        updateDifficulty();
    }

    private void updateDifficulty() {
        speedScale = 0.35f + (sensitivity / 100.0f) * 0.95f
                + (trainingIntensity / 100.0f) * 1.10f;
        targetRadiusDp = 28f - (trainingIntensity / 100.0f) * 12f;
        invalidate();
    }

    public void resetTraining() {
        hits = 0; misses = 0; x = 0.5f; y = 0.5f;
        vx = 0.20f; vy = 0.13f; lastFrame = 0; invalidate();
    }

    private float dp(float value) {
        return value * getResources().getDisplayMetrics().density;
    }

    @Override protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        float width = getWidth(), height = getHeight();
        if (width <= 0 || height <= 0) return;
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeWidth(dp(2));
        paint.setColor(Color.rgb(65,83,103));
        canvas.drawRect(dp(2), dp(2), width-dp(2), height-dp(2), paint);
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(Color.WHITE);
        paint.setTextSize(dp(13));
        int attempts = hits + misses;
        int accuracy = attempts == 0 ? 0 : Math.round(hits * 100f / attempts);
        canvas.drawText("Acertos: " + hits + "   Erros: " + misses + "   Precisão: " + accuracy + "%", dp(12), dp(22), paint);
        canvas.drawText("Sensi geral: " + sensitivity + "/100   Treino: " + trainingIntensity + "%", dp(12), dp(42), paint);
        float radius = dp(targetRadiusDp);
        float cx = x * width;
        float cy = dp(70) + y * Math.max(dp(1), height-dp(82));
        paint.setColor(Color.rgb(35,183,143));
        canvas.drawCircle(cx, cy, radius, paint);
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeWidth(dp(2)); paint.setColor(Color.WHITE);
        canvas.drawCircle(cx, cy, radius*0.55f, paint);
        canvas.drawLine(cx-radius*0.8f, cy, cx+radius*0.8f, cy, paint);
        canvas.drawLine(cx, cy-radius*0.8f, cx, cy+radius*0.8f, paint);
        paint.setStyle(Paint.Style.FILL);
        long now = System.currentTimeMillis();
        if (lastFrame != 0) {
            float seconds = Math.min(0.05f, (now-lastFrame)/1000f);
            x += vx * speedScale * seconds;
            y += vy * speedScale * seconds;
            if (x < 0.08f || x > 0.92f) vx = -vx;
            if (y < 0.08f || y > 0.92f) vy = -vy;
            x = Math.max(0.08f, Math.min(0.92f, x));
            y = Math.max(0.08f, Math.min(0.92f, y));
        }
        lastFrame = now;
        postInvalidateDelayed(16);
    }

    @Override public boolean onTouchEvent(MotionEvent event) {
        if (event.getAction() == MotionEvent.ACTION_DOWN) {
            float targetX = x * getWidth();
            float targetY = dp(70) + y * Math.max(dp(1), getHeight()-dp(82));
            float dx = event.getX()-targetX, dy = event.getY()-targetY;
            float hitRadius = dp(targetRadiusDp + 6f);
            if (dx*dx + dy*dy <= hitRadius*hitRadius) {
                hits++; vx *= 1.035f; vy *= 1.035f;
                if (Math.abs(vx) > 0.55f) vx = Math.signum(vx)*0.55f;
                if (Math.abs(vy) > 0.45f) vy = Math.signum(vy)*0.45f;
            } else misses++;
            invalidate(); return true;
        }
        return true;
    }
}
