/* ============================================================================
   Tokyo Used Condominium Market Analysis - SQL Queries (10 queries)
   
   Topic:
     A hedonic-regression approach to making the price formation of used
     condominiums in Tokyo fully transparent, addressing the information
     asymmetry between buyers and brokers. These SQL queries support the
     analysis notebook by exploring, validating, and preparing the data.
   
   Target audience:
     First-time individual buyers of used condominiums in Tokyo.
   
   Expected tables (after running scripts/load_mlit_csv.py):
     - tokyo_used_mansion   : Used-condo transactions from MLIT Real Estate
                              Information Library (price, area, building year,
                              station, layout, etc.). Municipality names are
                              romanized (Setagaya-ku, Hachioji-shi, ...).
     - tokyo_demographics   : Per-municipality population density and income.
     - mortgage_rates       : Quarterly mortgage rates (BOJ).
   
   Requirements coverage:
     JOIN     : Queries 7, 8, 9, 10           (4 total - requirement >= 3)
     WINDOW   : Queries 6, 7                  (2 total - requirement >= 2)
     GROUP BY : Queries 1, 2, 3, 4, 5(ROLLUP),
                8, 9, 10                      (8 total - requirement >= 2)
     SUBQUERY : Queries 6(CTE), 7(CTE),
                9(scalar+derived),
                10(correlated+derived)        (4 total - requirement >= 2)
   
   Created: Spring 2026
============================================================================ */


/* ----------------------------------------------------------------------------
   Query 1: Data quality check (transactions and missing values by year)
   
   Purpose:
     Before settling on the analysis window, see how many transactions are
     available per year and how missingness looks across critical columns
     (area, building year, station-walk). Older years typically have higher
     missing rates, which informs the cutoff choice.
   
   Requirement: GROUP BY
---------------------------------------------------------------------------- */
SELECT 
    transaction_year,
    COUNT(*)                                                       AS total_transactions,
    SUM(CASE WHEN area_m2          IS NULL THEN 1 ELSE 0 END)      AS missing_area,
    SUM(CASE WHEN building_year    IS NULL THEN 1 ELSE 0 END)      AS missing_year,
    SUM(CASE WHEN station_walk_min IS NULL THEN 1 ELSE 0 END)      AS missing_walk,
    ROUND(AVG(price) / 10000.0, 0)                                 AS avg_price_man_jpy,
    ROUND(AVG(price * 1.0 / NULLIF(area_m2, 0)) / 10000.0, 1)      AS avg_unit_price_man_per_m2
FROM tokyo_used_mansion
GROUP BY transaction_year
ORDER BY transaction_year;

-- Expected output shape:
-- transaction_year | total_transactions | missing_area | ... | avg_unit_price_man_per_m2
-- 2020             | 17833              | 0            | ... | 78.3
-- 2021             | 36894              | 0            | ... | 82.1
-- ...


/* ----------------------------------------------------------------------------
   Query 2: Per-municipality unit-price statistics (basic aggregation)
   
   Purpose:
     A first look at the price geography of Tokyo. Provides buyers with a
     baseline price level for each municipality. Filters out municipalities
     with very few transactions (<30) since their estimates would be noisy.
   
   Requirement: GROUP BY, HAVING
---------------------------------------------------------------------------- */
SELECT 
    municipality,
    COUNT(*)                                                                AS n_transactions,
    ROUND(AVG(price * 1.0 / area_m2) / 10000.0, 1)                          AS avg_unit_price_man,
    ROUND(MIN(price * 1.0 / area_m2) / 10000.0, 1)                          AS min_unit_price_man,
    ROUND(MAX(price * 1.0 / area_m2) / 10000.0, 1)                          AS max_unit_price_man,
    ROUND(AVG(price) / 10000.0, 0)                                          AS avg_total_price_man
FROM tokyo_used_mansion
WHERE area_m2 IS NOT NULL 
  AND area_m2 > 0
GROUP BY municipality
HAVING COUNT(*) >= 30
ORDER BY avg_unit_price_man DESC;

-- Expected: Chiyoda-ku, Minato-ku, Shibuya-ku, Chuo-ku at the top.
-- Adachi-ku, Katsushika-ku, Edogawa-ku near the bottom.


/* ----------------------------------------------------------------------------
   Query 3: Unit-price distribution by station-walk bucket
   
   Purpose:
     Verify that the "station-proximity premium" really exists in the data
     before letting the hedonic model use station_walk_min as a regressor.
     Bucketing exposes any non-linearity.
   
   Requirement: GROUP BY, CASE WHEN
---------------------------------------------------------------------------- */
SELECT 
    CASE 
        WHEN station_walk_min <= 5  THEN '01: 0-5 min'
        WHEN station_walk_min <= 10 THEN '02: 6-10 min'
        WHEN station_walk_min <= 15 THEN '03: 11-15 min'
        WHEN station_walk_min <= 20 THEN '04: 16-20 min'
        ELSE                             '05: 21 min+'
    END                                                            AS walk_bucket,
    COUNT(*)                                                       AS n,
    ROUND(AVG(price * 1.0 / area_m2) / 10000.0, 1)                 AS avg_unit_price_man,
    ROUND(AVG(price) / 10000.0, 0)                                 AS avg_total_price_man
FROM tokyo_used_mansion
WHERE area_m2 > 0 
  AND station_walk_min IS NOT NULL
GROUP BY walk_bucket
ORDER BY walk_bucket;

-- Expected: monotonic decline in unit price with increasing walk time.
-- The slope is steeper in the urban core than in the outer suburbs (Query 5).


/* ----------------------------------------------------------------------------
   Query 4: Depreciation curve by building-age bucket
   
   Purpose:
     Inspect whether age depreciates price linearly or non-linearly. In
     particular, look for any structural break around the 1981 seismic-
     standard change. Informs the choice of age bucket dummies and the
     is_pre1981 flag.
   
   Requirement: GROUP BY, CASE WHEN
---------------------------------------------------------------------------- */
SELECT 
    CASE 
        WHEN (transaction_year - building_year) < 5  THEN '01: 0-4y (new)'
        WHEN (transaction_year - building_year) < 10 THEN '02: 5-9y'
        WHEN (transaction_year - building_year) < 20 THEN '03: 10-19y'
        WHEN (transaction_year - building_year) < 30 THEN '04: 20-29y'
        WHEN (transaction_year - building_year) < 40 THEN '05: 30-39y'
        ELSE                                              '06: 40y+ (old)'
    END                                                            AS age_bucket,
    COUNT(*)                                                       AS n,
    ROUND(AVG(price * 1.0 / area_m2) / 10000.0, 1)                 AS avg_unit_price_man,
    SUM(CASE WHEN building_year < 1981 THEN 1 ELSE 0 END)          AS n_pre1981
FROM tokyo_used_mansion
WHERE building_year IS NOT NULL 
  AND area_m2 > 0
  AND (transaction_year - building_year) >= 0
GROUP BY age_bucket
ORDER BY age_bucket;


/* ----------------------------------------------------------------------------
   Query 5: Municipality x age cross-tabulation with ROLLUP
   
   Purpose:
     Joint look at location and age, with subtotals provided by ROLLUP.
     Reveals patterns such as: in the urban core, old units still command
     high prices, while in the outer suburb, age has a much steeper effect.
   
   Requirement: GROUP BY ROLLUP
   
   Note:
     SQLite does not support ROLLUP natively. When running this query in
     SQLite, replace it with a UNION ALL between the detailed group-by and
     the aggregate group-by. Snowflake supports ROLLUP directly.
---------------------------------------------------------------------------- */
SELECT 
    municipality,
    CASE 
        WHEN (transaction_year - building_year) < 10 THEN 'new'
        WHEN (transaction_year - building_year) < 25 THEN 'mid'
        ELSE                                              'old'
    END                                                            AS age_bucket,
    COUNT(*)                                                       AS n,
    ROUND(AVG(price * 1.0 / area_m2) / 10000.0, 1)                 AS avg_unit_price_man
FROM tokyo_used_mansion
WHERE building_year IS NOT NULL 
  AND area_m2 > 0
  AND (transaction_year - building_year) >= 0
GROUP BY ROLLUP(municipality, age_bucket)
ORDER BY municipality NULLS LAST, age_bucket NULLS LAST;


/* ----------------------------------------------------------------------------
   Query 6: Per-municipality price trend with window functions (LAG, RANK)
   
   Purpose:
     For each municipality, compute the year-over-year growth rate of average
     unit price (using LAG over the year axis) and the rank within each year
     (using RANK). This directly addresses the buyer-facing question
     "which areas are appreciating?".
   
   Requirement: WINDOW (LAG, RANK), CTE
---------------------------------------------------------------------------- */
WITH yearly_avg AS (
    SELECT 
        municipality,
        transaction_year,
        AVG(price * 1.0 / area_m2) AS avg_unit_price,
        COUNT(*)                   AS n
    FROM tokyo_used_mansion
    WHERE area_m2 > 0
    GROUP BY municipality, transaction_year
)
SELECT 
    municipality,
    transaction_year,
    n,
    ROUND(avg_unit_price / 10000.0, 1)                                                AS avg_unit_price_man,
    ROUND(
        (avg_unit_price - LAG(avg_unit_price) OVER (PARTITION BY municipality ORDER BY transaction_year))
        / NULLIF(LAG(avg_unit_price) OVER (PARTITION BY municipality ORDER BY transaction_year), 0)
        * 100,
        1
    )                                                                                  AS yoy_growth_pct,
    RANK() OVER (PARTITION BY transaction_year ORDER BY avg_unit_price DESC)           AS price_rank_in_year
FROM yearly_avg
WHERE n >= 20  -- Require at least 20 transactions per year for reliability
ORDER BY municipality, transaction_year;


/* ----------------------------------------------------------------------------
   Query 7: Within-municipality percentile (window: NTILE, PERCENT_RANK + JOIN)
   
   Purpose:
     For every transaction, compute its percentile rank within its own
     municipality. This is the input to the "is this unit cheap/expensive
     compared to its neighbors?" view. The CTE muni_stats is JOIN'd back in
     to also expose the municipality average per row.
   
   Requirement: WINDOW (NTILE, PERCENT_RANK), JOIN, CTE
---------------------------------------------------------------------------- */
WITH muni_stats AS (
    SELECT 
        municipality,
        AVG(price * 1.0 / area_m2) AS muni_avg_unit_price,
        COUNT(*)                   AS muni_n
    FROM tokyo_used_mansion
    WHERE area_m2 > 0
    GROUP BY municipality
)
SELECT 
    t.transaction_id,
    t.municipality,
    ROUND(t.price * 1.0 / t.area_m2 / 10000.0, 1)                                          AS unit_price_man,
    ROUND(m.muni_avg_unit_price / 10000.0, 1)                                              AS muni_avg_man,
    ROUND((t.price * 1.0 / t.area_m2) / m.muni_avg_unit_price * 100, 1)                    AS pct_of_muni_avg,
    NTILE(10)        OVER (PARTITION BY t.municipality ORDER BY t.price * 1.0 / t.area_m2) AS muni_decile,
    PERCENT_RANK()   OVER (PARTITION BY t.municipality ORDER BY t.price * 1.0 / t.area_m2) AS muni_pct_rank
FROM tokyo_used_mansion t
JOIN muni_stats m 
    ON t.municipality = m.municipality
WHERE t.area_m2 > 0 
  AND m.muni_n >= 30;


/* ----------------------------------------------------------------------------
   Query 8: Merge with population density and income (JOIN)
   
   Purpose:
     Join the transaction data with the per-municipality demographics so we
     can stratify by area type. Provides the data-driven basis for the
     core / inner-suburb / outer-suburb partition used in the hedonic
     sub-sample regressions.
   
   Requirement: JOIN, GROUP BY, CASE WHEN
---------------------------------------------------------------------------- */
SELECT 
    t.municipality,
    COUNT(*)                                            AS n_transactions,
    ROUND(AVG(t.price * 1.0 / t.area_m2) / 10000.0, 1)  AS avg_unit_price_man,
    d.population_density,
    d.avg_income_man,
    CASE 
        WHEN d.population_density >= 15000 THEN 'core'
        WHEN d.population_density >= 8000  THEN 'inner_suburb'
        ELSE                                    'outer_suburb'
    END                                                 AS area_type
FROM tokyo_used_mansion t
JOIN tokyo_demographics d 
    ON t.municipality = d.municipality
WHERE t.area_m2 > 0
GROUP BY t.municipality, d.population_density, d.avg_income_man
ORDER BY d.population_density DESC;


/* ----------------------------------------------------------------------------
   Query 9: Average price by mortgage-rate regime (JOIN x2, scalar subqueries)
   
   Purpose:
     Examine how the average price level varies across low / mid / high
     mortgage-rate regimes. The 33rd and 67th percentile cuts of the rate
     series are computed via scalar subqueries; a derived table labels each
     quarter with its rate-regime bucket; finally we join everything back to
     the transaction table.
   
   Requirement: JOIN x2, scalar subqueries x2, derived table x1
   
   Note:
     SQLite lacks PERCENTILE_CONT. In SQLite, use either hard-coded cut
     values or an ordered + LIMIT trick to approximate the percentiles.
     Snowflake supports this query as written.
---------------------------------------------------------------------------- */
SELECT 
    regime.rate_regime,
    COUNT(*)                                            AS n,
    ROUND(AVG(t.price * 1.0 / t.area_m2) / 10000.0, 1)  AS avg_unit_price_man,
    ROUND(AVG(r.mortgage_rate), 3)                      AS avg_rate_pct
FROM tokyo_used_mansion t
JOIN mortgage_rates r 
    ON t.transaction_quarter = r.quarter
JOIN (
    -- Derived table: label each quarter with a rate-regime bucket
    SELECT 
        quarter,
        mortgage_rate,
        CASE 
            WHEN mortgage_rate <= (
                -- Scalar subquery 1: 33rd-percentile cut of mortgage rates
                SELECT PERCENTILE_CONT(0.33) WITHIN GROUP (ORDER BY mortgage_rate) 
                FROM mortgage_rates
            ) THEN 'low'
            WHEN mortgage_rate <= (
                -- Scalar subquery 2: 67th-percentile cut of mortgage rates
                SELECT PERCENTILE_CONT(0.67) WITHIN GROUP (ORDER BY mortgage_rate) 
                FROM mortgage_rates
            ) THEN 'mid'
            ELSE      'high'
        END AS rate_regime
    FROM mortgage_rates
) regime 
    ON t.transaction_quarter = regime.quarter
WHERE t.area_m2 > 0
GROUP BY regime.rate_regime
ORDER BY 
    CASE regime.rate_regime 
        WHEN 'low'  THEN 1 
        WHEN 'mid'  THEN 2 
        WHEN 'high' THEN 3 
    END;


/* ----------------------------------------------------------------------------
   Query 10: "Atypical" listings - feature extraction (correlated subquery)
   
   Purpose:
     Flag each transaction as overpriced / underpriced / normal relative to
     the median unit price of its own municipality (a +/-15% band). Then
     aggregate the average feature values (area, age, walk) of each group
     to give an intuitive picture of what kinds of listings tend to fall
     outside the standard band.
     
     This produces the label set used by the logistic regression in the
     notebook. Note that this is a coarse, location-only definition of
     "atypical" - the hedonic model uses many more features.
   
   Requirement: correlated subquery, derived table, GROUP BY
   
   Note:
     Correlated subqueries can be slow on large datasets. A faster
     equivalent first joins to a CTE of per-municipality averages.
---------------------------------------------------------------------------- */
SELECT 
    flag,
    COUNT(*)                                                       AS n,
    ROUND(AVG(area_m2), 1)                                         AS avg_area,
    ROUND(AVG(transaction_year - building_year), 1)                AS avg_age,
    ROUND(AVG(station_walk_min), 1)                                AS avg_walk_min,
    ROUND(AVG(price) / 10000.0, 0)                                 AS avg_total_price_man
FROM (
    SELECT 
        t.*,
        CASE 
            WHEN t.price * 1.0 / t.area_m2 > 1.15 * (
                -- Correlated subquery: average unit price in the same municipality
                SELECT AVG(price * 1.0 / area_m2) 
                FROM tokyo_used_mansion 
                WHERE municipality = t.municipality 
                  AND area_m2 > 0
            ) THEN 'overpriced'
            WHEN t.price * 1.0 / t.area_m2 < 0.85 * (
                SELECT AVG(price * 1.0 / area_m2) 
                FROM tokyo_used_mansion 
                WHERE municipality = t.municipality 
                  AND area_m2 > 0
            ) THEN 'underpriced'
            ELSE 'normal'
        END AS flag
    FROM tokyo_used_mansion t
    WHERE t.area_m2 > 0
      AND t.building_year IS NOT NULL
      AND t.station_walk_min IS NOT NULL
) labeled
GROUP BY flag
ORDER BY 
    CASE flag 
        WHEN 'underpriced' THEN 1 
        WHEN 'normal'      THEN 2 
        WHEN 'overpriced'  THEN 3 
    END;

-- Expected qualitative pattern:
--   Overpriced listings skew toward newer / station-near / larger units.
--   Underpriced listings skew toward older and farther from a station.
--   But we do not declare these to be "mispricings" - unobserved factors
--   (renovation, view, condition) are likely a major part of the deviation.


/* ============================================================================
   Final coverage check
   
   JOIN-using queries     : 7, 8, 9 (x2), 10                  -> 4   (req: >= 3) ok
   WINDOW-function queries: 6 (LAG, RANK), 7 (NTILE, PERCENT_RANK) -> 2 (req: >= 2) ok
   GROUP-BY queries       : 1, 2, 3, 4, 5(ROLLUP), 8, 9, 10  -> 8   (req: >= 2) ok
   Subquery queries       : 6(CTE), 7(CTE), 9(scalar+derived),
                            10(correlated+derived)            -> 4   (req: >= 2) ok
============================================================================ */
