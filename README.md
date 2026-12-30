# Offline Android LLM Architect

Design offline-first Android apps with on-device LLMs: model tiers by
RAM, quantization, LiteRT vs GGUF runtime choice, and model delivery
that never bloats the APK.

```bash
python3 scripts/model_advisor.py --ram-gb 8 --play-store
```

The one rule: **never bundle model weights into the base APK.** Weights
are data — delivered separately, versioned separately, removable
without uninstalling.

Full architecture in [SKILL.md](SKILL.md) — an agent skill (Claude Code,
Codex, Cursor, Muse) and a human runbook.

License: Mozilla Public License 2.0. See [LICENSE](LICENSE).
