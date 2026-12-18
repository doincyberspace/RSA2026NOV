# RSA2026NOV - r/Rorochan_1999 Subreddit Archive (2026 November)

[中文](README_CN.md) | [English](README.md) | [日本語](README_JA.md)

> **Content warning**: this archive is a complete offline backup of r/rorochan_1999,
> the community memorial and discussion subreddit for the Japanese streamer
> Rorochan_1999, who died in 2013. It contains suicide-related discussion and
> memorial content. Please browse with care.
> Out of respect for the deceased, do not redistribute or seek footage of the
> incident itself.

## About the project

r/rorochan_1999 was created in April 2020 as a community memorial and discussion
subreddit. After the subreddit was restricted, this archive preserves its
**complete public history**: from its creation on 2020-04-24 up to **2026-10-26,
the last post before the restriction** ("Something that isn't talked about much
about Rorochan." by u/Benjamin_Sanchez22), with no gaps.

The original subreddit has recently been deleted after remaining
unmoderated; this archive preserves its complete public history.

## Published online

- GitHub repository: <https://github.com/doincyberspace/RSA2026NOV>
- Internet Archive: <https://archive.org/details/RSA2026NOV>
- Web edition (Cloudflare Pages): add the `https://rsa2026nov.pages.dev`
  style domain back to this section once deployed

## Volume

| Item | Count |
| --------------- | -------------------------- |
| Submissions | 1,987 |
| Comments | 14,052 (7,934 top-level) |
| Distinct posters | 909 |
| Submission range | 2020-04-24 … 2026-10-26 |
| Comment range | 2020-04-30 … 2026-10-29 |
| Media files archived locally | 1,320 (~432 MB, including 18 videos) |
| Dead links / unretrievable | 224 (each with its reason recorded) |

## Data sources

- Text: Arctic Shift (arctic-shift.photon-reddit.com) REST API, paginated by
  ascending `created_utc`, no credentials required; row counts verified against
  its own yearly aggregate statistics
- Media: reddit CDN (i.redd.it / v.redd.it / thumbnail servers), fetched under a
  network proxy; during a period of network restrictions some images were
  retrieved through the public image proxy images.weserv.nl

## Technical process

1. **Text crawl** — Arctic Shift REST API (arctic-shift.photon-reddit.com),
   paginated by ascending `created_utc` with an inclusive overlap cursor
   (after = last timestamp of the previous page − 1s) plus ID
   deduplication, which fixes the boundary-row loss of an exclusive
   cursor; 422 timeouts are retried with exponential backoff. Row counts
   are verified against Arctic Shift's own yearly aggregates
   (`raw/stats.json`). No Reddit API and no credentials are used
2. **Media crawl** — every media URL is extracted from the submissions
   JSON (i.redd.it / v.redd.it / galleries / thumbnails / external hosts)
   and downloaded by `tools/download_media.py` into per-post folders.
   During the network-blocking period images went through the public
   image proxy images.weserv.nl; videos were fetched later directly
   (under a network proxy). Every failure is recorded with its status
   and reason in `raw/dead_links.json`; file types are verified by magic
   bytes (`tools/scan_media.py`)
3. **Human video review (mandatory halt point)** — all 50 video entries
   were reviewed by the project owner before any download
   (`video_review_CN.md`, with English and Japanese translations). The 6
   entries flagged as suicide-livestream content were never downloaded,
   1 was given up, 20 were retrieved, 23 were confirmed dead at the
   source; 2 more were later removed for potential copyright issues
   (`raw/removed_media.json`, `raw/video_decisions.json`)
4. **Audio restoration (2026-12-19)** — v.redd.it serves video and audio
   as separate DASH files; the audio track listed in each post's
   `DASHPlaylist.mpd` (`DASH_audio.mp4` / `CMAF_AUDIO_64.mp4`) was
   fetched and losslessly muxed into 15 of the archived mp4 files
   (`tools/merge_audio.py`, recorded in `raw/audio_merge.json`). The
   other 3 videos have no audio track at the source and remain silent
5. **Static site build** — `tools/build_site.py` renders the whole site
   (trilingual UI, `file://`-safe, data inlined as `window.POSTS`);
   `tools/validate_site.py` checks the result (0 errors)
6. **Packaging & publishing** — Windows built-in `tar` per folder
   (raw / site / tools); the md docs ship with the directory; packages
   over 100 MB go through GitHub Releases

## Directory layout

```
rsa2026nov/
├── raw/                          raw data (deliverable)
│   ├── submissions.json          all submissions (original Pushshift-style fields)
│   ├── comments.json             all comments
│   ├── media/                    media files organized per post <post_id>/<file>
│   ├── media_index.json          URL → local path mapping (status and reason)
│   ├── dead_links.json           all failed media items (HTTP status / reason)
│   ├── media_av_scan.json        video/audio inventory (magic-byte verified)
│   ├── media_av_review.txt       human-review worksheet
│   ├── media_compressed/         deployment copies (originals kept in media/)
│   ├── media_substitutes.json    site-side media substitution map
│   ├── removed_media.json        files removed by human review
│   ├── video_decisions.json      human review decisions for videos
│   ├── stats.json                verification statistics
│   ├── crosscheck_pullpush.json  PullPush cross-check record (not executed, see below)
│   ├── subreddit_info.json       subreddit description and rules (verbatim)
│   └── .inprogress/              intermediate crawl files (not part of the deliverable)
├── site/                         browsable static site (deliverable)
│   ├── index.html                listing: search / sort / flair filter / media filter
│   ├── about.html                about this archive
│   ├── post/<id>.html            one page per post (body / media / full comment tree)
│   └── assets/                   styles, trilingual scripts, local media copies
├── tools/                        all scripts (kept with the archive)
├── README.md / README_CN.md / README_JA.md    this README (en) + Chinese and Japanese
├── UPDATE.md / UPDATE_CN.md / UPDATE_JA.md     changelog (en) + Chinese and Japanese
├── video_review.md               video review list (English translation)
├── video_review_CN.md             video review list (Chinese original)
├── video_review_JA.md             video review list (Japanese translation)
```

## How to browse

Extract `r-rorochan_1999_site_202611.tar.gz` and open `index.html` (double-click).
The site is fully static — it can be opened directly over `file://` and works
completely offline:

- **Subreddit info page** (`subreddit.html`): the community description,
  creation date, all ten rules and the moderator, kept verbatim in the original
- **Username links**: clicking any username (posts, comments, listing) opens the
  user's Reddit profile in a new tab
- **Paged / waterfall**: the listing and the comment trees of post pages can
  switch between pagination (25 items per page) and infinite scroll; the
  preference is stored in the browser's localStorage
- **Search**: filter by title / body / author keywords, case-insensitive
- **Sort**: newest / oldest / most upvoted / least upvoted
- **Filters**: multi-select by post flair, plus a "only posts with media" toggle
- **Trilingual UI**: 中文 / English / 日本語 (switch at the top right; stored in
  the browser's localStorage, auto-detected from the browser language on first
  open)
- **Dates**: always absolute (YYYY-MM-DD)
- Removed posts are shown with a struck-through title and a "removed" tag

Media that could not be archived is rendered as a placeholder with the specific
reason (e.g. removed from the source, video format not proxiable, or removed by
human review).

## Handling of sensitive content

- **Original livestream video/audio of the incident is excluded from the
  deliverables by any means**: each video was individually reviewed
  (`video_review_CN.md`, with English and Japanese translations
  `video_review.md` / `video_review_JA.md`). The six entries flagged for removal
  (1vzchqi, iey3u4, ioqdkl, ix4wpm, jnkw33, kvr2s9) were never downloaded, and
  their thumbnails were also removed (`raw/removed_media.json`)
- The 18 archived videos were all judged harmless by human review (memorials,
  song covers, drawing processes, etc.). Another 23 videos were confirmed
  deleted from the source after retrial (dead links), one was given up per
  review decision (source media corrupt), and 2 (v71dzv, or0cpw) were later
  removed with their thumbnails due to potential copyright risk
- **Audio**: 15 of the 18 archived videos carry the original audio track
  (restored on 2026-12-19 by losslessly muxing the separate v.redd.it DASH
  audio stream into the mp4 files, see `raw/audio_merge.json`); the other 3
  (ivluuy, jlz7dc, jlz7q4) are silent because their source uploads have no
  audio track
- All remaining content (including serious discussion of the incident) is
  archived as-is, without additional content moderation

## Known limits

1. `raw/.inprogress/` holds intermediate crawl files that duplicate the final
   JSON; excluded from packaging. Everything else in `raw/` is the final result
2. 224 media items are dead links or excluded (deleted at the source /
   removed by human review / removed for copyright); each is recorded with its
   reason in `raw/dead_links.json`
3. The PullPush field cross-check was not executed: api.pullpush.io was not
   reachable from the crawl network (connection reset). Verification was done
   against Arctic Shift's own aggregate statistics instead (row counts and
   yearly buckets match exactly), see `raw/stats.json`
4. The crawl environment had network-level blocking of reddit-owned domains
   (i.redd.it etc. could not be reached directly); during that period some
   images were fetched through the public image proxy images.weserv.nl. Videos
   were retrieved later under a network proxy (except the excluded entries).
   Earlier failed attempts were re-checked and documented in later rounds

## Reproduction

```powershell
# run under a network proxy (fill in your actual proxy)
$env:HTTP_PROXY="http://proxy:port"; $env:HTTPS_PROXY="http://proxy:port"
py tools\fetch_arctic_shift.py    # stage 1: text crawl
py tools\verify_stats.py          # data verification
py tools\download_media.py        # stage 2: media crawl (honors video_decisions.json)
py tools\scan_media.py            # video/audio scan
py tools\build_site.py            # stage 3: site build
py tools\validate_site.py         # site validation
py tools\prepackage_report.py     # pre-packaging report
# packaging (Windows built-in tar). Every file of the raw / site / tools
# folders goes into its corresponding tar.gz; the md docs are not packaged
tar -czf r-rorochan_1999_raw_202611.tar.gz -C C:\DSED\rsa2026nov ^
    --exclude .inprogress raw
tar -czf r-rorochan_1999_site_202611.tar.gz -C C:\DSED\rsa2026nov site
tar -czf r-rorochan_1999_tools_202611.tar.gz -C C:\DSED\rsa2026nov tools
```

## Manual publishing guide (no command line)

All three platforms work from the browser alone. Have ready in this
directory: the three tar.gz files (raw / site / tools), the md docs, and
the extracted `site/` folder.

### GitHub (<https://github.com/doincyberspace/RSA2026NOV>)

1. Sign in, open the repository page → **Add file** → **Upload files**
   (an empty repo shows "uploading an existing file" directly)
2. Drag in: `README*.md`, `UPDATE*.md`, `video_review*.md`,
   `r-rorochan_1999_tools_202611.tar.gz` (0.1 MB, fine); fill the commit
   message → **Commit changes**
3. **Big packages go through Releases**: repo page → **Releases** →
   **Draft a new release** → pick a tag (e.g. `2026-11`) → drag
   `r-rorochan_1999_raw_202611.tar.gz` (434 MB) and
   `r-rorochan_1999_site_202611.tar.gz` (403 MB) into "Attach
   binaries" → **Publish**. Release assets go up to 2 GB per file
4. Note: **regular git files are capped at 100 MB each**, so never upload
   the large tar.gz through step 2; use Releases only

### Internet Archive (<https://archive.org/details/RSA2026NOV>)

1. Sign in to archive.org, open the item page → **Edit** (right side) →
   **Edit page** (if it does not exist: Create → New item)
2. Fill the metadata: title, description (the intro paragraph works),
   Subject (e.g. `reddit; subreddit; archive; memorial`), Language
   zh/en/ja, License as needed (CC0-BY for data and text, MIT for code)
3. Drag all three tar.gz into the upload area → **Save changes**.
   archive.org has no practical per-file limit; 434 MB is fine
4. Back on the details page confirm "DOWNLOAD OPTIONS" lists the three
   packages; the README links can be pasted into the description

### Cloudflare Pages (publishing the web edition)

1. Sign in at <https://dash.cloudflare.com> → **Workers & Pages** →
   **Create** → **Pages** tab → **Direct Upload**
2. Project name `rsa2026nov` → Create project
3. Drag the **contents** of the `site/` folder (not the folder itself)
   into the upload area → **Deploy**
4. Done: you get a `https://rsa2026nov.pages.dev` style domain; write it
   back into the "Published online" section of this README and the about
   page (the about-page links live in the build script)
5. **Note**: Pages caps a single file at 20 MB. The one oversized file,
   `site/assets/media/jynesa/DASH_1080.mp4`, already has a
   **deployment-only transcode below 20 MB** in its place (the pristine
   23.7 MB file stays in the raw package, same as the 17sgdyz
   substitution mechanism, recorded in `raw/media_substitutes.json`), so
   the `site/` folder can be uploaded to Pages directly. The transcode
   re-encodes the video stream only (H.264 CRF 18 — visually
   indistinguishable from the source); the audio track is bit-identical
   (stream-copied, not re-encoded). Storing big files on R2 is not
   recommended; it breaks offline integrity

## Distribution packages

- `r-rorochan_1999_raw_202611.tar.gz`: **all** files of the `raw/` folder
  (except the intermediate `.inprogress/` directory) — the complete raw data
- `r-rorochan_1999_site_202611.tar.gz`: **all** files of the `site/` folder —
  the browsable static site
- `r-rorochan_1999_tools_202611.tar.gz`: **all** files of the `tools/`
  folder — every crawl / build / verification script
- `README*.md`, `UPDATE*.md`, `video_review*.md` in this directory are the
  documentation and are not inside any tar.gz (they ship with the directory)
