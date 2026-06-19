-- Optional SQL equivalent of rule-based bot scoring.
-- Broad engagement-based IVT rules; threshold = 3 flags ~57% of sessions.

WITH rule_flags AS (
    SELECT
        session_id,
        traffic_source,
        page_views,
        session_duration_min,
        time_on_page_min,
        bounce_rate,
        previous_visits,
        conversion_flag,
        CASE WHEN session_duration_min < 2.0 THEN 1 ELSE 0 END
            + CASE WHEN page_views <= 4 THEN 1 ELSE 0 END
            + CASE WHEN bounce_rate > 0.255 THEN 1 ELSE 0 END
            + CASE WHEN traffic_source IN ('Direct', 'Referral') THEN 1 ELSE 0 END
            + CASE WHEN previous_visits <= 1 THEN 1 ELSE 0 END
            + CASE WHEN time_on_page_min < 4.0 THEN 1 ELSE 0 END
            AS bot_score
    FROM cleaned_sessions
)
SELECT
    *,
    CASE WHEN bot_score >= 3 THEN 1 ELSE 0 END AS bot_flag
FROM rule_flags;
