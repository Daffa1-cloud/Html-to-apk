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
tulis("app/src/main/AndroidManifest.xml", MANIFEST % (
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

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(48, 96, 48, 48);
        nama = new EditText(this);
        nama.setHint("Nama aplikasi (maks. 30 huruf)");
        l.addView(nama);
        Button pilih = new Button(this);
        pilih.setText("1. Pilih file HTML");
        pilih.setOnClickListener(v -> {
            Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).setType("*/*");
            i.addCategory(Intent.CATEGORY_OPENABLE);
            startActivityForResult(i, 1);
        });
        l.addView(pilih);
        Button buat = new Button(this);
        buat.setText("2. Buat APK");
        buat.setOnClickListener(v -> {
            String n = nama.getText().toString().trim();
            if (html == null || n.isEmpty() || n.length() > 30) {
                status.setText("Isi nama (1-30 huruf) dan pilih file HTML dulu.");
                return;
            }
            Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT)
                    .setType("application/vnd.android.package-archive")
                    .putExtra(Intent.EXTRA_TITLE, n + ".apk");
            i.addCategory(Intent.CATEGORY_OPENABLE);
            startActivityForResult(i, 2);
        });
        l.addView(buat);
        status = new TextView(this);
        l.addView(status);
        setContentView(l);
    }

    @Override protected void onActivityResult(int req, int res, Intent data) {
        if (res != RESULT_OK || data == null) return;
        Uri uri = data.getData();
        try {
            if (req == 1) {
                try (InputStream in = getContentResolver().openInputStream(uri)) {
                    html = baca(in);
                }
                status.setText("HTML dipilih (" + html.length + " byte)");
            } else {
                buatApk(uri);
                status.setText("Berhasil! Buka file APK itu untuk memasangnya.");
            }
        } catch (Exception e) {
            status.setText("Gagal: " + e);
        }
    }

    private void buatApk(Uri tujuan) throws Exception {
        String n = nama.getText().toString().trim();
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
        try (InputStream in = new FileInputStream(jadi);
             OutputStream out = getContentResolver().openOutputStream(tujuan)) {
            out.write(baca(in));
        }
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
print("Proyek selesai dibuat")
