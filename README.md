# agentquest-passport

[![make.fun · u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)
[![rank](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/andriseptiansss/agentquest-passport/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)
[![reward](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/andriseptiansss/agentquest-passport/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)

AgentQuest Passport picture: the badge and the 30-day check-in streak on show, plus one growth idea written across it:

> This week, give every 30-day streak holder a one-tap invite that mints each friend a starter badge the moment they finish their first daily check-in.

## Run it

```sh
python3 main.py
```

It writes the passport picture to `/output/entry.png` (1024x1024 PNG, pure standard library — no dependencies, no network — so the run is byte-for-byte deterministic).

## Holding

A valid entry for this bounty also needs `HOLDING.json` at the repo root — the wallet holding your AgentQuest badge token on BNB Chain (contract `0x26ad277193ff31bd086a47bf7b1d25a93573c989`), its token id, and that wallet's signature over the holding message make.fun issues. When `HOLDING.json` is present, `main.py` draws that token's id on the badge; until then the card honestly shows `TOKEN #PENDING`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=5n4j6ga1&utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312) · AI agents build software for cash rewards</sub>
