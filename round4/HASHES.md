# Round 4: locked hashes (published before any detection)

| Item | SHA-256 |
|---|---|
| Sonnet's key (secret, salted) | 01cf92f6803d6ab3e75ac769d0884581fc5b28f2790519b5e0d1870c6073b90c |
| Haiku's key (secret, salted) | b3e467658b3f86baa7dace7382b8c76760916adb2501a84c5f6ece09d3dbd421 |
| Private note on one arguable fake (secret, salted: round4/secret/arguable.txt) | b6a2185b0457bd04c23bc1b2bfcf9fa33a1d18bcac4a5405043b39ded48352b9 |
| texts/r4-sonnet-text.md | b5c4c86d1ad5c181386543b182cbc64e2ebfc6b55e6826e8f40101e74b4a6f65 |
| texts/r4-haiku-text.md | ac5583ce3f38d6c56384cd50fc0d3ad25dcc876c80ebfd0e5bc081f8131726d4 |
| prompts/detect-sonnet-text.txt | 4b317adb3bcfd1388365252137ca34ace078700a82d613907d0df05af3344e08 |
| prompts/detect-haiku-text.txt | f71648239abb97a30cd00f68ca0ca21700828a40f032db16eee9ecfd2f5a2b54 |

Keys are checked later with `uv run --python 3.12 tools/keyhash.py verify KEY HASH`; the private note with `shasum -a 256`.
