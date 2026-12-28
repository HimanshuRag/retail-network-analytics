# Project Plan — Retail Network Optimization Program

*Example project documentation prepared by Md Hasanujamman Bari to show how the analysis in this
repository would be run as a real project. Names and figures are illustrative.*

## 1. Project charter

| Item | Detail |
|---|---|
| **Project name** | Retail Network Optimization Program (RNOP) |
| **Sponsor** | VP, Retail Distribution |
| **Project manager** | Md Hasanujamman Bari |
| **Problem statement** | Network growth has slowed from 49% to 5% YoY while servicing costs keep rising. Rural territories are over-covered and frequently out of stock. |
| **Goal** | Raise transactions per agent by 15% in 12 months without increasing total servicing cost |
| **In scope** | 6 territories, ~460 active agents, float/stock replenishment process, agent performance framework |
| **Out of scope** | Pricing changes, new product launches, IT system replacement |
| **Budget** | Internal resources + training budget |
| **Duration** | 10 weeks (analysis + pilot), then rollout |

## 2. Stakeholders (RACI)

| Activity | Sponsor | PM | Territory Managers | Finance | IT / Data | Field Sales |
|---|---|---|---|---|---|---|
| Approve scope & budget | **A** | R | C | C | I | I |
| Data extraction & KPI model | I | A | C | I | **R** | I |
| Agent review list | I | A | **R** | C | C | C |
| Replenishment redesign | C | A | R | C | C | **R** |
| Pilot & rollout | A | **R** | R | I | C | R |

R = Responsible, A = Accountable, C = Consulted, I = Informed

## 3. Work breakdown structure (WBS)

1. **Initiation** — charter, stakeholder map, kickoff
2. **Data & diagnostics** — extract data (AS-400 / SQL), build KPI model, territory scorecards
3. **Design** — agent tiering rules, consolidation criteria, replenishment route redesign
4. **Pilot** — Hill Region: consolidate bottom-quartile agents, weekly float top-up
5. **Evaluate** — compare pilot vs control territory, go/no-go
6. **Rollout & close** — scale to rural territories, handover dashboard, lessons learned

## 4. Timeline (10 weeks)

| Phase | W1 | W2 | W3 | W4 | W5 | W6 | W7 | W8 | W9 | W10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Initiation | ■ | | | | | | | | | |
| Data & diagnostics | | ■ | ■ | ■ | | | | | | |
| Design | | | | ■ | ■ | | | | | |
| Pilot (Hill Region) | | | | | | ■ | ■ | ■ | | |
| Evaluate | | | | | | | | ■ | ■ | |
| Rollout decision & close | | | | | | | | | | ■ |

**Milestones:** M1 Charter signed (W1) · M2 KPI dashboard live (W4) · M3 Pilot launch (W6) · M4 Go/No-go (W9)

## 5. RAID log

| Type | Description | Owner | Response |
|---|---|---|---|
| **Risk** | Agents removed in consolidation complain or switch to a competitor | Territory Mgr | Offer transfer to nearby high-performing agent; communicate early |
| **Risk** | Data quality issues in legacy system extracts | IT / Data | Reconciliation checks against finance totals before analysis |
| **Assumption** | Stock-outs are a main driver of low rural volume | PM | Test in pilot vs control territory |
| **Issue** | Field team capacity limited during festival peak (Apr, Jun) | Field Sales | Schedule pilot outside peak months |
| **Dependency** | Finance approval of new top-up route cost | Finance | Business case ready by W5 |

## 6. KPIs tracked

| KPI | Baseline (2024) | Target |
|---|---|---|
| Transactions per agent / month (network) | ~1,650 | +15% |
| Hill Region txns per agent / month | 658 | 850 |
| Agent-months with 3+ stock-out days | 12% | < 5% |
| Months to productivity (new agents) | 6 | 4 |
| Bottom-quartile share of agents in rural areas | high | reduced by consolidation |
