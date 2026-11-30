# Six-Agent Trading Desk (Grok Chief of Staff)

Strict multi-agent trading desk. No agent can approve its own work. No invented market data or fabricated fills.

## Live-operation fields (added)

| Field | How to supply | Notes |
|-------|---------------|-------|
| **Real account equity** | `TD_ACCOUNT_EQUITY=50000` or constructor | Must be positive float |
| **Live market data / X news** | `TD_MARKET_DATA_PROVIDER` + `TD_X_BEARER_TOKEN` or ManualFeed | Never invents data |
| **Broker API keys + permissions** | `TD_BROKER_API_KEY`, `TD_BROKER_API_SECRET`, `TD_BROKER_NAME` | PaperBroker is default |
| **Explicit operator confirmation** | `TD_OPERATOR_CONFIRMATION_TOKEN` + pass same token at runtime | No auto-approve |
| **allow_live_execution** | `TD_ALLOW_LIVE_EXECUTION=true` | Defaults to false |

Even when all of the above are set, the default broker remains `PaperBroker`. A real exchange broker must be injected by the operator. The system will still refuse to invent fills.

## Quick start (simulation)

```bash
python -m simulation.run_sim
```

This runs two scenarios:
- A: incomplete config → blocked / rejected
- B: all live fields present + confirmation token, but still PaperBroker → blocked from real exchange

## Environment variables for live path

```bash
export TD_ACCOUNT_EQUITY=50000
export TD_ALLOW_LIVE_EXECUTION=true
export TD_OPERATOR_CONFIRMATION_TOKEN="your-secret-token"
export TD_BROKER_API_KEY="..."
export TD_BROKER_API_SECRET="..."
export TD_BROKER_NAME="paper"
export TD_MARKET_DATA_PROVIDER="manual"
export TD_X_BEARER_TOKEN=""
export TD_MARKETS="BTC-USD,ETH-USD"
```

Then in code:

```python
from config.operator_limits import OperatorLimits
from core.chief_of_staff import ChiefOfStaff

limits = OperatorLimits.from_env()
chief = ChiefOfStaff(limits)
plans = chief.run_cycle(observations, confirmation_token="your-secret-token")
```

## Safety guarantees enforced in code

- Risk may only reduce or block size – never increase it.
- Executor requires Analyst + Skeptic + Risk approvals.
- Operator confirmation token is mandatory for any live path.
- Missing any live requirement → clear `BLOCKED` with the exact missing list.
- PaperBroker never sends orders to an exchange.
- Logger preserves original reasoning; no post-outcome rewriting.

## Dashboard

`dashboard/` is a minimal Next.js UI. Deploy to Vercel from that folder.

## Disclaimer

Research / simulation framework. You are solely responsible for any live use, keys, and capital.
