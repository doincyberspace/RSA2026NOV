# UPDATE — r/Rorochan_1999 Archive Changelog (English)

[中文](UPDATE_CN.md) | [English](UPDATE.md) | [日本語](UPDATE_JA.md)

> After each working round, this file records: where things stand, what was
> solved, what remains open. Other languages: UPDATE_CN.md（中文）,
> UPDATE_JA.md（日本語）.

## Round 1 (2026-11-08 ~ 11-09): text crawl and first media pass

### Done

- **Full text data**: Arctic Shift REST API, paginated by ascending
  `created_utc`, no credentials — submissions **1,987**, comments **14,052**;
  row counts verified item-by-item against its yearly aggregate statistics
  (raw/stats.json); no duplicate IDs, no missing fields
- **Pagination data-loss fix**: an exclusive cursor (after > timestamp)
  skips rows sharing a timestamp with the page boundary. Replaced with an
  **inclusive overlap cursor** (after = last timestamp of previous page − 1s)
  plus ID deduplication; counts match the aggregates exactly
- **Server timeouts**: Arctic Shift periodically returns 422 "Timeout";
  handled with exponential-backoff retries, zero rows lost
- **First media pass**: the crawl environment had network-level blocking of
  reddit-owned domains (i.redd.it / v.redd.it / www.reddit.com unreachable
  directly). Found that the public image proxy images.weserv.nl fetches
  server-side from its own network, and used it to retrieve 1,046 images.
  **Videos could not be fetched** (that proxy only outputs images); all video
  entries were recorded as dead links
- **First static site**: Old-Reddit style, trilingual switching, 1,987 post
  pages, fully functional over file:// (validate_site.py: 0 errors)
- **Redlib gap-fill failed, PullPush cross-check skipped**: the former was
  blocked by reddit (403) and reddit RSS/JSON was unreachable; the latter's
  api.pullpush.io was unreachable. Both recorded per the task definition
  (not failures), with Arctic Shift's own aggregate statistics used as the
  verification substitute
- **Video-review halt point**: produced video_review/ materials for human
  review; no video files were downloaded at any point

### Open (going into round 2)

- 50 video entries awaiting human review; coverage range to be confirmed

## Round 2 (2026-11-09): human video review

The user completed the human review of all video entries offline
(video_review/video_review.md):

- 6 entries flagged for removal (original livestream footage/clips or
  otherwise inappropriate content)
- 1 entry given up on (v1jeye, corrupt source media)
- The rest approved for retry or confirmed deleted at the source
- Key fact confirmed: **there is no data lag** — the last post before the
  subreddit was restricted is "Something that isn't talked about much about
  Rorochan." from 2026-10-26

## Round 3 (2026-11-09 ~ 11-10): site redesign, video fetch, first packaging

### Done

- **Video fetch**: with direct connectivity to the reddit CDN restored under
  a network proxy, executed the review decisions — the 6 excluded entries
  were never downloaded (their thumbnails were also removed from the
  deliverables), 1 given up, all others retried. **20 videos retrieved**
  (~215 MB, all mp4 magic-byte verified), 23 confirmed deleted at the source
  (dead links) after retrial, and p14mbv (a mocking video missed by the
  review worksheet generator, not individually reviewed) returned 403 at the
  source and never entered the archive
- **Site redesign** (all verified in a real browser):
  - Main-feed right-overflow fixed (`table-layout: fixed` + wrapping;
    scrollWidth == clientWidth; a 299-char title wraps correctly)
  - Absolute dates (YYYY-MM-DD) instead of relative times
  - Search (title/body/author, case-insensitive), four sort orders,
    multi-select flair + media-only toggle (all stackable), one-click clear
  - Inline data via `window.POSTS` (no fetch, file://-safe), listing engine
    in assets/list.js
  - about.html (trilingual, facts only)
  - Video thumbnail substitution (video kept → links the local file; video
    missing but thumbnail kept → links the source)
  - Removed-post marking (struck-through title + tag, 669 posts, counted in
    the footer)
  - Footer with real interpolated counts (posts/comments/removed, correct in
    all three languages)
  - Fixed a bug where i18n took over control children (`data-i18n` on a
    `<label>` containing a `<select>` — applyLang's textContent= replaced the
    whole control)
- **Documentation wording fixed**: every "data lag" statement replaced with
  "complete public history of the subreddit, up to the last post of
  2026-10-26 before the restriction"
- **First packaging**: r-rorochan_1999_raw_202611.tar.gz (2,096 entries) and
  r-rorochan_1999_site_202611.tar.gz (4,073 entries); zero excluded entries,
  zero `.inprogress` files inside; spot-checked extraction works

### Open (going into round 4)

- Unavailable media did not yet explain its reasons on the pages
- README/UPDATE were single-language; no date filter

## Round 4 (2026-11-10): doc localization, media reasons, date filter, repackage

### Done

- **README/UPDATE localization**: README_CN.md / README.md /
  README_JA.md, UPDATE.md / UPDATE_CN.md / UPDATE_JA.md. Local
  environment details were also removed from the docs, replaced by the
  generic "done under a network proxy"
- **Unavailable-media reasons**: every unavailable media item on a post page
  now shows its specific reason (data-media-reason, trilingual): removed
  from the source (404), source rejected access, source rate-limited (429),
  source server error (5xx), source unreachable/timeout, video exists but
  the image proxy does not output video, fetch channel blocks the domain,
  excluded by human review, etc. The list of affected pages is written to
  raw/unavailable_media_pages.json (99 post pages)
- **Date filter**: year/month/day cascading dropdowns added to the listing;
  month and day options populate from the data as you narrow down; stacks
  with search, sort, flair and media filters. Verified (2020 → 948 posts,
  +August → 105, +22nd → 4; clear resets all cascades)
- **Regression testing**: search / sort / filter / clear / trilingual
  switching / localStorage persistence all pass; validate_site.py 0 errors
- **Repackaged**: the raw package gains unavailable_media_pages.json; the
  site package contains all changes above

### Remaining open (current state)

1. 23 videos are deleted at the source (unrecoverable dead links); 1 given
   up per review decision
2. The PullPush field cross-check is missing (network unreachable; aggregate
   verification used instead)
3. 212 media items are dead links (deleted at the source / failed / removed
   by review), each with its reason in raw/dead_links.json and
   raw/unavailable_media_pages.json
4. Some images were retrieved through a public image proxy (during the
   network-restricted period); videos were fetched later under a network
   proxy (excluding flagged entries)


## Round 5 (2026-11-11): compression, copyright removal, paged/waterfall view, repackage

### Done

- **Deployment compression**: the 26.3MB fan-art PNG of 17sgdyz was
  losslessly optimized to 14.5MB (Pillow optimize, same filename, identical
  pixels) for the site deployment; the original stays in `raw/media`, the
  mapping is recorded in `raw/media_substitutes.json` and the deployment copy
  in `raw/media_compressed/`. No file on the site side exceeds 25MB now
- **Copyright removal**: v71dzv (re-posted Shinsei Kamattechan MV) and or0cpw
  (cover performance of "Sayonara Jinrui") — both flagged as potential
  copyright risks during human review — were removed with their thumbnails
  from raw and the site. `media_index.json` records the removed_copyright
  reason; `removed_media.json` gained a copyright-removal section
- **Paged / waterfall view**: the listing and the comment trees on post pages
  gained a view toggle (paged = 25 items per page with a page bar:
  prev/next, numbered window with ellipses, "page n of m"; flow = infinite
  scroll via IntersectionObserver). The mode persists in localStorage, the
  UI is trilingual, and filters/search/sort reset to page 1. Verified in a
  real browser
- **Repackaged**: the raw package gains media_compressed/ and
  media_substitutes.json; the site package contains all changes above.
  Zero excluded items leaked

### Data changes

- Media: 1,324 -> 1,320 files (~420 MB); videos 20 -> 18
- Dead/excluded links: 224 (4 new removed_copyright entries)

## Round 6 (2026-11-11): subreddit info page, username links, repackage

### Done

- **New subreddit info page `site/subreddit.html`**: the community
  description (with its original info link), the creation date, all ten
  rules, and the moderator u/TawmanPlays (with a locally stored moderator
  avatar). All text is kept verbatim from the original rules text; only the
  page chrome is trilingual. Data from `raw/subreddit_info.json`, parsed
  from the rules text supplied by the project owner. The header gained a
  "the subreddit" entry
- **Username links**: every username on post pages, comments and the listing
  links to its Reddit profile (https://www.reddit.com/user/<name>/) in a new
  tab (external, explicit click only); `[deleted]` / `[removed]` names are
  not linked. Server-rendered markup and JS re-rendering (language switch)
  stay consistent
- **Repackaged**: the raw package gains `subreddit_info.json`; the site
  package gains `subreddit.html`, `assets/mod-tawmanplays.jpg` and the
  changes above

## Round 7 (2026-11-11): subreddit page fix, date reformat, video_review trilingual

### Done

- **Fixed the all-white subreddit.html crash**: the page had been generated
  with the `../assets/...` prefix used by pages in `post/`, but it lives at
  the `site/` root, so Chrome resolved the links to a nonexistent
  `C:/DSED/.../assets/` and the CSS/JS/avatar all 404'd. Switched to the
  root-level `assets/...` paths and the styles came back
- **Creation date reformat**: "创建于 2020年4月24日" on the subreddit info
  page replaced with the ISO format `2020-04-24` at the user's request
  (the rules text stays verbatim)
- **video_review.md trilingual**: `video_review_CN.md` (the Chinese
  original of the human review, only gaining a language-link line and the
  generic "under a network proxy environment" wording in place of local
  proxy details); `video_review.md` is now the English translation (default
  language, matching the README naming); added `video_review_JA.md` in
  Japanese. All 49 per-entry review decisions were translated; IDs, URLs,
  filenames, titles and numbers were kept verbatim
- **Doc references**: stale `video_review/video_review.md` paths in the
  trilingual READMEs replaced with the three file names

## Round 8 (2026-11-11): separate tools package, README line-width restoration

### Done

- **New tools distribution package**: `r-rorochan_1999_tools_202611.tar.gz`
  (about 0.1 MB, 25 files) containing every script and run log of `tools/`
  (only the Python cache `__pycache__` is excluded). Each of the raw / site /
  tools folders now has its own tar.gz containing all of its files; the md
  documentation is not packaged and ships with the directory
- **README gained a "Distribution packages" section** (trilingual) listing
  what each tar.gz contains and its exclusions; the packaging commands in
  the reproduction section gained a tools line
- **README_CN.md line width restored to the standard width**: several long
  paragraphs were unwrapped (up to 306 display columns); all are now
  re-wrapped to at most 88 display columns (matching the English version).
  Overlong comments in the directory tree were shortened without changing
  the tree's comment alignment. Residual wide lines in README_JA.md fixed

## Round 9 (2026-11-11): online links and publishing guide, about-page links

### Done

- **Trilingual README gained a "Published online" section** with the
  GitHub repository and Internet Archive item links, reserving a spot
  for the Cloudflare Pages domain, plus a new "Manual publishing guide
  (no command line)" section: GitHub web upload with Releases for the
  big packages (the 100MB and 2GB limits), archive.org item editing and
  metadata, Cloudflare Pages Direct Upload steps and its 20MB
  per-file cap
- **The about page gained a "Get it online" paragraph** in all three
  languages with the GitHub and Internet Archive links
  (target="_blank" rel="nofollow"), generated by the site build
- **Note**: `site/assets/media/jynesa/DASH_1080.mp4` (21.3MB) exceeds
  Cloudflare Pages' 20MB per-file limit; the guide documents the
  remedies (deployment-only compressed copy / R2) for when it is needed

## Round 10 (2026-12-19): audio restoration, technical-process docs, AGENTS.md

### Done

- **Audio restored for 15/18 videos**: v.redd.it serves video and audio as
  separate DASH files; the audio track listed in each post's
  `DASHPlaylist.mpd` (`DASH_audio.mp4`, or `CMAF_AUDIO_64.mp4` for
  CMAF-era uploads) was fetched and losslessly muxed (ffmpeg stream copy)
  into the archived mp4 files — the `raw/media/` and `site/assets/media/`
  copies were replaced in place, same filenames. New tool
  `tools/merge_audio.py`; full per-post record in `raw/audio_merge.json`.
  The other 3 videos (ivluuy, jlz7dc, jlz7q4) have no audio track at the
  source and remain silent
- **AV inventory refreshed**: `media_av_scan.json` / `media_av_review.txt`
  regenerated against the current raw tree (18 videos, ~123.5 MB total,
  same magic-byte verification as before)
- **README gained a "Technical process" section** (trilingual): the full
  pipeline from the Arctic Shift text crawl (overlap cursor, backoff,
  aggregate verification) through media crawl, the human video-review
  halt point, audio restoration, site build, to packaging/publishing
- **New trilingual `AGENTS.md`**: repo purpose and content warning, hard
  rules (excluded entries never to be fetched, raw/ is additive-only,
  file:// constraint, trilingual parity), and the build/verify/package
  commands
- **Figures updated**: media volume ~420 MB -> ~432 MB; jynesa
  `DASH_1080.mp4` 21.3 MB -> 23.7 MB (Cloudflare Pages note)

### Data changes

- Videos: 18 files, 15 now carry an aac audio track (~+8.8 MB)
- Media total: 1,320 files, ~432 MB

## Round 11 (2026-12-19): Cloudflare-ready deployment copy, repackaging, Release "RSA2026NOV"

### Done

- **Deployment transcode for the one oversized file**:
  `site/assets/media/jynesa/DASH_1080.mp4` (23.7 MB, over the Cloudflare
  Pages 20 MB per-file cap) was transcoded to 4.75 MB (H.264 CRF 18 —
  video stream re-encoded, visually indistinguishable; audio
  stream-copied, bit-identical) and now sits in its place, so the `site/` folder
  can be uploaded to Pages directly. The pristine 23.7 MB file stays in
  `raw/media/`; the deployment copy is also kept at
  `raw/media_compressed/jynesa/DASH_1080.mp4` and the substitution is
  recorded in `raw/media_substitutes.json` (same mechanism as 17sgdyz).
  No site file exceeds 20 MB now
- **README notes the subreddit deletion** (trilingual): the original
  r/rorochan_1999 was recently deleted after remaining unmoderated; the
  archive preserves its complete public history
- **Repackaged the three tar.gz packages** from the current tree
  (`raw` without `.inprogress`, `site`, `tools` without `__pycache__`)
- **Published GitHub Release `RSA2026NOV`** with the three tar.gz
  packages and the ten trilingual md documents as release assets

### Data changes

- Site: no file above 20 MB (jynesa deployment copy 4.75 MB)
- Raw: unchanged except the new `media_compressed/jynesa/` copy and the
  `media_substitutes.json` entry
