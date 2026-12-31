# Payment intelligence

[Explore the live dashboard](https://mehranjo.github.io/payment-intelligence/)

One million synthetic attempts across four providers. Filter daily timeout exposure and decline counts, then open the four decision notes to see what to investigate and how to measure recovery.

Open [the dashboard](index.html) offline. Choose a provider to inspect its alert queue. [Hourly facts](hourly.csv) contain synthetic observations only. The time axis runs from hour 0 to 167 UTC. Each provider has 60 modeled probe observations per hour, aggregated before joining payment facts.

## Architecture

```mermaid
flowchart TD
 A[Seeded payment events] --> B[SQLite]
 C[Minute probe totals] --> B
 B --> D[Hourly SQL aggregation]
 D --> E[Python alert rules]
 E --> F[CSV and static HTML]
 F --> G[Browser filters and charts]
 A --> H[Optional PostgreSQL comparison]
 C --> H
```

The SQL left join preserves missing traffic. Hourly counts feed weighted weekly rates. The browser reads only aggregates. No live financial APIs are involved. Run the local demo with SQLite. PostgreSQL is an optional comparison path and has not been runtime-tested.

## Reproduce
Run python generate.py with Python 3.10+ from this folder, then node verify.js. The seeded generator streams attempts into SQLite in memory. [SQL](metrics.sql) preserves empty hours with a left join. The Python layer checks counts and calculates alerts before embedding hourly facts into [the template](template.html). Recommendations describe this fixed scenario. Revisit them when changing the simulation.

Optional PostgreSQL 16 comparison: run python export_pg.py first, set POSTGRES_PASSWORD in the current shell and run docker compose up -d. After initialization run docker compose exec demo psql -U postgres -f /tmp/metrics.sql. Compare the nine raw columns to hourly.csv. Stop with docker compose down. The demo database is temporary. No host port is exposed.

## Product decision
Review Cedar first under a policy that prioritizes the largest single hour of unresolved payment value. Its 654 timeouts represent $65,909.18 awaiting confirmation versus $52,659.05 for Atlas during its outage hour. Query settlement status before replaying requests. Track the count still unresolved at 30 minutes. The simulation has no settlement feed and cannot establish lost revenue.

For a conversion investigation, Birch merits separate attention. Six hours of elevated declines coincided with passing probes. Compare issuer reason codes before changing routing. For Delta, compare gateway counts with log ingestion. The hourly data cannot identify the cause of missing traffic. The 99.9% target is illustrative and applies separately to each provider.

## سابقهٔ تغییرات
### ۱۴۰۵/۱۰/۱۰
برای بررسی اولویت اختلال‌ها، تولید داده، تجمیع ساعتی، داشبورد و خروجی CSV ساخته شد. اجرای محلی SQLite روی یک میلیون تلاش، ۶۷۲ ردیف یکتا و ۱۳ ساعت هشدار در سطح بانک تولید کرد. جمع وضعیت‌ها با کل برابر بود و آزمون پنج حالت فیلتر در Node موفق شد. ساختار Compose معتبر بود ولی موتور Docker در دسترس نبود و اجرای PostgreSQL تأیید نشده است. نسخه محلی است و داده عملیاتی ندارد.
