
"""
Open Local AI Studio
Hardware and AI Environment Diagnostics
Version: 0.1.0
License: MIT

Collects hardware and software information to assist
with troubleshooting locally hosted AI environments.

Optional dependencies: psutil, torch
"""

import platform
import sys
import subprocess
import shutil
import json
import importlib.metadata
from datetime import datetime, timezone
from pathlib import Path


def run_command(command):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=15
        )
        if result.returncode == 0:
            return result.stdout.strip()
        return result.stderr.strip() or "Command failed"
    except (OSError, subprocess.TimeoutExpired) as error:
        return str(error)


def package_version(package):
    try:
        return importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        return "Not installed"


def collect_diagnostics():
    report = {
        "project": "Open Local AI Studio",
        "diagnostic_version": "0.1.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "system": {
            "operating_system": platform.system(),
            "os_release": platform.release(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version()
        }
    }

    # System memory
    try:
        import psutil

        memory = psutil.virtual_memory()

        report["memory"] = {
            "total_gib": round(memory.total / 1024**3, 2),
            "available_gib": round(memory.available / 1024**3, 2),
            "usage_percent": memory.percent
        }

    except ImportError:
        report["memory"] = "Install psutil for memory diagnostics"

    # Storage
    disk = shutil.disk_usage(Path.cwd())

    report["storage"] = {
        "total_gib": round(disk.total / 1024**3, 2),
        "free_gib": round(disk.free / 1024**3, 2)
    }

    # NVIDIA GPU
    if shutil.which("nvidia-smi"):
        report["nvidia_gpu"] = run_command([
            "nvidia-smi",
            "--query-gpu=name,driver_version,memory.total,"
            "memory.used,memory.free,temperature.gpu",
            "--format=csv"
        ])
    else:
        report["nvidia_gpu"] = "nvidia-smi unavailable"

    # PyTorch and CUDA
    try:
        import torch

        report["pytorch"] = {
            "version": torch.__version__,
            "cuda_runtime": torch.version.cuda,
            "cuda_available": torch.cuda.is_available(),
            "gpu_count": torch.cuda.device_count(),
            "devices": []
        }

        if torch.cuda.is_available():
            for index in range(torch.cuda.device_count()):
                properties = torch.cuda.get_device_properties(index)

                report["pytorch"]["devices"].append({
                    "name": properties.name,
                    "vram_gib": round(
                        properties.total_memory / 1024**3, 2
                    ),
                    "compute_capability": (
                        f"{properties.major}.{properties.minor}"
                    )
                })

    except Exception as error:
        report["pytorch"] = {
            "status": "Unavailable",
            "error": str(error)
        }

    # Installed AI dependencies
    packages = [
        "torch",
        "torchvision",
        "torchaudio",
        "transformers",
        "accelerate",
        "diffusers",
        "safetensors",
        "triton",
        "triton-windows",
        "sageattention",
        "xformers",
        "numpy",
        "psutil",
        "opencv-python",
        "onnxruntime",
        "onnxruntime-gpu"
    ]

    report["packages"] = {
        package: package_version(package)
        for package in packages
    }

    # FFmpeg
    report["ffmpeg"] = (
        "Available" if shutil.which("ffmpeg")
        else "Not found in PATH"
    )

    return report


def main():
    print("Open Local AI Studio")
    print("Hardware and AI Environment Diagnostics")
    print("=" * 60)

    report = collect_diagnostics()
    output = json.dumps(report, indent=4)

    print(output)

    filename = Path("hardware_report.json")

    try:
        filename.write_text(output, encoding="utf-8")
        print(f"\nReport saved to: {filename}")
    except OSError as error:
        print(f"\nUnable to save report: {error}")


if __name__ == "__main__":
    main()

