# Same-URL deployment acceptance runner

Python 3.10+, standard library only. Run from this directory. No installation or credentials needed.

```sh
python3 acceptance.py self-test
```

This starts an ephemeral loopback server, serves both local revisions at the same URL, and tests missing text, wrong status, redirects, changed URL, unchanged bytes, identical markers, invalid live URLs, and empty expectations. It makes no public requests. The committed `self-test-results.json` records an actual passing run.

## Manual Spacefast check

Use an existing disposable Spacefast project you are authorized to replace. These steps replace its content. Follow any project review/publication gates first. This runner does not deploy anything.

1. Open that existing project in Spacefast. Record its public canonical HTTPS URL, including the exact path and trailing slash. Use the final URL directly: redirects fail.
2. Replace the project's page source with the full contents of `fixtures/revision-1/index.html`, using its existing source editor or normal update workflow. Save and publish the update **to that existing project**. Do not create a second project or change its domain. Confirm its page shows `REVISION-ONE-79`.
3. Capture the first revision. Substitute the actual public URL in both commands below; the example hostname is a placeholder.

```sh
python3 acceptance.py before \
  --url https://your-existing-project.example/ \
  --expect REVISION-ONE-79 --out before.json
```

4. In the **same existing project**, replace the page source with the full contents of `fixtures/revision-2/index.html`. Save and publish the replacement. Wait for the publication receipt and confirm the same public URL shows `REVISION-TWO-79`.
5. Capture and compare the second revision:

```sh
python3 acceptance.py after \
  --url https://your-existing-project.example/ \
  --expect REVISION-TWO-79 --baseline before.json --out after.json
```

If the project's UI does not expose source replacement, use its supported existing-project update process to serve the fixture as the root page. Do not improvise a new project. Retain publication receipts alongside both JSON reports. Restore the project through its normal workflow when the experiment is finished, if required by its owner.

## What PASS establishes

The response has the requested status (default `200`), contains the exact supplied text, and has not redirected. The after check uses the exact baseline URL, a distinct expected marker, a later timestamp, and different response bytes. Evidence includes UTC request times, byte count, SHA-256 of the received body, tool version, and an allowlist of version/cache headers plus changes. Headers absent from the response remain absent; no cache hit/miss or platform revision is inferred. SHA-256 is a content fingerprint, not an authenticity claim.

Exit `0` means PASS; exit `1` means a failed check or input/file error. Failures do not write successful evidence. Reports cannot overwrite an existing file. Re-run with a fresh output filename when investigating stale content. Optional `--status 200` and `--timeout 20` are explicit controls.

The CLI accepts only public HTTPS URLs on port 443, rejects credentials/query strings/fragments and private DNS results, disables environment proxies, sends no cookies or authorization, and records no raw response body or unrestricted headers. Supply only public, nonsecret revision markers and URLs; expected text and URL are retained in evidence. This is a single unauthenticated observation per command, not a global CDN purge test, performance review, or proof of every visitor's view. DNS validation is a guardrail, not a security isolation boundary against DNS rebinding. Run only against trusted public project hostnames.

Local fixture previews can be served with `python3 -m http.server 8080 --directory fixtures/revision-1`; this is for visual inspection only. Live CLI commands deliberately reject HTTP and loopback addresses.
