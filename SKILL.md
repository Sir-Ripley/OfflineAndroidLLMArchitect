---
name: offline-android-llm-architect
description: Design an offline-first Android app with on-device LLMs - model tiers by RAM, quantization, LiteRT vs GGUF runtime choice, and model delivery that never bloats the APK. Use when building Android AI that must work without a network.
version: 1.0
---

# Offline Android LLM Architect

On-device AI fails in predictable ways: weights bundled into a multi-GB
APK nobody installs, a model that fits the flagship and OOMs on the
median phone, downloads that restart from zero on flaky connections.
This skill is the architecture that avoids all three, from shipping
offline-first Android AI.

## The one rule

**Never bundle model weights into the base APK.** Not the small one,
not "just this once." Weights are data, delivered separately, versioned
separately, and removable without uninstalling the app.

## Step 1 - Tier by device RAM, not by ambition

Run the bundled advisor for each device class you support:

```bash
python3 scripts/model_advisor.py --ram-gb 8 --play-store
python3 scripts/model_advisor.py --ram-gb 4
```

Working tiers (real sizes, Gemma-family int4/int8):

- **T1 micro, ~270M int8, ~304 MB** - classification, routing, intents.
  Fits 4 GB devices. Can ship via Play Asset Delivery install-time pack.
- **T2 small, ~1B int4, ~584 MB** - chat and summarization core.
  Needs 6+ GB. Download-on-first-use.
- **T3 medium, 2-4B int4, ~2.6 GB** - reasoning, tool use, multimodal.
  Needs 8+ GB. Download-on-first-use, user-initiated, resumable.

Budget KV cache and activations at 30-50% of weights size on top of the
weights. Android, your app, and the OS reserve the rest; plan on roughly
half of nominal RAM being safely usable. Test on the lowest-RAM device
you claim to support, not your flagship.

## Step 2 - Pick the runtime honestly

- **LiteRT (.litertlm)** - best path for Gemma-family models on
  Pixel/Tensor, GPU/NPU delegates, Google's own edge stack.
- **llama.cpp (GGUF)** - broadest model choice, CPU-first, portable.
- Do not claim acceleration you have not measured on the target device.
  Report tokens/sec from the actual phone, or say unmeasured.

## Step 3 - Deliver models like data

Ship a **tier registry** in the app: model id, tier, size bytes, sha256,
min RAM, download URL. The app picks the tier per device, downloads
user-initiated with resume and checksum verification, stores weights in
app-private storage, and can update or delete models without an app
release. Host weights on object storage or a model hub; keep the
registry itself tiny and bundled.

Download UX rules: show size before starting, never auto-download
gigabytes on cellular without asking, resume after interruption, verify
sha256 before first load, and keep the app useful (smaller tier or
graceful message) while a download is pending.

## Step 4 - Architect offline-first, not offline-only

- Core loop works with the radio off. Network features (sync, bigger
  server models, updates) are enhancements that degrade gracefully.
- Route by tier: T1 classifies and routes, T2 converses, T3 reasons.
  A small always-loaded model plus a big on-demand model beats one
  medium model that is slow at everything.
- Persist conversations and state locally first; sync is a copy, never
  the original. Local-first is also the privacy story: user data never
  has to leave the device.
- Fallback chain per feature: on-device tier -> smaller tier -> honest
  "needs download/connection" state. Never fake a response.

## Step 5 - Verify on hardware

- Cold start, first token, and tokens/sec on the minimum device.
- Airplane-mode full pass of the core loop.
- Kill the app mid-download and mid-generation; resume cleanly.
- Storage audit: app size without models stays small; models listed
  and deletable in settings.
- Thermal pass: sustained generation throttles; design for it.

## Common traps

- Bundling weights "temporarily" - it ships, reviews tank on size.
- Sizing by flagship RAM; the median Android phone is the constraint.
- Auto-downloading on first launch; users on metered data uninstall.
- No checksum: a corrupted 2.6 GB file fails at load, not at download.
- Claiming NPU acceleration from a spec sheet instead of a measurement.

## Platform compatibility

macOS, Windows, and Linux. The bundled script is Python 3 standard
library only - no pip installs. On Windows use `python` or `py -3`
instead of `python3`, and quote paths with spaces. Git for Windows
provides the `git` command the scanner needs.

## Package completeness

Everything this skill needs is bundled in the package: SKILL.md, the
script under `scripts/`, and a smoke test under `tests/` you can run
before first use (`python3 tests/test_smoke.py`). No code is downloaded
from outside the package. If a bundled file is missing, stop and report
the incomplete package instead of fetching a substitute.

## Agent and device compatibility

- **Agents:** plain Markdown instructions + Python scripts, so any agent
  that can read files and run shell commands can use this skill (Muse,
  Muse Code, Gemini CLI, Antigravity, Codex-style agents, or a human in
  a terminal). No vendor-specific tool calls are required.
- **Devices/OS:** Windows, macOS, Linux. Python 3.9+, standard library
  only, no pip installs, no admin rights. Windows: `py -3` or `python`;
  macOS/Linux: `python3`.
- **Ease of use:** run `python3 tests/test_smoke.py` first to confirm the
  package works on your machine, then follow the workflow top to bottom.
  Scripts print plain-language results and use exit codes (0 = ok) so
  agents can branch on them.

## Best practices

Ship the smallest tier that passes your eval; measure tokens/sec and thermal throttling on the lowest-RAM device you support; keep a cloud fallback honest and optional.
