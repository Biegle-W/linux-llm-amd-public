# First reply on two RX 7900 XTX cards

[Results](../README.md) → **Setup** → [Engine profiles](PROFILES.md) → [Measure a run](BENCHMARKS.md)

Start with one small instruction-tuned GGUF and a local server. This checks the Linux driver, HIP compiler, model loader and both GPUs before you add model-specific patches or a gateway. Allow space for a source build and your model. The public repo contains no weights or compiled engines.

This is a standalone example using the [llama.cpp revision built on December 14](../linux/hardware/ENGINE-UPDATE-2026-12-14.md). That build passed version and linkage checks. The walkthrough has not been run end to end on a fresh machine. The [leaderboard](../README.md#benchmark-results) uses other engines.

## 1. Check the machine

Use a Linux version supported for the RX 7900 XTX in [AMD’s Radeon installation guide](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/). Follow the Linux instructions for your distribution, including device permissions and the HIP development tools. Reboot if required. Install Git, CMake, Ninja, curl and a C++ toolchain. The examples use Bash and a standard ROCm SDK under `/opt/rocm`. Adjust the path for your installation.

```bash
export ROCM_PATH=/opt/rocm
export PATH="$ROCM_PATH/bin:$ROCM_PATH/llvm/bin:$PATH"
lspci -nn | grep -Ei 'VGA|Display controller'
id
ls -l /dev/kfd /dev/dri/render*
rocminfo | grep -E 'Name:[[:space:]]+gfx1100'
hipcc --version
free -h
df -h .
```

Expect two gfx1100 GPU agents. If PCIe sees both cards but ROCm sees one, check device permissions and any existing GPU visibility settings. If PCIe sees only one, consult the board manual for slot sharing with NVMe. [The test rig](../linux/hardware/ASUS-PCIE-SWITCH-INSTALLED-2026-11-03.md) uses a switch. Its custom kernel and PCIe topology are specific to that machine.

Check for existing GPU clients with `fuser /dev/kfd` and inspect memory and temperature with `amd-smi metric` if available. Leave other users’ work alone. On an existing managed installation also check the GPU lock and stop file before starting. Defer if there is a hold or another compute job.

## 2. Build a HIP server

Run in a fresh working directory in the same terminal. This uses the [upstream HIP build options](https://github.com/ggml-org/llama.cpp/blob/0980447e53de96698b19db261baba9a21d6a3707/docs/build.md) with the RDNA3 target for these cards.

```bash
git clone https://github.com/ggml-org/llama.cpp.git llama-xtx
cd llama-xtx
git checkout --detach 0980447e53de96698b19db261baba9a21d6a3707
cmake -S . -B build-hip -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH="$ROCM_PATH" \
  -DCMAKE_C_COMPILER="$ROCM_PATH/llvm/bin/clang" \
  -DCMAKE_CXX_COMPILER="$ROCM_PATH/llvm/bin/clang++" \
  -DGGML_HIP=ON -DGPU_TARGETS=gfx1100 -DLLAMA_BUILD_SERVER=ON
cmake --build build-hip --target llama-server -j 2
./build-hip/bin/llama-server --version
./build-hip/bin/llama-server --list-devices
```

Stop if the device list does not show both Radeon cards. If CMake cannot find HIP, check the SDK path and development packages before changing any GPU settings.

## 3. Load one small model

Choose a supported 7B or 8B instruct model in a single Q4_K_M GGUF file with a chat template. Check the model publisher’s license and checksum. Keep projected disk use below 90%. Replace the example path below with the file you have. A draft model, vision projector or single shard of a split model cannot serve as the main file.

```bash
MODEL="$HOME/models/your-instruct-Q4_K_M.gguf"
test -r "$MODEL" && HIP_VISIBLE_DEVICES=0,1 ./build-hip/bin/llama-server \
  --model "$MODEL" --alias local-xtx --host 127.0.0.1 --port 8080 \
  --ctx-size 4096 --parallel 1 --gpu-layers all \
  --split-mode layer --tensor-split 1,1
```

Keep this terminal open. The server assigns roughly half the layers to each card. Look for model buffers on both GPUs in the log and an increase in VRAM usage on each. The two cards have separate 24 GB limits. The display, working buffers and attention cache also need room. [Server options](https://github.com/ggml-org/llama.cpp/blob/0980447e53de96698b19db261baba9a21d6a3707/tools/server/README.md)

## 4. Ask a question

In a second terminal, wait for the health endpoint to return HTTP 200, then send the request.

```bash
curl -i http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"local-xtx","messages":[{"role":"user","content":"What is 17 plus 25? Answer with the number only."}],"temperature":0,"max_tokens":64}'
```

Look for 42 in the assistant message and check token counts under `usage`. If loading fails, inspect the first terminal. For a memory error, check free VRAM on each card and start with a smaller model. For a GPU fault or reset, stop testing and investigate the logs before retrying. [Hardware notes and recovery](../linux/hardware/AMD-WORKING-SETUP-2026-11-07.md)

Stop your foreground server with Ctrl+C before trying another engine. Keep the unauthenticated example on loopback. The [managed API](../linux/network/README.md) is a separate installation.

**Next** · [Choose a benchmark profile](PROFILES.md) or [record a baseline](BENCHMARKS.md).
