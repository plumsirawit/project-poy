# Updating the family page

The public [Thai page](https://plumsirawit.github.io/project-poy/) and [English view](https://plumsirawit.github.io/project-poy/?lang=en) share one static site. GitHub Pages publishes `main` from `/docs`. There is no build, tracking, API key, live feed or automated agent access.

## Worker handoff

1. For a reviewed milestone, offer a short Thai and English summary in the research PR. Include the exact data commit, experiment ID, limitations, coordinator decision and any supporting primary references. Report disagreements explicitly. Keep medical histories, names, locations, identifiable drawings, credentials, raw logs and unreviewed claims off the site.
2. Propose a separate draft PR against main for changes to docs. Link to the reviewed evidence. Never change deployment settings or publish directly as a worker. The owner reviews and merges. If the decision is pending, keep the last reviewed plan visible.
3. Update the date and progress text in docs/index.html, including the Buddhist and Gregorian years. English alternatives are data-en attributes. Update illustrations and the experiment catalog in docs/site.js as needed. Separate a concept, a synthetic demonstration, an unoccupied test and any future physical evidence. Never equate software check counts with safety evidence.
4. Keep links relative to the repository path. Use local assets. Check the source against the archived data and rerun the relevant research tests. The E00 page shows the external channel, a slip trace and exact beam-tip ratios. Do not hard-code a new milestone without its source.

## Preview

Run `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs` from the repository root. Visit the local server at port 8000 in Thai and with `?lang=en`. Check keyboard focus, phone and desktop layouts, all options, anchor links and references. The site has no dependencies. After a merge, check the Pages deployment and confirm that the public page shows the reviewed change.
