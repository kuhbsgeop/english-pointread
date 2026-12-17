package com.liangziheikeji.englishpointread;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.content.pm.ActivityInfo;
import android.os.Build;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;

public final class MainActivity extends Activity {
    private static final String START_URL =
            "https://www.liangziheikeji.com/english-pointread/";
    private WebView webView;
    private UpdateManager updater;
    private AudioDownloadManager audioDownloads;
    private android.widget.Button downloadButton;
    private boolean palaceViewerOpen = false;
    private boolean keepScreenOn = false;
    /** API 33+ callback object. Kept as Object so older devices never resolve the class. */
    private Object palaceBackCallback;

    /**
     * Small page bridge (window.EPAndroid): the memory-palace viewer asks for a
     * landscape, immersive Activity while it is open, and the page asks to keep
     * the screen on while the palace or a read-through is on screen. Only
     * pages on the app's own origin are ever loaded in this WebView.
     */
    private final class PageBridge {
        @JavascriptInterface
        public void setPalaceViewer(boolean open) {
            runOnUiThread(() -> applyPalaceViewer(open));
        }

        @JavascriptInterface
        public void setKeepScreenOn(boolean on) {
            runOnUiThread(() -> applyKeepScreenOn(on));
        }
    }

    private void applyPalaceViewer(boolean open) {
        palaceViewerOpen = open;
        // Sensor landscape stays landscape when the phone is turned, and still
        // flips between the two landscape directions. UNSPECIFIED restores the
        // previous free orientation when the viewer closes.
        setRequestedOrientation(open ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
                : ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED);
        if (Build.VERSION.SDK_INT >= 28) {
            WindowManager.LayoutParams attrs = getWindow().getAttributes();
            attrs.layoutInDisplayCutoutMode = open
                    ? WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
                    : WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_DEFAULT;
            getWindow().setAttributes(attrs);
        }
        applyImmersive(open);
        syncPalaceBackLock(open);
    }

    /** While the viewer is open, predictive back and the system back gesture do nothing. */
    private void syncPalaceBackLock(boolean open) {
        if (Build.VERSION.SDK_INT < 33) return;
        if (open) {
            if (palaceBackCallback != null) return;
            android.window.OnBackInvokedCallback callback = new android.window.OnBackInvokedCallback() {
                @Override public void onBackInvoked() { /* viewer stays open; only × closes it */ }
            };
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                    android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT, callback);
            palaceBackCallback = callback;
        } else if (palaceBackCallback != null) {
            getOnBackInvokedDispatcher().unregisterOnBackInvokedCallback(
                    (android.window.OnBackInvokedCallback) palaceBackCallback);
            palaceBackCallback = null;
        }
    }

    @SuppressWarnings("deprecation")
    private void applyImmersive(boolean immersive) {
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(!immersive);
            WindowInsetsController controller = getWindow().getInsetsController();
            if (controller == null) return;
            if (immersive) {
                controller.hide(WindowInsets.Type.systemBars());
                controller.setSystemBarsBehavior(
                        WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
            } else {
                controller.show(WindowInsets.Type.systemBars());
            }
        } else {
            View decor = getWindow().getDecorView();
            decor.setSystemUiVisibility(immersive
                    ? View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                    | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                    : View.SYSTEM_UI_FLAG_VISIBLE);
        }
    }

    private void applyKeepScreenOn(boolean on) {
        keepScreenOn = on;
        if (on) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        webView = new WebView(this);
        webView.setBackgroundColor(0xfff4f2ec);
        webView.setOverScrollMode(WebView.OVER_SCROLL_NEVER);
        audioDownloads = new AudioDownloadManager(this);
        android.widget.FrameLayout root = new android.widget.FrameLayout(this);
        root.addView(webView, new android.widget.FrameLayout.LayoutParams(-1, -1));
        setContentView(root);
        // Offline full-pack button intentionally hidden; normal audio is downloaded
        // and cached automatically during listening.

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        // 连续朗读由网页内的播放按钮控制，不在页面启动时自动播放。
        settings.setMediaPlaybackRequiresUserGesture(false);
        // Page pinch-zoom is off. The palace viewer handles two-finger zoom itself
        // and refuses to shrink the picture below its fit size.
        settings.setSupportZoom(false);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);

        webView.addJavascriptInterface(new PageBridge(), "EPAndroid");
        webView.setWebChromeClient(new WebChromeClient());
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                return bundledLearningAsset(request);
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                if (!request.isForMainFrame()) return false;
                Uri uri = request.getUrl();
                if ("https".equalsIgnoreCase(uri.getScheme())
                        && "www.liangziheikeji.com".equalsIgnoreCase(uri.getHost())
                        && uri.getPath() != null
                        && uri.getPath().startsWith("/english-pointread/")) {
                    return false;
                }
                if ("https".equalsIgnoreCase(uri.getScheme())
                        || "http".equalsIgnoreCase(uri.getScheme())) {
                    try {
                        startActivity(new Intent(Intent.ACTION_VIEW, uri));
                    } catch (Exception ignored) { }
                }
                return true;
            }
        });
        // Always restore from the offline APK after Activity recreation;
        // the study position and visited words persist in localStorage.
        loadBundledPage();
        updater = new UpdateManager(this);
        updater.check();
    }

    private void addDownloadControl(android.widget.FrameLayout root) {
        if (audioDownloads.installed()) return;
        downloadButton = new android.widget.Button(this);
        downloadButton.setText("↓ 离线音频");
        downloadButton.setAllCaps(false);
        downloadButton.setTextSize(12);
        downloadButton.setMinHeight(0);
        downloadButton.setMinimumHeight(0);
        downloadButton.setPadding(8, 0, 8, 0);
        downloadButton.setAlpha(0.93f);
        int dp = (int) getResources().getDisplayMetrics().density;
        android.widget.FrameLayout.LayoutParams lp = new android.widget.FrameLayout.LayoutParams(
                android.widget.FrameLayout.LayoutParams.WRAP_CONTENT,
                40 * dp, android.view.Gravity.TOP | android.view.Gravity.END);
        lp.topMargin = 51 * dp;
        lp.rightMargin = 8 * dp;
        root.addView(downloadButton, lp);
        downloadButton.setOnClickListener(view -> new android.app.AlertDialog.Builder(this)
                .setTitle("下载离线音频")
                .setMessage("App 已是轻量安装版。可以联网直接点读并自动缓存播放过的声音。"
                        + "也可以一次下载约 100 MB 的全部音频，之后不联网也能学习。"
                        + "请确保手机有约 220 MB 空余空间，建议使用 Wi-Fi。")
                .setNegativeButton("稍后", null)
                .setPositiveButton("下载全部", (dialog, which) -> {
                    downloadButton.setEnabled(false);
                    downloadButton.setText("音频 0%");
                    audioDownloads.downloadAll(new AudioDownloadManager.Listener() {
                        @Override public void progress(int percent) {
                            if (downloadButton != null) downloadButton.setText("音频 " + percent + "%");
                        }
                        @Override public void complete() {
                            if (downloadButton != null) downloadButton.setVisibility(android.view.View.GONE);
                            android.widget.Toast.makeText(MainActivity.this,
                                    "全部音频已下载，可断网学习", android.widget.Toast.LENGTH_LONG).show();
                        }
                        @Override public void failed(String reason) {
                            if (downloadButton != null) {
                                downloadButton.setEnabled(true);
                                downloadButton.setText("↓ 重试音频");
                            }
                            android.widget.Toast.makeText(MainActivity.this,
                                    "音频下载未完成：" + reason, android.widget.Toast.LENGTH_LONG).show();
                        }
                    });
                }).show());
    }

    /** Load the bundled learning UI with an HTTPS base; all local assets are intercepted above. */
    private void loadBundledPage() {
        try (InputStream input = getAssets().open("index.html");
             ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[8192];
            int read;
            while ((read = input.read(buffer)) != -1) output.write(buffer, 0, read);
            String html = output.toString("UTF-8");
            webView.loadDataWithBaseURL(START_URL, html, "text/html", "UTF-8", START_URL);
        } catch (IOException e) {
            // If the bundled HTML is missing, preserve a working online fallback.
            webView.loadUrl(START_URL);
        }
    }


    /**
     * Keep the HTTPS origin to preserve localStorage. Vocabulary scripts come
     * from the APK; audio uses downloaded private files or is fetched once and
     * cached on demand. No 100MB audio bundle inside the APK.
     */
    private WebResourceResponse bundledLearningAsset(WebResourceRequest request) {
        Uri uri = request.getUrl();
        if (!"https".equalsIgnoreCase(uri.getScheme())
                || !"www.liangziheikeji.com".equalsIgnoreCase(uri.getHost())
                || uri.getPort() != -1) return null;
        final String prefix = "/english-pointread/assets/";
        String path = uri.getPath();
        if (path == null || !path.startsWith(prefix)) return null;
        String relative = path.substring(prefix.length());
        boolean audio = relative.startsWith("audio/");
        boolean scene = relative.matches("scenes/[A-Za-z0-9_\\-]+\\.webp");
        if (!audio && !scene && !"ielts45.js".equals(relative)
                && !"topic_learning.js".equals(relative)
                && !"sentence_patterns.js".equals(relative)
                && !"vocab60.js".equals(relative)
                && !"palace_scenes.js".equals(relative)
                && !"palace_gallery.js".equals(relative)) return null;
        if (relative.contains("..") || relative.contains("\\")
                || relative.startsWith("/") || relative.contains("//")) return missingAsset();
        String mime = relative.endsWith(".mp3") ? "audio/mpeg"
                : relative.endsWith(".m4a") ? "audio/mp4"
                : relative.endsWith(".js") ? "application/javascript"
                : scene ? "image/webp" : null;
        if (mime == null || (audio && !(relative.endsWith(".mp3")
                || relative.endsWith(".m4a")))) return missingAsset();
        InputStream input;
        try {
            if (audio) {
                java.io.File clip = audioDownloads.resolveClip(relative);
                if (clip == null) return missingAsset();
                input = new java.io.FileInputStream(clip);
            } else {
                input = getAssets().open("assets/" + relative);
            }
        } catch (IOException e) {
            return missingAsset();
        }
        try (InputStream in = input) {
            // Individual clips are small; a bounded byte array also permits
            // byte-range responses for WebView media fallback playback.
            ByteArrayOutputStream bytes = new ByteArrayOutputStream();
            byte[] buffer = new byte[8192];
            int count;
            while ((count = in.read(buffer)) != -1) {
                if (bytes.size() + count > 4 * 1024 * 1024) return missingAsset();
                bytes.write(buffer, 0, count);
            }
            byte[] data = bytes.toByteArray();
            java.util.Map<String, String> headers = new java.util.HashMap<>();
            headers.put("Accept-Ranges", "bytes");
            headers.put("Cache-Control", "public, max-age=86400");
            headers.put("Content-Type", mime);
            headers.put("Content-Length", String.valueOf(data.length));
            String range = null;
            for (java.util.Map.Entry<String, String> h : request.getRequestHeaders().entrySet()) {
                if ("range".equalsIgnoreCase(h.getKey())) { range = h.getValue(); break; }
            }
            if (range != null && range.matches("bytes=[0-9]+-[0-9]*") && data.length > 0) {
                String[] bounds = range.substring(6).split("-", -1);
                long start = Long.parseLong(bounds[0]);
                long end = bounds[1].isEmpty() ? data.length - 1 :
                        Math.min(Long.parseLong(bounds[1]), data.length - 1);
                if (start >= data.length || start > end) {
                    headers.put("Content-Range", "bytes */" + data.length);
                    headers.put("Content-Length", "0");
                    return new WebResourceResponse(mime, null, 416, "Range Not Satisfiable",
                            headers, new java.io.ByteArrayInputStream(new byte[0]));
                }
                int from = (int) start, length = (int) (end - start + 1);
                headers.put("Content-Range", "bytes " + start + "-" + end + "/" + data.length);
                headers.put("Content-Length", String.valueOf(length));
                return new WebResourceResponse(mime, null, 206, "Partial Content", headers,
                        new java.io.ByteArrayInputStream(data, from, length));
            }
            return new WebResourceResponse(mime, null, 200, "OK", headers,
                    new java.io.ByteArrayInputStream(data));
        } catch (IOException | NumberFormatException e) {
            return missingAsset();
        }
    }

    private static WebResourceResponse missingAsset() {
        java.util.Map<String, String> headers = new java.util.HashMap<>();
        headers.put("Cache-Control", "no-store");
        return new WebResourceResponse("text/plain", "UTF-8", 404, "Not Found",
                headers, new java.io.ByteArrayInputStream(new byte[0]));
    }

    @Override
    public boolean dispatchKeyEvent(KeyEvent event) {
        // Hardware and gesture-navigation back must not leave the palace viewer.
        if (palaceViewerOpen && event.getKeyCode() == KeyEvent.KEYCODE_BACK) return true;
        return super.dispatchKeyEvent(event);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (palaceViewerOpen) return;
        // 优先关掉卡片翻页层，而不是误退出学习。记忆宫殿全屏不在这里关。
        webView.evaluateJavascript(
                "(function(){var p=document.getElementById('pager');" +
                "if(p&&!p.hidden&&typeof closePager==='function'){closePager();return 'pager';}" +
                "return 'none';})()",
                result -> {
                    if ("\"pager\"".equals(result)) return;
                    if (webView.canGoBack()) webView.goBack();
                    else finish();
                }
        );
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus && palaceViewerOpen) applyImmersive(true);
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (webView != null) {
            webView.onResume();
            webView.resumeTimers();
        }
        applyKeepScreenOn(keepScreenOn);
        if (palaceViewerOpen) applyImmersive(true);
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        webView.saveState(outState);
        super.onSaveInstanceState(outState);
    }

    @Override
    protected void onDestroy() {
        if (updater != null) updater.stop();
        if (webView != null) {
            webView.stopLoading();
            webView.destroy();
        }
        super.onDestroy();
    }
}
