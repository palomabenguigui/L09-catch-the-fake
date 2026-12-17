# Redaction of raw outputs

The raw outputs of the `claude -p` runs contain session and message UUIDs, API request ids and a local temp-folder path. The files in `raw/detect/` and `raw/writers/` are copies with those replaced by placeholders (`<uuid-N>`, `<api-id-N>`, `<redacted-temp-path>`). Nothing else was changed: for every file the script checked that the model's answer, the model name, the usage data (`modelUsage` and `usage`, compared as whole objects), the tool list and the API-key source are identical to the original. The originals are kept locally (git-ignored).

| Redacted copy | SHA-256 of original | SHA-256 of copy | Answer, model, usage, tools unchanged |
|---|---|---|---|
| `raw/detect/detect-haiku-on-haiku.a1.raw.jsonl` | `3622f0454f42780ae6213a56a7cb5d28a17cd970efd32c9de4f56e57d887797e` | `86fd103e618fae5c0d673f9db30364e6128a586a1601cd816af83c52e406f35b` | yes |
| `raw/detect/detect-haiku-on-sonnet.a1.raw.jsonl` | `455ea0656acd9967c14cc70e3347bac7cc6b523b49c02e69bc1600289ee01d95` | `31acd6649d751870720dc2a1a6a2313b46eff6554ca985756ab4a9f2967061ab` | yes |
| `raw/detect/detect-sonnet-on-haiku.a1.raw.jsonl` | `46ccd11cbc20f0fa019630f3d796934c5b27b27e59d58c7a74b5bb143ac270cf` | `2ba8e00e909470252a1400e61daae30a4fd4715d16dddaf63e9e1d5a1648cc2d` | yes |
| `raw/detect/detect-sonnet-on-sonnet.a1.raw.jsonl` | `ebd30802238f35659b8d1b0272ef1b787358d2c82f4a13543e267846c6bf01c6` | `89471250952bcdcc70956d9c64f40c233f19e7562c78634bfc0f912e608ac85f` | yes |
| `raw/writers/write-claude-haiku-5-5.a1.raw.jsonl` | `dd732d35780380eaf5f4ec3980e2e152703798e489b5201bd623cb5766cf79f7` | `992e1bb426ea2daa51d785485d6b85e654857deed375cdeb18fac68efda07ed6` | yes |
| `raw/writers/write-claude-haiku-5-5.a2.raw.jsonl` | `a6c4e7898f71e8d3abd2a562d66f87c724807b7594793a9c5c86dcd818e6ad05` | `4b204078496a6e75e5b57914ab8fff3420b7aa05e62e9674c16600a1fef82880` | yes |
| `raw/writers/write-claude-haiku-5-5.a3.raw.jsonl` | `db0ac291a4d50d15e47cc6e446b67dc99d25d4b3fc0f9dc957fa2182e47b1548` | `58a2d2b1a4462f55700232259da6a87aa4e204ede22d9e44551ff37c9effb380` | yes |
| `raw/writers/write-claude-sonnet-5-5.a1.raw.jsonl` | `f74799e55bf927b59074089ed8e52e63ba18a02b39dfa9bb2715921ea7be8737` | `e594b2fec8bcdb1295f0aa6df2e8f39ae1420f7924ad279c577f87c622a1f8e9` | yes |
| `raw/writers/write-claude-sonnet-5-5.a2.raw.jsonl` | `4aed741f5ff1c9cbc5e3430e23b6af59dfa97e30b4d3d998c0e033ad6306797a` | `8af9124ebd579bd2c18e4348487ec3c0edd9cf9a51413de92dd7b12a663e8984` | yes |
| `raw/writers/write-claude-sonnet-5-5.a3.raw.jsonl` | `6f07db8f22d12235a98690a373053f283bf75755a8ffe3d284b9affa7e9d46e6` | `e5b974beda5f0601091aa043d6253361a4306a48e6d71e330be425f2c876337e` | yes |
| `raw/writers/write2-claude-haiku-5-5.a1.raw.jsonl` | `73a1ae648757e9675a690b7ecf82a8c218a107597ec63f3d67d0b2a315aaac5e` | `678bf61b9844c612b12911db4c872367295c81086fc9b3fd3e63415b9d7fec35` | yes |
| `raw/writers/write2-claude-sonnet-5-5.a1.raw.jsonl` | `f5bc78864b976032c0e0d3ba2c67ac9ef739f8ab9aaeb3aa7b92b801cc035236` | `72a61eb27c4cccf7560ef3544051a48250064951935b6e5d85bd48417493a6a8` | yes |
