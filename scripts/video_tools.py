"""制作主控和渲染适配器共用的本地命令与签名工具。"""
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path


def binary(name):
    if name in ("ffmpeg", "ffprobe"):
        override = os.environ.get(name.upper())
        if override:
            return override
        try:
            import ffmpeg
            bundled = getattr(ffmpeg, name.upper() + "_PATH", None)
            if bundled:
                return str(bundled)
        except ImportError:
            pass
    path = shutil.which(name)
    if not path:
        raise ValueError(f"找不到 {name}，请参考 docs/production.md")
    return path


def run(command, **kwargs):
    proc = subprocess.run(command, capture_output=True, check=False, **kwargs)
    if proc.returncode:
        detail = (proc.stdout + proc.stderr).decode(errors="replace")[-1800:]
        raise ValueError(f"{Path(command[0]).name} 失败 ({proc.returncode})\n{detail}")
    return proc.stdout


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
