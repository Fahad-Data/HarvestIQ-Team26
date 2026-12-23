-- Build coded transaction and reference tables from the validated in-memory
-- projection. BRD rules 1-2 and Q6: qtl, kg/100, 50 kg sacks except 45 kg
-- Gonya at Deola on purchases. Missing buy point uses the default with a flag.
CREATE TABLE transactions AS
WITH converted AS (
    SELECT source_file, csv_record, txn_day::DATE AS txn_day, pay_day::DATE AS pay_day,
        is_buy, member_code, village_id, chawl,
        CASE WHEN is_buy THEN nullif(replace(venue,' centre',''),'') END AS centre,
        CASE WHEN NOT is_buy THEN
            CASE WHEN venue='lasalgaon apmc' THEN 'lasalgaon'
                 WHEN venue='pimpalgaon baswant' THEN 'pimpalgaon' ELSE venue END
        END AS sale_market,
        CASE WHEN crop IN ('red','lal','kharif red') THEN 'RED' ELSE 'RABI' END AS variety,
        CASE WHEN grade_label IN ('a','a grade','super','gola','55mm+') THEN 'A'
             WHEN grade_label IN ('b','b grade','golta','medium') THEN 'B' ELSE 'C' END AS grade,
        qty::DECIMAL(19,6) * CASE
            WHEN unit_label='kg' THEN 0.01
            WHEN unit_label='qtl' THEN 1.00
            WHEN is_buy AND unit_label='gonya' AND venue='deola centre' THEN 0.45
            ELSE 0.50 END AS qty_qtl,
        is_buy AND unit_label='gonya' AND venue='' AS check_weight,
        rate::DECIMAL(16,6) * CASE WHEN rate::DECIMAL(16,6)<100 THEN 100 ELSE 1 END AS inr_qtl,
        amount::DECIMAL(18,4) AS recorded_inr
    FROM safe_input
)
SELECT *, qty_qtl * inr_qtl AS computed_inr FROM converted;

ALTER TABLE transactions ADD PRIMARY KEY (source_file, csv_record);
CREATE TABLE members AS SELECT DISTINCT member_code FROM transactions WHERE member_code IS NOT NULL;
CREATE TABLE villages AS SELECT DISTINCT village_id FROM transactions WHERE village_id IS NOT NULL;
CREATE TABLE centres AS SELECT DISTINCT centre FROM transactions WHERE centre IS NOT NULL;
CREATE TABLE markets AS SELECT DISTINCT sale_market FROM transactions WHERE sale_market IS NOT NULL;
CREATE TABLE calendar AS SELECT d::DATE AS day FROM
    generate_series(DATE '2025-12-01', DATE '2026-11-30', INTERVAL 1 DAY) t(d);

-- Quotes must be approved, same variety and day. No forward fill. The additional
-- modal view never changes the audited purchase reference (22 Dec clarification).
CREATE VIEW measures AS
WITH priced AS (
    SELECT t.*, q.modal AS modal_context,
        CASE WHEN is_buy AND grade='A' OR sale_market='direct (export)' THEN q.high
             WHEN is_buy AND grade='C' THEN q.low ELSE q.modal END AS benchmark,
        CASE WHEN NOT is_buy AND sale_market NOT IN ('lasalgaon','pimpalgaon','direct (export)')
                 THEN 'no approved market'
             WHEN q.day IS NULL THEN 'no approved same-day variety quote' END AS unmatched_reason,
        CASE WHEN is_buy THEN pay_day-txn_day END AS payment_days,
        computed_inr-recorded_inr AS amount_difference
    FROM transactions t LEFT JOIN quotes q ON q.day=t.txn_day AND q.variety=t.variety
        AND q.market=CASE WHEN t.is_buy OR t.sale_market='direct (export)'
                          THEN 'lasalgaon' ELSE t.sale_market END
)
SELECT *, inr_qtl-benchmark AS gap_inr_qtl, 100*gap_inr_qtl/benchmark AS gap_pct,
    CASE WHEN NOT is_buy THEN NULL WHEN payment_days IS NULL THEN 'missing'
         WHEN payment_days<0 THEN 'pre-dated' WHEN payment_days<=7 THEN 'on time'
         ELSE 'late' END AS payment_status
FROM priced;

-- Provisional Q22 denominator: all loaded purchases, not only known payments.
CREATE VIEW payments AS
SELECT date_trunc('month',txn_day) AS period, centre, count(*) AS purchases,
    countif(payment_status='on time') AS timely,
    100.0*timely/purchases AS timely_pct,
    countif(payment_status='missing') AS missing, countif(payment_status='pre-dated') AS predated,
    avg(payment_days) FILTER (WHERE payment_days>=0) AS avg_verified_days
FROM measures WHERE is_buy GROUP BY ALL;

CREATE VIEW monthly_prices AS
SELECT date_trunc('month',txn_day) AS period, variety, is_buy,
    sum(qty_qtl) AS volume_qtl, sum(computed_inr)/volume_qtl AS avg_inr_qtl,
    count(benchmark) AS matched, count(*) AS total
FROM measures GROUP BY ALL;
