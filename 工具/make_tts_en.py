# -*- coding: utf-8 -*-
r"""英语模块配音：edge-tts 为主，piper 本地离线兜底。

音色（用户定调）：童声英音 en-GB-MaisieNeural。
备选美音 en-US-AnaNeural —— 改 VOICE_KEY 一行即可整册重出。

产出：
  素材库/英语/{unit}/音频/{key}.wav    逐条（48k/mono/16bit，RMS 归一 -18dBFS）
  app/public/assets/en/{unit}/{key}.m4a 页面直接用

用法：
  python 工具\make_tts_en.py           全部单元
  python 工具\make_tts_en.py E1U1      指定单元
  python 工具\make_tts_en.py E1U1 -f   强制重做（默认已存在则跳过）
"""
import asyncio, os, subprocess, sys, wave
import numpy as np

ROOT = r"D:\Doubao\活学活用\儿童学习平台"
SRC = os.path.join(ROOT, "素材库", "英语")
OUT = os.path.join(ROOT, "app", "public", "assets", "en")
FFMPEG = r"C:\Users\win\tools\ffmpeg\ffmpeg.exe"
PIPER_MODEL = r"C:\Users\win\tools\piper\en_US-lessac-medium.onnx"

VOICES = {
    "uk_child": "en-GB-MaisieNeural",
    "uk_libby": "en-GB-LibbyNeural",
    "us_child": "en-US-AnaNeural",
}
VOICE_KEY = "uk_libby"     # 女声 Libby：吐字最稳、词尾完整；童声 Maisie 吞尾音，已弃用

WORD_RATE = "-12%"         # 单词：比原速慢一点，但不拖到变调
LINE_RATE = "-5%"          # 句子：接近自然朗读
SR = 48000

# 静音裁剪与补白：单词前后各留一点，孩子听清起音与收尾
TRIM_THR = 0.010
PAD_WORD = (0.14, 0.34)
PAD_LINE = (0.18, 0.45)
TARGET_DB = -16.0
PEAK_DB = -1.5

UNITS = [
    dict(
        id="E1U0",
        unitNo=0,
        words=["hello", "goodbye", "morning", "name"],
        lines=[
            "Good morning!",
            "I'm Miss Wu.",
            "What's your name?",
            "My name is Bill.",
            "Goodbye!",
        ],
        chant=[
            "Good morning!",
            "I'm Miss Wu.",
            "What's your name?",
            "My name is Bill.",
            "Good afternoon!",
            "Goodbye, Bill!",
        ],
    ),
    dict(
        id="E1U1",
        unitNo=1,
        words=["book", "ruler", "pencil", "schoolbag", "teacher"],
        lines=["I have a ruler.", "I have a pencil.", "I have a book.", "I have a schoolbag."],
        chant=[
            "Hello, pencil!",
            "Hello, ruler!",
            "Hello, schoolbag!",
            "Hello, book!",
            "Hello, teacher!",
            "Hello! Hello! Hello!",
        ],
    ),
    dict(
        id="E1U2",
        unitNo=2,
        words=["face", "ear", "eye", "nose", "mouth"],
        lines=["This is my ear.", "This is my eye.", "This is my nose.", "This is my mouth."],
        chant=[
            "Look at my eye.",
            "Look at my ear.",
            "Look at my nose.",
            "Look at my mouth.",
            "And my little face.",
            "My little face.",
        ],
    ),
    dict(
        id="E1U3",
        unitNo=3,
        words=["dog", "bird", "tiger", "monkey", "cat"],
        lines=["What's this?", "It's a tiger.", "It's a cat.", "Act like a monkey."],
        chant=[
            "Cat, cat, what do you see?",
            "I see a dog looking at me.",
            "Dog, dog, what do you see?",
            "I see a bird looking at me.",
            "Bird, bird, what do you see?",
            "I see a monkey looking at me.",
        ],
    ),
    dict(
        id="E1U4",
        unitNo=4,
        words=["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"],
        lines=["How many birds are there?", "Nine.", "How many tigers are there?", "Show me five."],
        chant=[
            "One finger, two fingers, three fingers, four.",
            "One, two, three, four, five fingers more.",
            "Six fingers, seven fingers, eight fingers, nine.",
            "Six, seven, eight, nine, ten fingers.",
            "Hooray!",
        ],
    ),
    dict(
        id="E1U5",
        unitNo=5,
        words=["black", "yellow", "blue", "red", "green"],
        lines=["What colour is it?", "It's yellow.", "It's red.", "Show me green."],
        chant=[
            "Red, red, I like red.",
            "Yellow, yellow, I like yellow.",
            "Black, black, I like black.",
            "Blue, blue, I like blue.",
            "Green, green, I like green.",
        ],
    ),
    dict(
        id="E1U6",
        unitNo=6,
        words=["apple", "pear", "banana", "orange"],
        lines=["Do you like bananas?", "Yes, I do.", "Do you like pears?", "No, I don't.", "Show me an apple."],
        chant=[
            "I like pears.",
            "I like apples.",
            "I like oranges.",
            "I like bananas.",
            "They are all good to eat.",
        ],
    ),
]


def wav_dir(uid):
    d = os.path.join(SRC, uid, "音频")
    os.makedirs(d, exist_ok=True)
    return d


def ff(args):
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error"] + args, check=True)


def to_wav(src, dst):
    ff(["-i", src, "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", "-c:a", "pcm_s16le", dst])


def read_wav(p):
    with wave.open(p, "rb") as w:
        n, sw = w.getnframes(), w.getsampwidth()
        raw = w.readframes(n)
    a = np.frombuffer(raw, dtype="<i2" if sw == 2 else "<i4").astype(np.float64)
    if sw == 4:
        a /= 65536.0
    return a


def write_wav(p, x):
    a = np.clip(x * 32768.0, -32768, 32767).astype("<i2")
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(a.tobytes())


def trim(x, thr=TRIM_THR):
    """裁掉首尾静音（含 20ms 余量），返回有声段"""
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(SR * 0.02))
    b = min(len(x), idx[-1] + int(SR * 0.02))
    return x[a:b]


def pad(x, head, tail):
    return np.concatenate([np.zeros(int(SR * head)), x, np.zeros(int(SR * tail))])


def normalize(x, target_db=TARGET_DB, peak_db=PEAK_DB):
    """按有声段算响度，整体提上去；个别尖峰用 tanh 软限幅收住，不靠压低整段"""
    x = np.asarray(x, dtype=np.float64)
    if len(x) == 0:
        return x
    act = x[np.abs(x) > TRIM_THR]
    if len(act) < 32:
        print("    [警告] 采样几乎全零")
        return x
    rms = np.sqrt(np.mean(act ** 2))
    y = x * (10 ** (target_db / 20) / rms)
    lim = 10 ** (peak_db / 20)
    peak = float(np.max(np.abs(y)))
    if peak > lim:
        y = np.tanh(y / lim) * lim
    return np.clip(y, -1.0, 1.0)


def finish(wav_path, head, tail):
    """裁静音 → 补白 → 按有声段归一到 -16 dBFS"""
    with wave.open(wav_path, "rb") as w:
        sr, sw, n = w.getframerate(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    if sw != 2:
        raise RuntimeError(f"位深不是 16bit: {sw}")
    x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    x = trim(x)
    x = normalize(x)
    x = pad(x, head, tail)
    write_wav(wav_path, x)


async def edge_line(text, voice, rate, mp3):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate).save(mp3)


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


def synth(text, wav_path, rate, force_piper=False, head=0.18, tail=0.45):
    mp3 = wav_path + ".mp3"
    if force_piper:
        piper_line(text, wav_path)
        finish(wav_path, head, tail)
        return "piper"
    try:
        asyncio.run(edge_line(text, VOICES[VOICE_KEY], rate, mp3))
        if os.path.getsize(mp3) < 2000:
            raise RuntimeError("产物过小")
        to_wav(mp3, wav_path)
        os.remove(mp3)
        finish(wav_path, head, tail)
        return "edge"
    except Exception as e:
        print(f"    edge 失败({e})，回退 piper")
        if os.path.exists(mp3):
            os.remove(mp3)
        piper_line(text, wav_path)
        finish(wav_path, head, tail)
        return "piper"


def to_m4a(src, dst):
    ff(["-i", src, "-c:a", "aac", "-b:a", "128k", "-ac", "1", "-ar", str(SR), dst])


GAP_C, HEAD_C, TAIL_C = 0.5, 0.4, 0.7


def build_full(text, out, rate=LINE_RATE):
    """整首 chant 一次合成：段内语调连贯，不再一句一拼"""
    synth(text, out, rate, head=0.30, tail=0.60)


def dur(p):
    with wave.open(p, "rb") as w:
        return w.getnframes() / w.getframerate()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    force = "-f" in sys.argv
    use_piper = "--piper" in sys.argv
    units = [u for u in UNITS if not args or u["id"] in args]

    for u in units:
        d = wav_dir(u["id"])
        o = os.path.join(OUT, u["id"])
        os.makedirs(o, exist_ok=True)
        jobs = []
        for i, w in enumerate(u["words"], 1):
            jobs.append((f"w{i}", w, WORD_RATE))
        for i, l in enumerate(u["lines"], 1):
            jobs.append((f"l{i}", l, LINE_RATE))
        for i, c in enumerate(u["chant"], 1):
            jobs.append((f"c{i}", c, LINE_RATE))
        # 整首 chant：句间留 0.5s，一段连着念，孩子跟得上
        jobs.append(("cf", None, LINE_RATE))

        engines, total = set(), 0.0
        for key, text, rate in jobs:
            wav = os.path.join(d, f"{key}.wav")
            if text is None:
                full = " ".join(u["chant"])
                build_full(full, wav)
                engines.add("edge")
                print(f"  {u['id']} {key:3s} {dur(wav):5.2f}s  整首 chant 整段合成")
            elif force or not os.path.exists(wav) or os.path.getsize(wav) < 8000:
                head, tail = PAD_WORD if key.startswith("w") else PAD_LINE
                engines.add(synth(text, wav, rate, use_piper, head, tail))
            else:
                engines.add("已有")
            to_m4a(wav, os.path.join(o, f"{key}.m4a"))
            total += dur(wav)
            if text is not None:
                print(f"  {u['id']} {key:3s} {dur(wav):5.2f}s  {text[:46]}")

        print(f"{u['id']}: {len(jobs)} 条, 纯语音 {total:.1f}s, 引擎 {'/'.join(sorted(engines))}")


if __name__ == "__main__":
    main()
