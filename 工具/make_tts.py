# -*- coding: utf-8 -*-
r"""第二批配音：edge-tts 为主，piper 本地离线兜底；按诗分配音色。

音色分配（用户定调）：抒情用「晓伊」zh-CN-XiaoyiNeural，叙事用「云夏」zh-CN-YunxiaNeural。
edge-tts 没有叫「晓夏」的音色，最接近的是少年男声 Yunxia（云夏）。

产出（与第一批同名同规格，交给 build_new_poems.py 转 m4a）：
  素材库/诗词/{num}_{name}/音频/{num}-1..N.wav   逐句
  素材库/诗词/{num}_{name}/音频/{num}-full.wav   整首（句间留 1.6s 静默）
规格：48kHz / 单声道 / 16bit，逐条做 RMS 归一（-20 dBFS）。

用法：
  python 工具\make_tts.py              全部八首
  python 工具\make_tts.py 11 12        指定诗
  python 工具\make_tts.py 11 -f        强制重做（默认已存在则跳过）
  python 工具\make_tts.py 11 --piper   用本地 piper 模型合成（断网兜底 / 对照试听）
"""
import asyncio, os, subprocess, sys, wave
import numpy as np

ROOT = r"D:\Doubao\活学活用\儿童学习平台"
SRC = os.path.join(ROOT, "素材库", "诗词")
TMP = os.path.join(ROOT, "素材库", "_tmp_tts")
FFMPEG = r"C:\Users\win\tools\ffmpeg\ffmpeg.exe"
PIPER_MODEL = r"C:\Users\win\tools\piper\zh_CN-huayan-medium.onnx"

VOICES = {"xiaoyi": "zh-CN-XiaoyiNeural", "yunxia": "zh-CN-YunxiaNeural"}
RATE = "-10%"          # 整体放慢一成，儿童听得清
SR = 48000
GAP = 1.6              # 句间静默（秒）
HEAD, TAIL = 1.0, 1.8  # 整首首尾留白

POEMS = [
 dict(id="11", name="江南", voice="xiaoyi", note="抒情·明快",
      lines=["江南可采莲，", "莲叶何田田。", "鱼戏莲叶间。",
             "鱼戏莲叶东，", "鱼戏莲叶西，", "鱼戏莲叶南，", "鱼戏莲叶北。"]),
 dict(id="12", name="悯农", voice="yunxia", note="叙事·沉",
      lines=["锄禾日当午，", "汗滴禾下土。", "谁知盘中餐，", "粒粒皆辛苦。"]),
 dict(id="13", name="画鸡", voice="yunxia", note="叙事·收着念到最后一句放开",
      lines=["头上红冠不用裁，", "满身雪白走将来。", "平生不敢轻言语，", "一叫千门万户开。"]),
 dict(id="14", name="画", voice="xiaoyi", note="抒情·静",
      lines=["远看山有色，", "近听水无声。", "春去花还在，", "人来鸟不惊。"]),
 dict(id="15", name="风", voice="yunxia", note="叙事·四句四种力；斜按用户口径读 xiá",
      # 每句可写成 (显示文本, 送进 TTS 的文本)；「斜」要读 xiá，用「霞」的音
      lines=["解落三秋叶，", "能开二月花。", "过江千尺浪，", ("入竹万竿斜。", "入竹万竿霞。")]),
 dict(id="16", name="古朗月行", voice="xiaoyi", note="抒情·孩子口吻",
      lines=["小时不识月，", "呼作白玉盘。", "又疑瑶台镜，", "飞在青云端。"]),
 dict(id="17", name="赠汪伦", voice="xiaoyi", note="抒情·末句放慢",
      lines=["李白乘舟将欲行，", "忽闻岸上踏歌声。", "桃花潭水深千尺，", "不及汪伦送我情。"]),
 dict(id="18", name="寻隐者不遇", voice="xiaoyi", note="抒情·一问三答",
      lines=["松下问童子，", "言师采药去。", "只在此山中，", "云深不知处。"]),
]


def poem_dir(num, name):
    d = os.path.join(SRC, f"{num}_{name}", "音频")
    os.makedirs(d, exist_ok=True)
    return d


def ff(args):
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error"] + args, check=True)


def to_wav(src, dst):
    """any -> 48k/mono/s16 wav"""
    ff(["-i", src, "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", "-c:a", "pcm_s16le", dst])


def read_wav(p):
    with wave.open(p, "rb") as w:
        n, sw, ch = w.getnframes(), w.getsampwidth(), w.getnchannels()
        raw = w.readframes(n)
    a = np.frombuffer(raw, dtype="<i2" if sw == 2 else "<i4").astype(np.float64)
    if sw == 4:
        a /= 65536.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sw


def write_wav(p, a, sw=2):
    """a 为满量程 [-1,1] 浮点"""
    a = np.clip(a * 32768.0, -32768, 32767).astype("<i2")
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(sw); w.setframerate(SR)
        w.writeframes(a.tobytes())


def normalize(p, target_db=-18.0, peak_db=-3.0):
    """按 RMS 归一到 target_db（dBFS），并压峰值不超过 peak_db。"""
    a, _ = read_wav(p)
    x = a / 32768.0
    if len(x) == 0:
        return 1.0
    rms = np.sqrt(np.mean(x ** 2))
    if rms < 1e-5:
        print("    [警告] 采样几乎全零，检查上游解码", os.path.basename(p))
        return 1.0
    gain = 10 ** (target_db / 20) / rms
    peak = np.max(np.abs(x))
    if peak * gain > 10 ** (peak_db / 20):
        gain = 10 ** (peak_db / 20) / peak
    if abs(gain - 1.0) > 0.02:
        write_wav(p, x * gain)
    return gain


async def edge_line(text, voice, mp3):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=RATE).save(mp3)


def piper_line(text, wav_path):
    from piper import PiperVoice
    global _PIPER
    try:
        v = _PIPER
    except NameError:
        v = _PIPER = PiperVoice.load(PIPER_MODEL)
    raw = wav_path + ".raw.wav"
    with wave.open(raw, "wb") as w:
        v.synthesize_wav(text, w)
    to_wav(raw, wav_path)
    os.remove(raw)


def synth_line(text, wav_path, voice_key, force_piper=False):
    mp3 = wav_path + ".mp3"
    if force_piper:
        piper_line(text, wav_path)
        return "piper"
    try:
        asyncio.run(edge_line(text, VOICES[voice_key], mp3))
        if os.path.getsize(mp3) < 2000:
            raise RuntimeError("产物过小")
        to_wav(mp3, wav_path)
        os.remove(mp3)
        return "edge"
    except Exception as e:
        print(f"    edge 失败({e})，回退 piper")
        if os.path.exists(mp3):
            os.remove(mp3)
        piper_line(text, wav_path)
        return "piper"


def build_full(line_wavs, out):
    gap = np.zeros(int(SR * GAP))
    head = np.zeros(int(SR * HEAD))
    tail = np.zeros(int(SR * TAIL))
    parts = [head]
    for i, p in enumerate(line_wavs):
        a, _ = read_wav(p)
        parts.append(a / 32768.0)
        parts.append(tail if i == len(line_wavs) - 1 else gap)
    write_wav(out, np.concatenate(parts))


def dur(p):
    with wave.open(p, "rb") as w:
        return w.getnframes() / w.getframerate()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    force = "-f" in sys.argv
    use_piper = "--piper" in sys.argv
    os.makedirs(TMP, exist_ok=True)
    poems = [p for p in POEMS if not args or p["id"] in args]
    os.environ.setdefault("PIPER_USE_PIPER", "1")

    rows = []
    for p in poems:
        d = poem_dir(p["id"], p["name"])
        wavs, engines, ok = [], set(), True
        for i, item in enumerate(p["lines"], 1):
            text, spoken = (item, item) if isinstance(item, str) else item
            path = os.path.join(d, f"{p['id']}-{i}.wav")
            if force or not os.path.exists(path) or os.path.getsize(path) < 10000:
                eng = synth_line(spoken, path, p["voice"], use_piper)
                engines.add(eng)
            else:
                engines.add("已有")
            normalize(path)
            wavs.append(path)
        full = os.path.join(d, f"{p['id']}-full.wav")
        build_full(wavs, full)
        rows.append((p["id"], p["name"], VOICES[p["voice"]], "/".join(sorted(engines)),
                     len(p["lines"]), dur(full), sum(dur(w) for w in wavs)))
        print(f"{p['id']} {p['name']}: {len(p['lines'])}句 {dur(full):.1f}s  [{'/'.join(sorted(engines))}]")

    # 清单
    md = os.path.join(SRC, "_配音清单_第二批.md")
    with open(md, "w", encoding="utf-8") as f:
        f.write("# 第二批配音清单（AI 合成）\n\n")
        f.write(f"引擎：edge-tts（rate {RATE}）；兜底 piper zh_CN-huayan-medium（本地离线）。\n")
        f.write("规格：48kHz 单声道 16bit，逐句 RMS 归一；句间 1.6s、首 1.0s、尾 1.8s。\n\n")
        f.write("| 编号 | 诗 | 音色 | 引擎 | 句数 | 整首时长 | 纯语音 |\n|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write(f"| {r[0]} | {r[1]} | {r[2].replace('zh-CN-', '').replace('Neural', '')} | {r[3]} | {r[4]} | {r[5]:.1f}s | {r[6]:.1f}s |\n")
    print("清单 ->", md)


if __name__ == "__main__":
    main()
