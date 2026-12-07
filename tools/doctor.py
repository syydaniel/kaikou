"""Report missing programs and Python packages for the local workflow."""
import importlib.util, platform, shutil, subprocess, sys

ok, miss = [], []


def check(name, good, fix):
    (ok if good else miss).append((name, fix))


mac_arm = sys.platform == "darwin" and platform.machine() == "arm64"
check("Python 3.10 or later", sys.version_info >= (3, 10), "Install a newer Python from python.org or with uv.")
for b, fix in [("ffmpeg", "Mac: brew install ffmpeg. Windows: winget install ffmpeg."), ("ffprobe", "Install with FFmpeg."),
               ("node", "Install Node.js 20 or later from nodejs.org."), ("npx", "Install with Node.js.")]:
    check(b, shutil.which(b) is not None, fix)
if shutil.which("node"):
    v = subprocess.run(["node", "-v"], capture_output=True, text=True).stdout.strip()
    check(f"Node.js {v}", v.startswith("v") and int(v[1:].split(".")[0]) >= 20, "Upgrade to Node.js 20 or later.")
pkgs = {"numpy": "numpy", "soundfile": "soundfile", "scipy": "scipy", "librosa": "librosa", "pyloudnorm": "pyloudnorm"}
if mac_arm:
    pkgs.update({"mlx_audio": "mlx-audio", "mlx_whisper": "mlx-whisper"})
for mod, pip in pkgs.items():
    check(f"Python package {pip}", importlib.util.find_spec(mod) is not None, f"pip install {pip}")

opt = []
for b, what, fix in [("dovi_tool", "Dolby Vision output", "brew install dovi_tool, or download from github.com/quietvoid/dovi_tool"),
                     ("MP4Box", "Muxing Dolby Vision MP4 files", "brew install gpac")]:
    if shutil.which(b) is None:
        opt.append((b, what, fix))
if shutil.which("ffmpeg"):
    enc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    if "libx265" not in enc:
        opt.append(("FFmpeg libx265", "HDR encoding", "Use an FFmpeg build with x265 support."))

print(f"System: {platform.system()} {platform.machine()}, Python {platform.python_version()}")
if not mac_arm:
    print("The bundled MLX voice generation and alignment commands were tested on Apple silicon. On other platforms:")
    print("  1. For generation, try the PyTorch instructions at github.com/QwenLM/Qwen3-TTS with a compatible GPU, or record the narration yourself.")
    print("  2. For alignment, see the Qwen/Qwen3-ForcedAligner-0.6B model card and adapt the model loader in timeline.py while keeping the output schema.")
for n, _ in ok: print("  Found   ", n)
for n, f in miss: print("  Missing ", n, "→", f)
for n, what, f in opt: print("  Optional", n, f"({what}) →", f)
print("\nThe first run downloads model weights for Qwen3-TTS, Qwen3-ForcedAligner, and Whisper. Allow several GB of disk space.")
print("Environment checks passed." if not miss else f"\nMissing {len(miss)} requirements.")
