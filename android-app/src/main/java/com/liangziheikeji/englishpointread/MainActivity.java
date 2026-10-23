package com.liangziheikeji.englishpointread;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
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

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        webView = new WebView(this);
        webView.setBackgroundColor(0xfff4f2ec);
        webView.setOverScrollMode(WebView.OVER_SCROLL_NEVER);
        setContentView(webView);

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        // 连续朗读由网页内的播放按钮控制，不在页面启动时自动播放。
        settings.setMediaPlaybackRequiresUserGesture(false);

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
     * Serve the bundled vocabulary scripts and audio from the APK while keeping
     * the app's original HTTPS origin. This preserves localStorage and lets
     * fetch(), Web Audio and the HTMLAudioElement work with no connection.
     * A missing packaged file returns 404 rather than silently using network.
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
        if (!audio && !"ielts45.js".equals(relative)
                && !"topic_learning.js".equals(relative)) return null;
        if (relative.contains("..") || relative.contains("\\")
                || relative.startsWith("/") || relative.contains("//")) return missingAsset();
        String mime = relative.endsWith(".mp3") ? "audio/mpeg"
                : relative.endsWith(".m4a") ? "audio/mp4"
                : relative.endsWith(".js") ? "application/javascript" : null;
        if (mime == null || (audio && !(relative.endsWith(".mp3")
                || relative.endsWith(".m4a")))) return missingAsset();
        try (InputStream in = getAssets().open("assets/" + relative)) {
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
    public void onBackPressed() {
        // 优先关掉卡片翻页层，而不是误退出学习。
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
