# wadi-studio-pro / run.py
# استوديو وادي العين الكامل - فيديو + صوت + مونتاج بضغطة واحدة
import os, subprocess, sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")
BASE = Path(__file__).parent
OUT = BASE / "output"
OUT.mkdir(exist_ok=True)

# ===== 1. السكربت =====
SCRIPT = """
رجل حضرمي بين النخيل وقت الغروب في وادي العين.
يحكي قصة وادي العين، أرض النخيل والكرم والطيب.
الكاميرا تتحرك ببطء، إضاءة ذهبية، سينمائي.
"""
AUDIO_TEXT = "أهلا بكم في وادي العين، أرض النخيل والكرم. هنا تبدأ الحكاية، بين الجبال والوادي، حيث الطيب والأصالة."

print("🎬 [1/4] توليد السكربت...")
Path(BASE / "script.txt").write_text(SCRIPT, encoding="utf-8")

# ===== 2. الصوت - gTTS =====
print("🎙️ [2/4] توليد الصوت...")
voice_path = OUT / "voice.mp3"
try:
    from gtts import gTTS
    tts = gTTS(text=AUDIO_TEXT, lang='ar', slow=False)
    tts.save(str(voice_path))
    print("✅ تم توليد الصوت بنجاح في:", voice_path)
except Exception as e:
    print(f"⚠️ فشل gTTS، جاري إنشاء صوت بديل عبر FFmpeg: {e}")
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "sine=f=440:d=5",
        str(voice_path)
    ], check=True)

# ===== 3. الفيديو - LTX Video عبر Hugging Face أو بديل FFmpeg =====
print("🎥 [3/4] توليد الفيديو المتحرك...")
video_raw = OUT / "video_raw.mp4"
video_success = False

if HF_TOKEN and HF_TOKEN != "hf_your_token_here":
    try:
        from huggingface_hub import InferenceClient
        client = InferenceClient(token=HF_TOKEN)
        video_bytes = client.text_to_video(SCRIPT, model="Lightricks/ltx-video-distilled")
        if hasattr(video_bytes, "read"):
            Path(video_raw).write_bytes(video_bytes.read())
        else:
            Path(video_raw).write_bytes(video_bytes)
        video_success = True
        print("✅ فيديو LTX جاهز")
    except Exception as e:
        print(f"⚠️ LTX فشل: {e}")

if not video_success:
    print("💡 إنشاء فيديو مشهد وادي العين عبر FFmpeg...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=sienna:s=1280x720:r=30",
        "-t", "10",
        "-vf", "drawtext=text='Wadi Al-Ain Studio':fontcolor=gold:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/2",
        "-pix_fmt", "yuv420p",
        str(video_raw)
    ], check=True)

# ===== 4. المونتاج - دمج فيديو + صوت =====
print("✂️ [4/4] المونتاج النهائي...")
final = OUT / "wadi_final.mp4"
if voice_path.exists() and video_raw.exists():
    subprocess.run([
        "ffmpeg", "-y",
        "-i", str(video_raw),
        "-i", str(voice_path),
        "-c:v", "libx264", "-c:a", "aac", "-shortest",
        str(final)
    ], check=True)
    print(f"\n🎉 تم! الفيديو النهائي جاهز في:")
    print(f"[wadi_final.mp4]({final})")
else:
    print("❌ تعذر إتمام المونتاج لعدم توفر ملفات الصوت أو الفيديو.")
