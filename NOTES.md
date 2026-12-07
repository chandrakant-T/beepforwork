# Issues
1. Duplicate records (J301–J325) with tracking params (`?utm_source=feed`).
2. Inconsistent casing in `title` and `city`, plus variant city names (`bangalore`/`Bengaluru`, `Gurgaon`/`Gurugram`, `Delhi`/`New Delhi`).
3. Experience strings vary and `min_years` used upper bound instead of lower bound.
# Solution
1. Normalize city, title, experience, and URLs before deduplicating.
2. Deduplicate using canonical URL and normalized job fields, then filter freshers sorted newest first.
# Not Done
- Backend `GET /jobs` HTTP endpoint not completed yet (built mobile-first HTML/JS page).
- Used Gemini to help structure, debug, and refine the code.