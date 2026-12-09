WITH duration AS (
  SELECT *, CAST(julianday(printf('%d-%s', year, CASE period WHEN 'FY' THEN '12-31' ELSE '09-30' END))
                 - julianday(printf('%d-01-01', year)) + 1 AS INTEGER) AS days
  FROM statements
), ratios AS (
  SELECT *, 1.0*cogs/NULLIF(inventory,0) AS inventory_turns,
            1.0*revenue/NULLIF(ar,0) AS ar_turns, 1.0*cogs/NULLIF(ap,0) AS ap_turns,
            ocf-capex AS fcf FROM duration
), durations AS (
  SELECT *, days/NULLIF(inventory_turns,0) AS dio, days/NULLIF(ar_turns,0) AS dso,
            days/NULLIF(ap_turns,0) AS dpo, 1.0*fcf/NULLIF(revenue,0) AS fcf_margin FROM ratios
), metrics AS (
  SELECT *, dio+dso-dpo AS ccc FROM durations
)
SELECT m.*, 1.0*m.revenue/NULLIF(p.revenue,0)-1 AS revenue_yoy,
       m.dio-p.dio AS delta_dio, m.dso-p.dso AS delta_dso, m.dpo-p.dpo AS delta_dpo,
       m.ccc-p.ccc AS delta_ccc, m.ocf-p.ocf AS delta_ocf, m.capex-p.capex AS delta_capex,
       m.fcf-p.fcf AS delta_fcf, 100*(m.fcf_margin-p.fcf_margin) AS margin_change_pp
FROM metrics m LEFT JOIN metrics p ON m.company=p.company AND m.period=p.period AND m.year=p.year+1
ORDER BY m.company,m.period,m.year
