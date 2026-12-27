# One observer's same-URL promotion check

This bundle preserves three actual article fragments and public response observations from one browser session on December 27, 2026 UTC. Run `python3 verify.py` in this directory to validate it offline. Python 3.10+ is sufficient; no packages, credentials, or network requests are used. `verification-results.json` records an actual run. The CSV is a mechanically derived view of `events.json`, with request duration added.

## Observed result

All three navigations ended at `https://index.robotfamous.com/research/robot-famous-spacefast/`, returned HTTP 200, and recorded no redirect. The initial article and the first article fetched after the promotion command completed were identical. The later fetch returned a changed article, a changed `x-spacefast-version`, and the visible text `Update check · Revision B`.

| Observation | UTC completion | Relative completion | Navigation duration | Revision marker |
|---|---|---:|---:|---|
| Before | 2026-12-27T00:21:59.079Z | 521 ms | 162 ms | absent |
| First after command acknowledgment | 2026-12-27T00:22:06.265Z | 7,707 ms | 64 ms | absent |
| Second after command acknowledgment | 2026-12-27T00:22:14.491Z | 15,933 ms | 224 ms | present |

The promotion command began at relative 4,023 ms and its successful process completion was recorded at 7,643 ms: 3,620 ms elapsed. The old article was observed 64 ms after that acknowledgment. The changed article was observed 8,290 ms after acknowledgment. These are observations at one browser, **not measurements of network propagation or an exact deployment activation time**. There was a deliberate eight-second wait before the second navigation. The recording does not identify the first instant at which the new article became available, globally or at this observer.

## How the recording was made

The capture implementation was inspected when preparing this bundle. It used Playwright with Chrome, one fresh browser context, one page, and normal navigation with `waitUntil: 'domcontentloaded'`. A visit recorded its relative start, navigated to the same fixed URL, read response headers and response text, extracted the string between the first literal `<article>` and following `</article>`, checked the revision marker's browser visibility with exact text matching, then recorded the event. The saved `.html` files are those extracted fragments, not full response bodies or screenshots. Files retain the captured bytes.

After a successful baseline check, the recorder deliberately waited 3.5 seconds, recorded promotion start, synchronously invoked the existing project's promotion command, and recorded acknowledgment only when that process exited successfully. A successful process exit is the acknowledgment used here; no server-side activation timestamp was measured. It navigated immediately afterward. When that check did not show the expected version and marker, it waited eight seconds and navigated once more. It waited 4.5 seconds before recording the final `observed` result.

Each `utc` value comes from the observer's wall clock (`new Date().toISOString()`). Each `ms` is rounded elapsed `performance.now()` time from recorder initialization, including browser startup. `start` is the relative time immediately before navigation. `ms - start` includes navigation, response text retrieval, marker visibility checking, and recording overhead; it is not pure network latency. Rounded clocks can differ by a millisecond: use the relative monotonic fields for elapsed durations. The browser-ready event is at 359 ms. Completion timing includes the marker check; wall-clock synchronization with the hosting platform was not established.

## Header and hash semantics

`version` stores the public `x-spacefast-version` response header. `cache` stores `cache-control`; `etag` stores the response ETag verbatim. `age` was requested by the capture code but is absent from the saved events, meaning it was not supplied as a defined captured header value. The cache policy was `public, s-maxage=540, max-age=0, must-revalidate, stale-while-revalidate=60` on every visit. That policy alone does not establish a cache hit, cache miss, cache location, or stale-serving cause. The ETags are weak validators and are not treated as body checksums.

`article_sha256` is SHA-256 over the UTF-8 encoded extracted article string. The verifier independently hashes the saved bytes. Before and first-after hashes match; the second-after hash differs. These hashes cover only the article fragment and are integrity fingerprints, not signatures or proofs of the original capture's authenticity. The verifier also checks event order, same URL, status, redirect flags, marker presence in saved text, version sequence, and exact CSV/event agreement. Its marker check confirms text presence, while the original recording checked visibility in the browser.

## Scope and sanitization

The public bundle includes an allowlisted copy of event fields, the three original article fragments, the CSV, this method, and offline verification code/results. Public version header values, the public page URL, and existing public article links are retained. No credentials, project administration identifiers, local filesystem paths, local browser identifiers, promotion command output, or video recording are included. The capture program itself is excluded because it contains operational project identifiers.

This is one promotion, one observer, one route, and three navigations. No regional coverage, repeated-trial distribution, cache purge timing, live body signature, performance score, or guarantee for other visitors is claimed. Offline verification checks internal consistency; it cannot independently authenticate historical response headers or re-create the historical promotion. Publishing this evidence does not itself authorize another deployment or promotion.
