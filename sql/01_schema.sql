-- Retail Agent Network: star schema (SQLite / works with minor changes on SQL Server, PostgreSQL)
DROP TABLE IF EXISTS agent_monthly;
DROP TABLE IF EXISTS agents;
DROP TABLE IF EXISTS territories;

CREATE TABLE territories (
    territory_id   TEXT PRIMARY KEY,
    territory_name TEXT NOT NULL,
    area_type      TEXT CHECK (area_type IN ('Urban','Semi-urban','Rural')),
    population_k   INTEGER
);

CREATE TABLE agents (
    agent_id      TEXT PRIMARY KEY,
    territory_id  TEXT REFERENCES territories(territory_id),
    agent_type    TEXT,
    onboard_month DATE,
    churn_month   DATE,
    status        TEXT
);

CREATE TABLE agent_monthly (            -- fact table: one row per agent per month
    agent_id      TEXT REFERENCES agents(agent_id),
    month         DATE,
    txn_count     INTEGER,
    txn_value_usd REAL,
    stockout_days INTEGER,               -- days the agent ran out of float/stock
    PRIMARY KEY (agent_id, month)
);
CREATE INDEX ix_monthly_month ON agent_monthly(month);
