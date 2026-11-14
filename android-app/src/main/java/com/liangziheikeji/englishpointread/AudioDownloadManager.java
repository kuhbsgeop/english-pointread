package com.liangziheikeji.englishpointread;

import android.content.Context;
import android.os.Handler;
import android.os.Looper;

import org.json.JSONObject;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.util.Locale;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/** Independent optional audio download: small APK, cached playback and a full offline pack. */
final class AudioDownloadManager {
    private static final String HOST = "www.liangziheikeji.com";
    private static final String ROOT = "https://" + HOST + "/english-pointread/";
    /* 2026-11-14 content pass re-recorded clips under the SAME file names, so
       the pack and the per-clip cache use new directory names: devices never
       replay a stale cached clip. PACK_* values are written by
       scripts/build_downloadable_audio_pack.py --update-java after the new
       audio is recorded on the Mac (do not edit by hand). */
    private static final String AUDIO_REVISION = "20261114";
    private static final String PACK_URL = ROOT + "app/EnglishCommunicationIELTS-audio-20261114.zip";
    private static final String PACK_SHA256 = "851631f5c252094867d2e237552af9ad33b663717da1e59937124cadd5a4b379";
    private static final long PACK_BYTES = 145137240L;
    private static final int CLIPS = 8257;
    private static final long AUDIO_BYTES = 144044261L;
    private static final String PACK_NAME = "english-audio-pack-" + AUDIO_REVISION;

    interface Listener {
        void progress(int percent);
        void complete();
        void failed(String reason);
    }

    private final Context context;
    private final Handler main = new Handler(Looper.getMainLooper());
    private final AtomicBoolean downloading = new AtomicBoolean(false);
    private final File packDir;
    private final File singleDir;

    AudioDownloadManager(Context context) {
        this.context = context.getApplicationContext();
        this.packDir = new File(this.context.getFilesDir(), PACK_NAME);
        this.singleDir = new File(this.context.getFilesDir(), "english-audio-cache-" + AUDIO_REVISION);
        final File files = this.context.getFilesDir();
        /* Free space used by the pre-20261114 audio (stale for changed clips). */
        new Thread(() -> {
            deleteTree(new File(files, "english-audio-pack-v1"));
            deleteTree(new File(files, "english-audio-pack-v1.stage"));
            deleteTree(new File(files, "english-audio-pack-v1.zip.part"));
            deleteTree(new File(files, "english-audio-cache"));
        }, "english-audio-cleanup").start();
    }

    boolean installed() {
        return new File(packDir, ".verified-sha256").exists();
    }

    /**
     * Precedence: verified offline pack, previously cached single clips,
     * then HTTPS download and atomically cache for the next offline playback.
     */
    synchronized File resolveClip(String relative) {
        if (!validClip(relative)) return null;
        if (installed()) {
            File bundled = new File(packDir, relative);
            if (bundled.isFile()) return bundled;
        }
        File cached = new File(singleDir, relative);
        if (cached.isFile() && cached.length() > 0) return cached;
        File tmp = new File(cached.getPath() + ".part");
        HttpURLConnection conn = null;
        try {
            if (!cached.getParentFile().exists() && !cached.getParentFile().mkdirs()) return null;
            URL url = new URL(ROOT + "assets/" + relative);
            conn = (HttpURLConnection) url.openConnection();
            conn.setInstanceFollowRedirects(false);
            conn.setConnectTimeout(7000);
            conn.setReadTimeout(12000);
            if (conn.getResponseCode() != 200) return null;
            long announced = conn.getContentLengthLong();
            if (announced <= 0 || announced > 4_000_000L) return null;
            long sum = 0;
            try (InputStream in = conn.getInputStream(); FileOutputStream out = new FileOutputStream(tmp)) {
                byte[] b = new byte[8192];
                int n;
                while ((n = in.read(b)) >= 0) {
                    sum += n;
                    if (sum > 4_000_000L) throw new IOException("clip too large");
                    out.write(b, 0, n);
                }
                out.getFD().sync();
            }
            if (sum != announced || sum == 0) return null;
            if (!tmp.renameTo(cached)) return null;
            return cached;
        } catch (Exception ignored) {
            return null;
        } finally {
            if (conn != null) conn.disconnect();
            if (tmp.exists()) tmp.delete();
        }
    }

    void downloadAll(Listener listener) {
        if (!downloading.compareAndSet(false, true)) return;
        new Thread(() -> {
            try {
                if (!installed()) {
                    downloadArchive(listener);
                    extractVerifiedArchive();
                }
                main.post(listener::complete);
            } catch (Exception e) {
                String description = e.getMessage() == null ? "下载或校验失败，请重试" : e.getMessage();
                main.post(() -> listener.failed(description));
            } finally {
                downloading.set(false);
            }
        }, "english-audio-download").start();
    }

    private void downloadArchive(Listener listener) throws Exception {
        File zip = new File(context.getFilesDir(), PACK_NAME + ".zip.part");
        long offset = zip.exists() ? zip.length() : 0;
        if (offset > PACK_BYTES) { zip.delete(); offset = 0; }
        if (offset == PACK_BYTES) {
            if (PACK_SHA256.equals(sha256(zip))) return;
            zip.delete();
            offset = 0;
        }
        HttpURLConnection conn = (HttpURLConnection) new URL(PACK_URL).openConnection();
        try {
            conn.setInstanceFollowRedirects(false);
            conn.setConnectTimeout(12000);
            conn.setReadTimeout(25000);
            if (offset > 0) conn.setRequestProperty("Range", "bytes=" + offset + "-");
            int response = conn.getResponseCode();
            if (response != 200 && response != 206) throw new IOException("下载服务器不可用");
            if (response == 206) {
                String contentRange = conn.getHeaderField("Content-Range");
                if (contentRange == null || !contentRange.startsWith("bytes " + offset + "-"))
                    throw new IOException("断点续传范围不一致");
            } else if (offset > 0) {
                zip.delete();
                offset = 0;
            }
            long nbytes = offset;
            int last = -1;
            try (InputStream in = conn.getInputStream();
                 FileOutputStream out = new FileOutputStream(zip, offset > 0)) {
                byte[] buf = new byte[32 * 1024];
                int n;
                while ((n = in.read(buf)) != -1) {
                    nbytes += n;
                    if (nbytes > PACK_BYTES) throw new IOException("音频包超过预期大小");
                    out.write(buf, 0, n);
                    int percent = (int) (nbytes * 100 / PACK_BYTES);
                    if (percent != last) {
                        last = percent;
                        final int update = percent;
                        main.post(() -> listener.progress(update));
                    }
                }
                out.getFD().sync();
            }
            if (nbytes != PACK_BYTES) throw new IOException("音频包下载不完整");
            if (!PACK_SHA256.equals(sha256(zip))) {
                zip.delete();
                throw new IOException("音频包 SHA-256 校验失败");
            }
        } finally {
            conn.disconnect();
        }
    }

    private void extractVerifiedArchive() throws Exception {
        File zip = new File(context.getFilesDir(), PACK_NAME + ".zip.part");
        if (!zip.isFile() || !PACK_SHA256.equals(sha256(zip)))
            throw new IOException("音频包校验失败");
        File stage = new File(context.getFilesDir(), PACK_NAME + ".stage");
        deleteTree(stage);
        if (!stage.mkdirs()) throw new IOException("没有足够的存储空间");
        int count = 0;
        long sum = 0;
        boolean manifest = false;
        try {
            try (ZipInputStream in = new ZipInputStream(new FileInputStream(zip))) {
                ZipEntry entry;
                while ((entry = in.getNextEntry()) != null) {
                    String name = entry.getName();
                    if (entry.isDirectory()) throw new IOException("Unexpected archive directory");
                    if ("manifest.json".equals(name)) {
                        java.io.ByteArrayOutputStream manifestData = new java.io.ByteArrayOutputStream();
                        byte[] contents = new byte[512];
                        int size;
                        while ((size = in.read(contents)) != -1) {
                            if (manifestData.size() + size > 4096) throw new IOException("Oversized manifest");
                            manifestData.write(contents, 0, size);
                        }
                        if (manifestData.size() == 0) throw new IOException("Empty manifest");
                        JSONObject o = new JSONObject(manifestData.toString("UTF-8"));
                        if (o.optInt("version") != 1 || o.optInt("fileCount") != CLIPS
                                || o.optLong("totalBytes") != AUDIO_BYTES)
                            throw new IOException("音频清单不匹配");
                        manifest = true;
                        continue;
                    }
                    if (!validClip(name)) throw new IOException("Invalid archive path");
                    File dest = new File(stage, name);
                    if (!dest.getParentFile().exists() && !dest.getParentFile().mkdirs())
                        throw new IOException("磁盘目录创建失败");
                    long length = 0;
                    try (FileOutputStream out = new FileOutputStream(dest)) {
                        byte[] buf = new byte[8192];
                        int n;
                        while ((n = in.read(buf)) != -1) {
                            length += n;
                            sum += n;
                            if (length > 4_000_000L || sum > AUDIO_BYTES)
                                throw new IOException("Invalid archive size");
                            out.write(buf, 0, n);
                        }
                    }
                    count++;
                    if (count > CLIPS) throw new IOException("Too many archive entries");
                    in.closeEntry();
                }
            }
            if (!manifest || count != CLIPS || sum != AUDIO_BYTES)
                throw new IOException("音频文件数量或体积校验失败");
            try (FileOutputStream out = new FileOutputStream(new File(stage, ".verified-sha256"))) {
                out.write(PACK_SHA256.getBytes("UTF-8"));
                out.getFD().sync();
            }
            // Full pack remains usable if interrupted before this rename.
            if (packDir.exists()) deleteTree(packDir);
            if (!stage.renameTo(packDir)) throw new IOException("音频包安装失败");
            zip.delete();
        } catch (Exception e) {
            deleteTree(stage);
            throw e;
        }
    }

    private static boolean validClip(String rel) {
        return rel != null && rel.matches("audio/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\\.(?:mp3|m4a)");
    }

    private static String sha256(File f) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        try (InputStream in = new FileInputStream(f)) {
            byte[] buf = new byte[64 * 1024];
            int n;
            while ((n = in.read(buf)) != -1) md.update(buf, 0, n);
        }
        StringBuilder sb = new StringBuilder();
        for (byte b : md.digest()) sb.append(String.format(Locale.ROOT, "%02x", b & 0xff));
        return sb.toString();
    }

    private static void deleteTree(File file) {
        if (file.isDirectory()) {
            File[] children = file.listFiles();
            if (children != null) for (File c : children) deleteTree(c);
        }
        if (file.exists()) file.delete();
    }
}
