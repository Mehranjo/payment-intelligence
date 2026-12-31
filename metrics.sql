-- One row per provider and UTC hour. Independent probes include silent hours.
WITH traffic AS (
 SELECT bank, hour_id, COUNT(*) attempts,
 SUM(CASE WHEN outcome='paid' THEN 1 ELSE 0 END) paid,
 SUM(CASE WHEN outcome='timeout' THEN 1 ELSE 0 END) timeouts,
 SUM(CASE WHEN outcome='declined' THEN 1 ELSE 0 END) declines,
 SUM(CASE WHEN outcome='timeout' THEN cents ELSE 0 END) uncertain_cents,
 SUM(CASE WHEN ms>1500 THEN 1 ELSE 0 END) slow
 FROM payments GROUP BY bank,hour_id
)
SELECT p.bank,p.hour_id,p.failed_minutes,
 COALESCE(t.attempts,0) attempts, COALESCE(t.paid,0) paid,
 COALESCE(t.timeouts,0) timeouts, COALESCE(t.declines,0) declines,
 COALESCE(t.uncertain_cents,0) uncertain_cents, COALESCE(t.slow,0) slow
FROM probes p LEFT JOIN traffic t ON p.bank=t.bank AND p.hour_id=t.hour_id
ORDER BY p.hour_id,p.bank
