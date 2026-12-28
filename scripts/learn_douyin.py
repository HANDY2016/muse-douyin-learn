#!/usr/bin/env python3
"""抖音链接直达学习工具：链接/口令 -> 原片+抽帧拼图+音频+学习包骨架，一条命令。
用法:
  python3 learn_douyin.py "<抖音分享链接或口令>"
  python3 learn_douyin.py --file <本地mp4>   # 已有原片直接做学习包
边界: 只处理 用户 分享的公开视频, 学习分析用, 不批量/不分发。失败报阶段。
"""
import argparse, json, re, subprocess, sys, pathlib, datetime
ROOT = pathlib.Path.home()/"workspace/douyin_extract"
def run(cmd): 
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: print(r.stdout[-2000:],r.stderr[-2000:],file=sys.stderr)
    return r
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("share",nargs="*"); ap.add_argument("--file")
    a=ap.parse_args()
    if a.file: mp4=pathlib.Path(a.file)
    else:
        if not a.share: ap.error("给链接或 --file")
        text=" ".join(a.share)
        # 抖音文章分享只有口令、无链接: ︽︽<code>︽︽, 拼 v.douyin.com/<code> 跳首页(实测),
        # LinkDigest 明确拒收(文章仅登录App可见)。走 TikHub share_code 接口或 用户 截图兜底。
        if "即可阅读文章" in text and "http" not in text:
            m=re.search(r"[︽※ǚ]{1,2}([A-Za-z0-9]{8,20})[︽※ǚ]{1,2}",text)
            print(json.dumps({"ok":False,"stage":"article_share_code","code":m.group(1) if m else None,
              "fallback":"TikHub fetch_share_info_by_share_code(付费/免费额度待核) 或 用户在App打开后截图/复制正文"},ensure_ascii=False))
            return 2
        before=set(ROOT.rglob("*.mp4")) if ROOT.exists() else set()
        r=run([sys.executable,str(pathlib.Path(__file__).parent/"download_douyin.py")," ".join(a.share),"--output-dir",str(ROOT)])
        if r.returncode: print(json.dumps({"ok":False,"stage":"download"})); return 1
        new=sorted(set(ROOT.rglob("*.mp4"))-before,key=lambda p:p.stat().st_mtime)
        mp4=new[-1] if new else max(ROOT.rglob("*.mp4"),key=lambda p:p.stat().st_mtime)
    if not mp4.exists(): print(json.dumps({"ok":False,"stage":"missing_mp4"})); return 1
    out=ROOT/"learn"/mp4.stem; (out/"frames").mkdir(parents=True,exist_ok=True); (out/"sheets").mkdir(exist_ok=True)
    probe=run(["ffprobe","-v","error","-show_entries","format=duration,size","-of","json",str(mp4)])
    meta=json.loads(probe.stdout or "{}").get("format",{})
    run(["ffmpeg","-y","-v","error","-i",str(mp4),"-vf","fps=1/4,scale=512:-1",str(out/"frames/f_%03d.jpg")])
    run(["ffmpeg","-y","-v","error","-i",str(mp4),"-vf","fps=1/4,scale=384:216,tile=5x4:padding=4:margin=4",str(out/"sheets/sheet_%d.jpg")])
    run(["ffmpeg","-y","-v","error","-i",str(mp4),"-vn","-ac","1","-ar","16000",str(out/"audio.wav")])
    sheets=sorted(str(p) for p in (out/"sheets").glob("*.jpg")); frames=len(list((out/"frames").glob("*.jpg")))
    md=out/"学习包.md"
    md.write_text(f"# 抖音学习包 {mp4.stem}\n\n- 生成: {datetime.datetime.now():%Y-%m-%d %H:%M}\n- 原片: {mp4}\n- 时长: {float(meta.get('duration',0)):.1f}s 大小: {int(meta.get('size',0))//1024}KB\n- 拼图: {len(sheets)} 张 抽帧: {frames} 张 音频: audio.wav(待转写)\n\n## 画面文字(看拼图填)\n\n## 逐字稿(转写后填)\n\n## 要点与可复用\n",encoding="utf-8")
    print(json.dumps({"ok":True,"mp4":str(mp4),"learn_dir":str(out),"sheets":sheets,"frames":frames,"duration_s":round(float(meta.get('duration',0)),1)},ensure_ascii=False))
    return 0
if __name__=="__main__": sys.exit(main())
