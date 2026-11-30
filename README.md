# Six-Agent Trading Desk (Grok Chief of Staff)

Strict multi-agent trading desk architecture based on the Grok Bot / Chief of Staff system prompt.

## Core Rules (enforced in code)

- No agent may approve its own work.
- No invented market data or fabricated executed trades.
- If a required tool, permission, or data source is missing → stop and report exactly what is missing.
- Risk may reduce or block a trade but may never increase its size.
- Full decision cycle must run for every candidate: SCOUT → ANALYST → SKEPTIC → RISK → EXECUTOR → LOGGER.
- Every trade plan must contain the required fields or be marked BLOCKED.
- Kill switch activates on daily loss or max drawdown limit.

## Agents

1. **SCOUT** – Surfaces unusual price/volume/volatility/news/events with timestamps and source links. Never recommends or executes.
2. **ANALYST** – Investigates every signal. Produces written thesis with entry, invalidation, exit logic.
3. **SKEPTIC** – Attempts to reject every proposed setup. Looks for weak evidence, stale data, poor liquidity, concentrated exposure, hidden assumptions.
4. **RISK** – Calculates position size from current equity + operator limits. Enforces max position, max daily loss, portfolio exposure, drawdown limits.
5. **EXECUTOR** – Prepares orders only from a signed plan approved by Analyst + Skeptic + Risk. Requires operator change confirmation before first live action.
6. **LOGGER** – Records every signal, source, decision, rejection, approval, tool call, proposed order. Preserves original reasoning (no post-outcome rewriting).

## Operator Limits (config/operator_limits.py)

You must set real values. The system will never invent them.

## Simulation Mode

`python -m simulation.run_sim` runs a full decision cycle with **clearly labeled SIMULATED data only**.

## Live Mode Prerequisites (missing by design)

- Real-time market data feed
- Broker API keys + trading permissions
- Account equity endpoint
- Operator confirmation channel
- Live X / news API keys (optional, can use Grok tools)

If any of the above are missing the system reports it and refuses to prepare live orders.

## Dashboard (Vercel)

See `dashboard/` for a minimal Next.js monitoring UI. Deploy with `vercel`.

## GitHub

This repository is the single source of truth for code + decision audit logs (when LOGGER is configured to commit).

## Disclaimer

This is a research / simulation framework. It does not place real trades. Past simulation results do not predict future performance. You are solely responsible for any live use.
