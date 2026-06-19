-- Optional SQL equivalent of the engagement funnel comparison.

WITH staged AS (
    SELECT
        session_id,
        bot_flag,
        CASE WHEN session_id IS NOT NULL THEN 1 ELSE 0 END AS stage_1_session,
        CASE WHEN page_views > 1 OR bounce_rate < 0.45 THEN 1 ELSE 0 END AS stage_2_engaged_visit,
        CASE
            WHEN (page_views > 1 OR bounce_rate < 0.45)
             AND session_duration_min >= 1.0
             AND time_on_page_min >= 0.5
            THEN 1 ELSE 0
        END AS stage_3_qualified_interest,
        CASE WHEN conversion_flag = 1
              AND (page_views > 1 OR bounce_rate < 0.45)
              AND session_duration_min >= 1.0
              AND time_on_page_min >= 0.5
            THEN 1 ELSE 0
        END AS stage_4_conversion
    FROM bot_scored_sessions
),
cohorts AS (
    SELECT 'all_traffic' AS funnel_cohort, * FROM staged
    UNION ALL
    SELECT 'human_only' AS funnel_cohort, * FROM staged WHERE bot_flag = 0
    UNION ALL
    SELECT 'bot_only' AS funnel_cohort, * FROM staged WHERE bot_flag = 1
)
SELECT
    funnel_cohort,
    SUM(stage_1_session) AS sessions,
    SUM(stage_2_engaged_visit) AS engaged_visit,
    SUM(stage_3_qualified_interest) AS qualified_interest,
    SUM(stage_4_conversion) AS conversions
FROM cohorts
GROUP BY funnel_cohort
ORDER BY funnel_cohort;
