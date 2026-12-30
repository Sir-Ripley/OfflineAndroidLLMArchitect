#!/usr/bin/env python3
"""Offline Android LLM tier advisor.
Usage: model_advisor.py --ram-gb 8 [--storage-gb 128] [--play-store]
Recommends a model tier, quantization, runtime, and delivery route that
fits the device, with the rule that weights never go in the base APK."""
import argparse, json

TIERS = [
 # name, params, quant, weights_mb, min_ram_gb, use
 ("T1 micro",  "270M", "int8",  304,  4, "classification, routing, wake-word intents, always-on helper"),
 ("T2 small",  "1B",   "int4",  584,  6, "chat, summarization, offline assistant core"),
 ("T3 medium", "2B-4B","int4",  2588, 8, "reasoning, tool use, multimodal where supported"),
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ram-gb", type=float, required=True)
    ap.add_argument("--storage-gb", type=float, default=128)
    ap.add_argument("--play-store", action="store_true", help="distributing via Google Play")
    a = ap.parse_args()
    usable_ram = a.ram_gb * 0.55  # Android + app + KV cache headroom
    print(f"Device: {a.ram_gb} GB RAM (~{usable_ram:.1f} GB safely usable), {a.storage_gb} GB storage")
    chosen = None
    for name, params, quant, mb, min_ram, use in TIERS:
        fits = a.ram_gb >= min_ram
        print(f"  {name}: {params} {quant}, {mb} MB weights, needs {min_ram}+ GB RAM - {'FITS' if fits else 'too big'} - {use}")
        if fits:
            chosen = (name, params, quant, mb)
    if not chosen:
        print("Recommendation: no on-device LLM tier fits safely. Use a tiny classifier or a server fallback.")
        return 1
    name, params, quant, mb = chosen
    print(f"\nRecommendation: {name} ({params}, {quant}, {mb} MB)")
    if mb <= 600 and a.play_store:
        print("Delivery: Play Asset Delivery install-time pack is viable; still keep weights out of the base APK.")
    else:
        print("Delivery: download-on-first-use with checksum verification, resumable, user-initiated. Never bundle weights in the base APK.")
    print("Runtime: LiteRT (.litertlm) for Gemma-family on Pixel/Tensor; llama.cpp GGUF for broad model choice.")
    print("Budget KV cache + activations at 30-50% of weights size; test on the lowest-RAM device you support, not your flagship.")
    print("Ship a tier registry (model id, size, sha256, min RAM) so the app picks per device and can update models without an app release.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
