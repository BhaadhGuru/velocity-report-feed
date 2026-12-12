# The Velocity Report — Spotify-ready mirror feed

This repository mirrors the public RSS feed for **The Velocity Report**
daily and adds only the channel author and owner email fields that
Spotify for Creators requires. Episode items, GUIDs, links, and audio
URLs are copied unchanged; the audio stays hosted where it already is.

- Mirror feed: https://bhaadhguru.github.io/velocity-report-feed/feed.xml
- Source feed: https://muse.ai/podcasts/feed/931510680045230/965d4cb8-0025-421b-9913-a71da7859be0

A GitHub Action (`Mirror Velocity Report feed`) refreshes the mirror
once a day after the daily episode publishes. If fetching or validating
the source feed fails, the run stops and the last good feed stays live.
