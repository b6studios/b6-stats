# b6-stats

Public follower, view and engagement numbers for the shows on b6studios.com.

`stats.json` is refreshed every morning by a scheduled Claude task that pulls from Statusbrew and runs `tools/make_stats.py`. The website reads this file when someone visits; if it can't, the site falls back to the numbers built into the page.

- **Followers:** Instagram + TikTok + YouTube + Threads (Facebook page followers are not counted).
- **Views:** lifetime views across Instagram, TikTok (video views), Facebook, YouTube and Threads.
- **Engagement:** Instagram engagements ÷ Instagram reach over the last 60 days.

Nothing private belongs in this repository: it is public.
