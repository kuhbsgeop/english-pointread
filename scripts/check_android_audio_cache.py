#!/usr/bin/env python3
"""Exercise the production cache class on a JVM with fake Android/HTTPS edges.

No device, credentials or real network required. APK/device UI checks are separate.
"""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "com/liangziheikeji/englishpointread/"
STUBS = {
    "android/content/Context.java": """package android.content;
public class Context {
  private final java.io.File dir;
  public Context(java.io.File d) { dir=d; }
  public Context getApplicationContext() { return this; }
  public java.io.File getFilesDir() { return dir; }
}""",
    "android/os/Looper.java": """package android.os;
public class Looper { public static Looper getMainLooper() { return new Looper(); } }""",
    "android/os/Handler.java": """package android.os;
public class Handler {
  public Handler(Looper l) {}
  public boolean post(Runnable r) { r.run(); return true; }
}""",
    "org/json/JSONObject.java": """package org.json;
public class JSONObject {
  public JSONObject(String s) { throw new AssertionError("ZIP path not under test"); }
  public int optInt(String k) { return 0; }
  public long optLong(String k) { return 0; }
}""",
    PACKAGE + "CacheProbe.java": r"""package com.liangziheikeji.englishpointread;
import java.io.*;
import java.net.*;
import java.nio.file.*;
import java.util.*;
public class CacheProbe {
  static boolean online=true;
  static int requests=0, status=200;
  static long announced=4;
  static final byte[] SOUND={1,2,3,4};
  static void require(boolean value,String what) { if(!value)throw new AssertionError(what); }
  static void write(File f,byte[] data) throws Exception {
    f.getParentFile().mkdirs(); Files.write(f.toPath(),data);
  }
  public static void main(String[] args) throws Exception {
    URL.setURLStreamHandlerFactory(protocol -> !"https".equals(protocol)?null:new URLStreamHandler(){
      protected URLConnection openConnection(URL url) throws IOException {
        requests++;
        require(url.getHost().equals("www.liangziheikeji.com"),"HTTPS host");
        require(url.getPath().startsWith("/english-pointread/assets/audio/"),"English-only path");
        if(!online)throw new IOException("offline");
        return new HttpURLConnection(url){
          public void disconnect(){}
          public boolean usingProxy(){return false;}
          public void connect(){}
          public int getResponseCode(){return status;}
          public long getContentLengthLong(){return announced;}
          public InputStream getInputStream(){return new ByteArrayInputStream(SOUND);}
        };
      }
    });
    File dir=new File(args[0]);
    AudioDownloadManager cache=new AudioDownloadManager(new android.content.Context(dir));
    String clip="audio/ipa_sh_isolated.mp3";
    File first=cache.resolveClip(clip);
    require(first!=null && Arrays.equals(Files.readAllBytes(first.toPath()),SOUND),"network clip saved");
    require(requests==1,"one request");
    online=false;
    require(cache.resolveClip(clip).equals(first) && requests==1,"cached offline hit without network");
    require(new AudioDownloadManager(new android.content.Context(dir)).resolveClip(clip).equals(first),"survives manager recreation");
    File pack=new File(dir,"english-audio-pack-v1");
    write(new File(pack,".verified-sha256"),new byte[]{1});
    byte[] old={9,8}; write(new File(pack,"audio/ipa_sh.mp3"),old);
    require(Arrays.equals(Files.readAllBytes(cache.resolveClip("audio/ipa_sh.mp3").toPath()),old),"existing full pack retained");
    require(cache.resolveClip(clip).equals(first),"new ID bypasses old pack and uses single cache");
    require(cache.resolveClip("audio/unheard.mp3")==null,"uncached offline fails safely");
    int before=requests;
    for(String path:new String[]{"../secret.mp3","audio/../secret.mp3","audio/evil.exe","audio//x.mp3"})
      require(cache.resolveClip(path)==null,"invalid path rejected");
    require(requests==before,"invalid paths never request");
    online=true; status=404;
    require(cache.resolveClip("audio/missing.mp3")==null,"404 not cached");
    status=200; announced=8;
    require(cache.resolveClip("audio/truncated.mp3")==null,"truncated not cached");
    require(!new File(dir,"english-audio-cache/audio/truncated.mp3.part").exists(),"partial cleaned");
    announced=4;
    require(cache.resolveClip("audio/truncated.mp3")!=null,"retry after failure succeeds");
    System.out.println("PASS Android production cache: on-demand, offline hit, recreation, old pack, new clip IDs, missing/truncated/retry and invalid paths");
  }
}""",
}


def main():
    java_home = os.environ.get("JAVA_HOME")
    javac = str(Path(java_home) / "bin/javac") if java_home else shutil.which("javac")
    java = str(Path(java_home) / "bin/java") if java_home else shutil.which("java")
    assert javac and java, "JDK required"
    with tempfile.TemporaryDirectory(prefix="english-cache-test-") as temp:
        temp = Path(temp)
        for path, contents in STUBS.items():
            target = temp / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(contents)
        original = ROOT / "android-app/src/main/java" / PACKAGE / "AudioDownloadManager.java"
        shutil.copyfile(original, temp / PACKAGE / original.name)
        subprocess.run([javac, "-d", str(temp / "classes")] +
                       [str(p) for p in temp.rglob("*.java")], check=True)
        subprocess.run([java, "-cp", str(temp / "classes"),
                        "com.liangziheikeji.englishpointread.CacheProbe", str(temp / "files")], check=True)
    activity = (ROOT / "android-app/src/main/java" / PACKAGE / "MainActivity.java").read_text()
    on_create = activity.split("protected void onCreate(", 1)[1].split("private void addDownloadControl", 1)[0]
    assert "addDownloadControl(" not in on_create, "Offline full-pack button must stay hidden"
    assert "new AudioDownloadManager(this)" in on_create
    assert "return bundledLearningAsset(request)" in on_create
    print("PASS hidden download control; audio request interception retained (source check)")


if __name__ == "__main__":
    main()
