#!/usr/bin/env python3
"""
Check available hardware and capabilities for running LLMs.
"""

import sys
import platform

def check_torch():
    """Check PyTorch installation and CUDA availability."""
    try:
        import torch
        print(f"✅ PyTorch version: {torch.__version__}")

        if torch.cuda.is_available():
            print(f"✅ CUDA available: {torch.cuda.get_device_name(0)}")
            print(f"   CUDA version: {torch.version.cuda}")
            print(f"   GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
        else:
            print("ℹ️  CUDA not available - will use CPU")

        return True
    except ImportError:
        print("❌ PyTorch not installed")
        return False

def check_npu():
    """Check for NPU support."""
    print("\nℹ️  NPU Detection:")
    print("   NPU support in PyTorch is still emerging.")
    print("   Most models currently run on CPU/GPU.")
    print("   Intel NPU support may require specific drivers and libraries.")

    # Check for Intel NPU
    try:
        import subprocess
        result = subprocess.run(['lspci'], capture_output=True, text=True)
        if 'VPU' in result.stdout or 'NPU' in result.stdout:
            print("   ⚠️  Possible NPU hardware detected (check lspci output)")
        else:
            print("   No NPU detected via lspci")
    except:
        pass

def check_memory():
    """Check system memory."""
    try:
        import psutil
        mem = psutil.virtual_memory()
        print(f"\n💾 System RAM: {mem.total / 1e9:.2f} GB")
        print(f"   Available: {mem.available / 1e9:.2f} GB")

        if mem.total < 8e9:
            print("   ⚠️  Less than 8GB RAM - may struggle with larger models")
        elif mem.total < 16e9:
            print("   ✅ 8-16GB RAM - good for quantized 7B models")
        else:
            print("   ✅ 16GB+ RAM - can run larger models")
    except ImportError:
        print("\n💾 Install psutil for memory info: pip install psutil")

def check_disk():
    """Check disk space."""
    try:
        import shutil
        total, used, free = shutil.disk_usage("/")
        print(f"\n💿 Disk space:")
        print(f"   Total: {total / 1e9:.2f} GB")
        print(f"   Free: {free / 1e9:.2f} GB")

        if free < 20e9:
            print("   ⚠️  Less than 20GB free - may not fit larger models")
        else:
            print("   ✅ Sufficient space for model downloads")
    except:
        pass

def check_transformers():
    """Check Transformers library."""
    try:
        import transformers
        print(f"\n✅ Transformers version: {transformers.__version__}")
        return True
    except ImportError:
        print("\n❌ Transformers not installed")
        return False

def main():
    print("=" * 60)
    print("Hardware & Environment Check")
    print("=" * 60)

    print(f"\n🖥️  System: {platform.system()} {platform.release()}")
    print(f"   Python: {sys.version.split()[0]}")

    has_torch = check_torch()
    has_transformers = check_transformers()

    check_npu()
    check_memory()
    check_disk()

    print("\n" + "=" * 60)
    print("Recommendations:")
    print("=" * 60)

    if not has_torch or not has_transformers:
        print("\n❌ Missing required libraries!")
        print("   Run: pip install -r requirements.txt")
    else:
        print("\n✅ Core libraries installed!")
        print("\nRecommended models to start with:")
        print("  - mistralai/Mistral-7B-Instruct-v0.2 (7B params, ~14GB)")
        print("  - microsoft/phi-2 (2.7B params, ~5GB)")
        print("  - google/gemma-2b (2B params, ~4GB)")

        print("\nTips:")
        print("  - Use 4-bit quantization to reduce memory usage")
        print("  - Start with smaller models to test your setup")
        print("  - Models are cached after first download")

if __name__ == "__main__":
    main()


