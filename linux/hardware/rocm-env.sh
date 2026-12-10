# Private ROCm 7.2.3 SDK, matched to the selected nightly PyTorch.
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export ROCM_PATH="$ROOT/llm-tools/rocm-sdk/opt/rocm-7.2.3"
export ROCM_HOME="$ROCM_PATH"
export HIP_PATH="$ROCM_PATH"
export LD_LIBRARY_PATH="$ROCM_PATH/lib:$ROOT/llm-tools/rocm-sdk/host-libs/usr/lib/x86_64-linux-gnu"
export LD_LIBRARY_PATH="$ROOT/llm-tools/rocm-sdk/mpi4/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH:$ROOT/llm-tools/rocm-sdk/host-libs/usr/lib/x86_64-linux-gnu/pmix2/lib"
export PATH="$ROCM_PATH/bin:$ROCM_PATH/llvm/bin:$ROOT/llm-tools/cuda-build/bin:$PATH"
export HIP_VISIBLE_DEVICES=0,1
export ROCR_VISIBLE_DEVICES=0,1
unset CUDA_VISIBLE_DEVICES CUDA_HOME CUDAHOSTCXX
export PYTORCH_ROCM_ARCH=gfx1100
export AMDGPU_TARGET=gfx1100
export MAX_JOBS=3
export HF_HOME="$ROOT/models/huggingface"
export XDG_CACHE_HOME="$ROOT/llm-tools/runtime-cache/rocm"
export VLLM_ROCM_USE_AITER=0
export TOKENIZERS_PARALLELISM=false

# Qualified TP2 routes use RCCL peer transport after bounded per-model checks.
# Physical order (November 7 working layout, see hardware/AMD-WORKING-SETUP-2026-11-07.md):
# ROCm 0 = PowerColor 0b:00.0 (switch 02:04.0), ROCm 1 = Sapphire 13:00.0 (switch 02:08.0).
# llama.cpp enables its presence-based peer flag only for qualified model IDs.
export NCCL_P2P_DISABLE=0
unset GGML_CUDA_P2P
# Isolated gfx1100 RCCL 2.27.7: retained and tested after the CPU x8/x8 migration.
export LD_LIBRARY_PATH="$ROOT/llm-tools/rccl-nohostcall:$LD_LIBRARY_PATH"
export SGLANG_NCCL_SO_PATH="$ROOT/llm-tools/rccl-nohostcall/librccl.so.1"
export VLLM_NCCL_SO_PATH="$ROOT/llm-tools/rccl-nohostcall/librccl.so.1"
export HSA_ENABLE_SDMA=0

# Opt-in isolated runtime comparison only (unset in production): put candidate
# HIP/HSA/COMgr libraries first without rebuilding engines.
if [[ -n ${LOCAL_ROCM_RUNTIME_OVERLAY:-} ]]; then
 export LD_LIBRARY_PATH="$LOCAL_ROCM_RUNTIME_OVERLAY:$LD_LIBRARY_PATH"
fi
