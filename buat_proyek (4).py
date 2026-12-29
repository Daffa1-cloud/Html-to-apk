import os

def tulis(path, isi):
    if os.path.dirname(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(isi.lstrip())

tulis("settings.gradle", """
pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositories { google(); mavenCentral() } }
include ':app', ':template'
""")
tulis("build.gradle", """
plugins { id 'com.android.application' version '8.5.2' apply false }
""")

GRADLE = """
plugins { id 'com.android.application' }
android {
    namespace '%s'
    compileSdk 34
    defaultConfig { applicationId '%s'; minSdk 24; targetSdk 34; versionCode 1; versionName '1.0' }
}
"""
tulis("template/build.gradle", GRADLE % ("com.cca.template", "com.cca.gen.a0000000000"))
tulis("app/build.gradle", GRADLE % ("com.cca.converter", "com.cca.converter")
      + "dependencies { implementation 'com.android.tools.build:apksig:8.5.2' }\n")

MANIFEST = """
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    %s
    <application android:label="%s">
        <activity android:name="%s" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
    </application>
</manifest>
"""
tulis("template/src/main/AndroidManifest.xml", MANIFEST % (
    '<uses-permission android:name="android.permission.INTERNET"/>',
    "CCAPLACEHOLDERNAMEXXXXXXXXXXXX", "com.cca.template.MainActivity"))
tulis("app/src/main/AndroidManifest.xml", MANIFEST.replace("<application ",
    '<application android:icon="@drawable/ikon" android:theme="@android:style/Theme.Material.NoActionBar" ') % (
    "", "HTML ke APK", "com.cca.converter.MainActivity"))

tulis("template/src/main/java/com/cca/template/MainActivity.java", """
package com.cca.template;
import android.app.Activity;
import android.os.Bundle;
import android.webkit.*;

public class MainActivity extends Activity {
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        WebView w = new WebView(this);
        w.getSettings().setJavaScriptEnabled(true);
        w.getSettings().setDomStorageEnabled(true);
        w.setWebViewClient(new WebViewClient());
        w.setWebChromeClient(new WebChromeClient());
        setContentView(w);
        w.loadUrl("file:///android_asset/index.html");
    }
}
""")

tulis("app/src/main/java/com/cca/converter/MainActivity.java", r"""
package com.cca.converter;
import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.security.keystore.*;
import android.widget.*;
import com.android.apksig.ApkSigner;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.security.cert.X509Certificate;
import java.util.*;
import java.util.zip.*;

public class MainActivity extends Activity {
    private EditText nama;
    private TextView status;
    private byte[] html;

    private Button pilih, buat;
    private Animasi loading;

    private int dp(int v) { return (int) (v * getResources().getDisplayMetrics().density); }

    private class Animasi extends android.view.View {
        long mulai;
        private final android.graphics.Paint p = new android.graphics.Paint(1);
        private final android.graphics.drawable.Drawable logo = getDrawable(R.drawable.ikon);

        Animasi(android.content.Context c) {
            super(c);
            setClickable(true);
        }

        private void tulisan(android.graphics.Canvas c, String s, float x, float y, int ukuran, int warna) {
            p.setStyle(android.graphics.Paint.Style.FILL);
            p.setTextAlign(android.graphics.Paint.Align.CENTER);
            p.setTextSize(dp(ukuran));
            p.setColor(warna);
            c.drawText(s, x, y, p);
        }

        @Override protected void onDraw(android.graphics.Canvas c) {
            long t = android.os.SystemClock.uptimeMillis() - mulai;
            float x = getWidth() / 2f, y = getHeight() * 0.27f;
            c.drawColor(0xFF050A14);

            // hujan kode di latar
            String huruf = "01<>/{}();=+#$";
            p.setStyle(android.graphics.Paint.Style.FILL);
            p.setTypeface(android.graphics.Typeface.MONOSPACE);
            p.setTextAlign(android.graphics.Paint.Align.CENTER);
            p.setTextSize(dp(13));
            for (int k = 0; k * dp(18) < getWidth(); k++) {
                float kepala = (t * (60 + k * 37 % 70) / 1000f * dp(2) + k * dp(97)) % (getHeight() + dp(200));
                for (int j = 0; j < 10; j++) {
                    int acak = (int) ((t / 120 + k * 7 + j * 3) % huruf.length());
                    p.setColor(0xFF22C55E);
                    p.setAlpha(110 - j * 10);
                    c.drawText(huruf.substring(acak, acak + 1), k * dp(18) + dp(9), kepala - j * dp(16), p);
                }
            }

            // cincin neon berputar
            int[] warna = {0xFF6366F1, 0xFF06B6D4, 0xFFEC4899};
            p.setStyle(android.graphics.Paint.Style.STROKE);
            p.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            for (int i = 0; i < 3; i++) {
                float r = dp(72 + i * 18);
                float sudut = (t / (5f + i * 2) * (i == 1 ? -1 : 1)) % 360;
                p.setColor(warna[i]);
                for (int k = 0; k < 2; k++) {
                    p.setStrokeWidth(dp(12));
                    p.setAlpha(45);
                    c.drawArc(x - r, y - r, x + r, y + r, sudut + k * 180, 100, false, p);
                    p.setStrokeWidth(dp(4));
                    p.setAlpha(255);
                    c.drawArc(x - r, y - r, x + r, y + r, sudut + k * 180, 100, false, p);
                }
            }

            // partikel mengorbit
            p.setStyle(android.graphics.Paint.Style.FILL);
            for (int i = 0; i < 12; i++) {
                double a = t / 900.0 + i * Math.PI / 6;
                float r = dp(130) + dp(10) * (float) Math.sin(t / 300.0 + i);
                p.setColor(warna[i % 3]);
                c.drawCircle(x + r * (float) Math.cos(a), y + r * (float) Math.sin(a), dp(2 + i % 3), p);
            }

            // logo berdenyut
            int u = (int) (dp(44) * (1 + 0.08f * Math.sin(t / 200.0)));
            logo.setBounds((int) x - u, (int) y - u, (int) x + u, (int) y + u);
            c.save();
            android.graphics.Path bulat = new android.graphics.Path();
            bulat.addCircle(x, y, u, android.graphics.Path.Direction.CW);
            c.clipPath(bulat);
            logo.draw(c);
            c.restore();

            // persentase dan bilah kemajuan
            int persen = (int) Math.min(99, t / 100);
            float atas = y + dp(180), kiri = dp(40), kanan = getWidth() - dp(40);
            tulisan(c, persen + "%", x, atas, 40, 0xFFFFFFFF);
            p.setColor(0xFF1E293B);
            c.drawRoundRect(kiri, atas + dp(24), kanan, atas + dp(36), dp(6), dp(6), p);
            p.setColor(0xFF06B6D4);
            c.drawRoundRect(kiri, atas + dp(24), kiri + (kanan - kiri) * persen / 100f, atas + dp(36), dp(6), dp(6), p);
            String langkah = persen < 30 ? "Menyiapkan template" : persen < 60 ? "Memasukkan HTML"
                    : persen < 85 ? "Menandatangani APK" : "Sentuhan terakhir";
            tulisan(c, langkah + "...".substring(0, (int) (t / 400 % 4)), x, atas + dp(72), 16, 0xFF94A3B8);

            // jendela terminal dengan kode yang mengetik sendiri
            float t0 = atas + dp(94), t1 = Math.min(getHeight() - dp(16), t0 + dp(190)), tx = dp(20);
            p.setColor(0xF20F172A);
            c.drawRoundRect(tx, t0, getWidth() - tx, t1, dp(12), dp(12), p);
            int[] titik = {0xFFEF4444, 0xFFEAB308, 0xFF22C55E};
            for (int i = 0; i < 3; i++) {
                p.setColor(titik[i]);
                c.drawCircle(tx + dp(16 + i * 16), t0 + dp(14), dp(5), p);
            }
            String[] kode = {"$ cca build --apk", "import android.webkit.*;", "WebView web = new WebView(this);",
                    "web.loadUrl(\"index.html\");", "zip.add(\"assets/index.html\");", "patch(manifest, namaAplikasi);",
                    "signer.sign(apk); // v2", "if (ok) print(\"BUILD SUCCESS\");"};
            p.setTextAlign(android.graphics.Paint.Align.LEFT);
            p.setTextSize(dp(12));
            int muat = Math.max(1, (int) ((t1 - t0 - dp(36)) / dp(18)));
            int sisa = (int) (t / 35), baris = 0;
            while (baris < kode.length - 1 && sisa > kode[baris].length()) sisa -= kode[baris++].length();
            sisa = Math.min(sisa, kode[baris].length());
            int awal = Math.max(0, baris - muat + 1);
            for (int i = awal; i <= baris; i++) {
                String isi = i < baris ? kode[i] : kode[i].substring(0, sisa) + (t / 300 % 2 == 0 ? "_" : "");
                p.setColor(i == 0 ? 0xFFFACC15 : i == kode.length - 1 ? 0xFF22C55E : 0xFF7DD3FC);
                c.drawText(isi, tx + dp(12), t0 + dp(46) + (i - awal) * dp(18), p);
            }
            p.setTypeface(android.graphics.Typeface.DEFAULT);

            if (getVisibility() == VISIBLE) postInvalidateOnAnimation();
        }
    }

    private android.graphics.drawable.GradientDrawable kotak(int... warna) {
        android.graphics.drawable.GradientDrawable g = new android.graphics.drawable.GradientDrawable();
        if (warna.length == 1) g.setColor(warna[0]);
        else {
            g.setColors(warna);
            g.setOrientation(android.graphics.drawable.GradientDrawable.Orientation.TL_BR);
        }
        g.setCornerRadius(dp(16));
        return g;
    }

    private void pasang(LinearLayout l, android.view.View v, int tinggi) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, tinggi);
        p.topMargin = dp(16);
        l.addView(v, p);
    }

    private TextView teks(String s, int ukuran, int warna) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(ukuran);
        t.setTextColor(warna);
        t.setGravity(android.view.Gravity.CENTER);
        return t;
    }

    private Button tombol(String s, int... warna) {
        Button t = new Button(this);
        t.setText(s);
        t.setAllCaps(false);
        t.setTextSize(17);
        t.setTextColor(0xFFFFFFFF);
        t.setBackground(kotak(warna));
        return t;
    }

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setGravity(android.view.Gravity.CENTER_HORIZONTAL);
        l.setPadding(dp(24), dp(48), dp(24), dp(24));

        ImageView logo = new ImageView(this);
        logo.setImageResource(R.drawable.ikon);
        l.addView(logo, new LinearLayout.LayoutParams(dp(112), dp(112)));
        pasang(l, teks("HTML ke APK", 28, 0xFFFFFFFF), -2);
        pasang(l, teks("Ubah file HTML menjadi aplikasi Android", 14, 0xFF94A3B8), -2);

        nama = new EditText(this);
        nama.setHint("Nama aplikasi (maks. 30 huruf)");
        nama.setSingleLine();
        nama.setTextColor(0xFFFFFFFF);
        nama.setHintTextColor(0xFF64748B);
        nama.setBackground(kotak(0xFF1E293B));
        nama.setPadding(dp(16), dp(16), dp(16), dp(16));
        pasang(l, nama, -2);

        pilih = tombol("\uD83D\uDCC4  Pilih file HTML", 0xFF334155);
        pilih.setOnClickListener(v -> {
            Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).setType("*/*");
            i.addCategory(Intent.CATEGORY_OPENABLE);
            startActivityForResult(i, 1);
        });
        pasang(l, pilih, dp(56));

        buat = tombol("\uD83D\uDE80  Buat APK", 0xFF6366F1, 0xFF06B6D4);
        buat.setOnClickListener(v -> {
            String n = nama.getText().toString().trim();
            if (html == null || n.isEmpty() || n.length() > 30) {
                status.setText("Isi nama (1-30 huruf) dan pilih file HTML dulu.");
                return;
            }
            prosesApk(n);
        });
        pasang(l, buat, dp(56));

        loading = new Animasi(this);
        loading.setVisibility(android.view.View.GONE);

        status = teks("", 15, 0xFFE2E8F0);
        pasang(l, status, -2);

        ScrollView gulung = new ScrollView(this);
        gulung.setFillViewport(true);
        gulung.setBackgroundColor(0xFF0F172A);
        gulung.addView(l);
        FrameLayout akar = new FrameLayout(this);
        akar.addView(gulung);
        akar.addView(loading, new FrameLayout.LayoutParams(-1, -1));
        setContentView(akar);
    }

    private void sibuk(boolean ya) {
        loading.setVisibility(ya ? android.view.View.VISIBLE : android.view.View.GONE);
        pilih.setEnabled(!ya);
        buat.setEnabled(!ya);
        nama.setEnabled(!ya);
        if (ya) {
            loading.mulai = android.os.SystemClock.uptimeMillis();
            loading.invalidate();
            ((android.view.inputmethod.InputMethodManager) getSystemService(INPUT_METHOD_SERVICE))
                    .hideSoftInputFromWindow(nama.getWindowToken(), 0);
        }
    }

    @Override protected void onActivityResult(int req, int res, Intent data) {
        if (res != RESULT_OK || data == null) return;
        Uri uri = data.getData();
        if (req == 1) {
            try (InputStream in = getContentResolver().openInputStream(uri)) {
                html = baca(in);
                status.setText("\u2705 HTML dipilih (" + html.length + " byte)");
            } catch (Exception e) {
                status.setText("Gagal: " + e);
            }
            return;
        }
        try (InputStream in = new FileInputStream(new File(getCacheDir(), "jadi.apk"));
             OutputStream out = getContentResolver().openOutputStream(uri)) {
            out.write(baca(in));
            status.setText("\uD83C\uDF89 Berhasil disimpan! Buka file APK untuk memasangnya.");
        } catch (Exception e) {
            status.setText("Gagal menyimpan: " + e);
        }
    }

    private void prosesApk(String n) {
        status.setText("");
        sibuk(true);
        new Thread(() -> {
            String gagal = null;
            try {
                long mulai = System.currentTimeMillis();
                buatApk(n);
                // animasi tampil minimal 10 detik
                Thread.sleep(Math.max(0, 10000 - (System.currentTimeMillis() - mulai)));
            } catch (Exception e) {
                gagal = "Gagal: " + e;
            }
            String pesan = gagal;
            runOnUiThread(() -> {
                sibuk(false);
                if (pesan != null) {
                    status.setText(pesan);
                    return;
                }
                Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT)
                        .setType("application/vnd.android.package-archive")
                        .putExtra(Intent.EXTRA_TITLE, n + ".apk");
                i.addCategory(Intent.CATEGORY_OPENABLE);
                startActivityForResult(i, 2);
            });
        }).start();
    }

    private void buatApk(String n) throws Exception {
        String paket = String.format("com.cca.gen.a%010d", Math.abs((long) n.hashCode()) % 10000000000L);
        File mentah = new File(getCacheDir(), "mentah.apk");
        File jadi = new File(getCacheDir(), "jadi.apk");
        jadi.delete();
        try (ZipInputStream in = new ZipInputStream(getAssets().open("template.apk"));
             ZipOutputStream out = new ZipOutputStream(new FileOutputStream(mentah))) {
            ZipEntry e;
            while ((e = in.getNextEntry()) != null) {
                String f = e.getName();
                if (f.startsWith("META-INF/") || f.equals("assets/index.html")) continue;
                byte[] d = baca(in);
                if (f.equals("AndroidManifest.xml")) {
                    ganti(d, "com.cca.gen.a0000000000", paket);
                    ganti(d, "CCAPLACEHOLDERNAMEXXXXXXXXXXXX", String.format("%-30s", n));
                }
                tambah(out, f, d, e.getMethod());
            }
            tambah(out, "assets/index.html", html, ZipEntry.DEFLATED);
        }
        KeyStore ks = KeyStore.getInstance("AndroidKeyStore");
        ks.load(null);
        if (!ks.containsAlias("cca")) {
            KeyPairGenerator g = KeyPairGenerator.getInstance("RSA", "AndroidKeyStore");
            g.initialize(new KeyGenParameterSpec.Builder("cca", KeyProperties.PURPOSE_SIGN)
                    .setKeySize(2048)
                    .setDigests(KeyProperties.DIGEST_SHA256)
                    .setSignaturePaddings(KeyProperties.SIGNATURE_PADDING_RSA_PKCS1)
                    .build());
            g.generateKeyPair();
        }
        ApkSigner.SignerConfig sc = new ApkSigner.SignerConfig.Builder("cca",
                (PrivateKey) ks.getKey("cca", null),
                Collections.singletonList((X509Certificate) ks.getCertificate("cca"))).build();
        new ApkSigner.Builder(Collections.singletonList(sc))
                .setInputApk(mentah).setOutputApk(jadi).setMinSdkVersion(24)
                .setV1SigningEnabled(false).setV2SigningEnabled(true)
                .build().sign();
    }

    private static void tambah(ZipOutputStream out, String f, byte[] d, int metode) throws IOException {
        ZipEntry z = new ZipEntry(f);
        z.setMethod(metode);
        if (metode == ZipEntry.STORED) {
            CRC32 c = new CRC32();
            c.update(d);
            z.setSize(d.length);
            z.setCrc(c.getValue());
        }
        out.putNextEntry(z);
        out.write(d);
        out.closeEntry();
    }

    // Ganti teks UTF-16 dengan teks baru yang panjangnya sama
    private static void ganti(byte[] d, String lama, String baru) throws IOException {
        byte[] a = lama.getBytes(StandardCharsets.UTF_16LE);
        byte[] b = baru.getBytes(StandardCharsets.UTF_16LE);
        boolean ketemu = false;
        for (int i = 0; i <= d.length - a.length; i++) {
            if (Arrays.equals(Arrays.copyOfRange(d, i, i + a.length), a)) {
                System.arraycopy(b, 0, d, i, b.length);
                ketemu = true;
            }
        }
        if (!ketemu) throw new IOException("Penanda tidak ditemukan: " + lama);
    }

    private static byte[] baca(InputStream in) throws IOException {
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        byte[] buf = new byte[8192];
        int n;
        while ((n = in.read(buf)) > 0) o.write(buf, 0, n);
        return o.toByteArray();
    }
}
""")
def vektor(ukuran, isi):
    return ('<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="%ddp" android:height="%ddp" '
            'android:viewportWidth="108" android:viewportHeight="108">%s</vector>' % (ukuran, ukuran, isi))

LATAR = '<path android:fillColor="#6366F1" android:pathData="M0,0h108v108h-108z"/>'
GAMBAR = ('<path android:strokeColor="#FFFFFF" android:strokeWidth="6" android:strokeLineCap="round" android:strokeLineJoin="round" '
          'android:pathData="M42,40L28,54L42,68M66,40L80,54L66,68"/>'
          '<path android:strokeColor="#67E8F9" android:strokeWidth="6" android:strokeLineCap="round" android:pathData="M60,34L48,74"/>')
R = "app/src/main/res/"
tulis(R + "drawable/ikon.xml", vektor(108, LATAR + GAMBAR))
tulis(R + "drawable/latar.xml", vektor(108, LATAR))
tulis(R + "drawable/depan.xml", vektor(108, GAMBAR))
tulis(R + "drawable-v26/ikon.xml", '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">'
      '<background android:drawable="@drawable/latar"/><foreground android:drawable="@drawable/depan"/></adaptive-icon>')
print("Proyek selesai dibuat")
