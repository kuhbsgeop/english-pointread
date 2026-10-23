package com.liangziheikeji.englishpointread;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.DownloadManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.PackageInfo;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.Settings;
import android.widget.Toast;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.util.Locale;

/**
 * Independent, user-approved APK OTA. Android package installer always
 * requires user consent; updates must be signed with the same release key.
 */
final class UpdateManager {
    private static final String HOST = "www.liangziheikeji.com";
    private static final String PREFIX = "/english-pointread/app/";
    private static final String LATEST = "https://" + HOST + PREFIX + "latest.json";
    private final Activity activity;
    private BroadcastReceiver receiver;

    UpdateManager(Activity activity) { this.activity = activity; }

    void check() {
        new Thread(() -> {
            HttpURLConnection conn = null;
            try {
                conn = (HttpURLConnection) new URL(LATEST).openConnection();
                conn.setConnectTimeout(6000);
                conn.setReadTimeout(7000);
                conn.setUseCaches(false);
                if (conn.getResponseCode() != 200) return;
                try (InputStream stream = conn.getInputStream();
                     ByteArrayOutputStream bytes = new ByteArrayOutputStream()) {
                    byte[] buf = new byte[1024];
                    int n;
                    while ((n = stream.read(buf)) != -1) {
                        if (bytes.size() + n > 8192) return;
                        bytes.write(buf, 0, n);
                    }
                    JSONObject data = new JSONObject(bytes.toString("UTF-8"));
                    int incoming = data.optInt("versionCode", 0);
                    String name = data.optString("versionName", "");
                    String download = data.optString("apkUrl", "");
                    String hash = data.optString("sha256", "").toLowerCase(Locale.ROOT);
                    Uri uri = Uri.parse(download);
                    if (incoming <= currentVersion()
                            || !"https".equals(uri.getScheme())
                            || !HOST.equals(uri.getHost())
                            || !uri.getPath().startsWith(PREFIX)
                            || !uri.getPath().endsWith(".apk")
                            || !hash.matches("[0-9a-f]{64}")) return;
                    activity.runOnUiThread(() -> {
                        if (!activity.isFinishing()) new AlertDialog.Builder(activity)
                                .setTitle("发现新版本 " + name)
                                .setMessage("英语沟通过雅思有新版本，是否下载并安装？安装需要您在系统界面确认。")
                                .setNegativeButton("下次再说", null)
                                .setPositiveButton("更新", (dialog, which) -> download(uri, hash))
                                .show();
                    });
                }
            } catch (Exception ignored) {
                // Network loss must never block the learning page.
            } finally {
                if (conn != null) conn.disconnect();
            }
        }, "english-ota-check").start();
    }

    private int currentVersion() {
        try {
            PackageInfo info = activity.getPackageManager().getPackageInfo(activity.getPackageName(), 0);
            if (Build.VERSION.SDK_INT >= 28) {
                return (int) info.getLongVersionCode();
            }
            return info.versionCode;
        } catch (Exception ignored) { return 0; }
    }

    private void download(Uri url, String expectedSha256) {
        try {
            DownloadManager manager = (DownloadManager) activity.getSystemService(Context.DOWNLOAD_SERVICE);
            if (manager == null) return;
            DownloadManager.Request request = new DownloadManager.Request(url);
            request.setTitle("英语沟通过雅思更新");
            request.setDescription("下载完成后请确认安装");
            request.setMimeType("application/vnd.android.package-archive");
            request.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            request.setDestinationInExternalFilesDir(activity, Environment.DIRECTORY_DOWNLOADS, "EnglishCommunicationIELTS-update.apk");
            long id = manager.enqueue(request);
            receiver = new BroadcastReceiver() {
                @Override
                public void onReceive(Context context, Intent intent) {
                    if (!DownloadManager.ACTION_DOWNLOAD_COMPLETE.equals(intent.getAction())
                            || intent.getLongExtra(DownloadManager.EXTRA_DOWNLOAD_ID, -1) != id) return;
                    activity.unregisterReceiver(this);
                    receiver = null;
                    new Thread(() -> verifyAndInstall(manager, id, expectedSha256), "english-ota-verify").start();
                }
            };
            IntentFilter filter = new IntentFilter(DownloadManager.ACTION_DOWNLOAD_COMPLETE);
            // DownloadManager runs outside our UID. Keep accepting its system
            // broadcast; the receiver still checks our download ID and SHA-256.
            if (Build.VERSION.SDK_INT >= 33) {
                activity.registerReceiver(receiver, filter, Context.RECEIVER_EXPORTED);
            } else {
                registerLegacyDownloadReceiver(filter);
            }
            Toast.makeText(activity, "正在下载更新包", Toast.LENGTH_SHORT).show();
        } catch (Exception e) {
            Toast.makeText(activity, "更新下载失败，请稍后重试", Toast.LENGTH_LONG).show();
        }
    }

    // Only called on API 24–32, before explicit export flags were introduced.
    @android.annotation.SuppressLint("UnspecifiedRegisterReceiverFlag")
    private void registerLegacyDownloadReceiver(IntentFilter filter) {
        activity.registerReceiver(receiver, filter);
    }

    private void verifyAndInstall(DownloadManager manager, long id, String expectedSha256) {
        try {
            DownloadManager.Query query = new DownloadManager.Query().setFilterById(id);
            try (android.database.Cursor c = manager.query(query)) {
                if (c == null || !c.moveToFirst()
                        || c.getInt(c.getColumnIndexOrThrow(DownloadManager.COLUMN_STATUS))
                           != DownloadManager.STATUS_SUCCESSFUL) return;
            }
            Uri apk = manager.getUriForDownloadedFile(id);
            if (apk == null) return;
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            try (InputStream in = activity.getContentResolver().openInputStream(apk)) {
                if (in == null) return;
                byte[] data = new byte[8192];
                int len;
                while ((len = in.read(data)) != -1) md.update(data, 0, len);
            }
            StringBuilder actual = new StringBuilder();
            for (byte b : md.digest()) actual.append(String.format(Locale.ROOT, "%02x", b & 0xff));
            if (!expectedSha256.equals(actual.toString())) {
                activity.runOnUiThread(() -> Toast.makeText(activity, "校验失败，更新包未安装", Toast.LENGTH_LONG).show());
                return;
            }
            activity.runOnUiThread(() -> {
                if (Build.VERSION.SDK_INT >= 26 && !activity.getPackageManager().canRequestPackageInstalls()) {
                    Toast.makeText(activity, "请允许此应用安装更新包，再重新检查更新", Toast.LENGTH_LONG).show();
                    Intent permission = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                            Uri.parse("package:" + activity.getPackageName()));
                    activity.startActivity(permission);
                    return;
                }
                Intent install = new Intent(Intent.ACTION_VIEW);
                install.setDataAndType(apk, "application/vnd.android.package-archive");
                install.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                activity.startActivity(install);
            });
        } catch (Exception ignored) {
            activity.runOnUiThread(() -> Toast.makeText(activity, "无法安装更新包，请重试", Toast.LENGTH_LONG).show());
        }
    }

    void stop() {
        if (receiver != null) {
            try { activity.unregisterReceiver(receiver); } catch (Exception ignored) { }
            receiver = null;
        }
    }
}
