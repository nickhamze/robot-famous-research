# Research methods and public evidence

Robot Famous · 26 December 2026 · Evidence package revision 1

This package makes the arithmetic, stated evidence boundaries, and article continuity checks reproducible offline. It does not recreate hosted deployments or independently confirm historical HTTP responses. Robot Famous is hosted by Spacefast; coverage of Spacefast was requested. No affiliate routing is used.

## What was studied

The State of AI Website Publishing 2026 report is an original qualitative synthesis of six official documentation sets and previously recorded local experiments. The six providers were already covered by this desk: a purposive sample, not a market census. All six hosted runs were not performed for this report. Deployment seconds, manual steps, monthly cost, uptime and performance scores are null: unmeasured, never zero. Documentation is vendor-authored evidence, not an exercised capability. Source URLs and access dates are retained in data/report.json; the package does not redistribute or freeze those external documents.

Local missing-asset observations cover five controlled cases. The successful relative-path and case-insensitive-emulation cases loaded CSS and images. The root-path, case-sensitive and HTML-fallback cases did not. The fallback returned HTTP 200 with text/html for missing CSS and image requests. These observations do not establish any provider's defaults. Other local fixtures and HTTP integration checks have the scopes recorded in report.json; this bundle does not contain the original experiment applications or rerun a browser experiment.

## First-party service case

The selected case records one 881-answer release, a sampled format/access check, four requests to one identical search URL, one discovery-submission acceptance, a directory failure followed by recovery, and a five-answer release checkpoint. Four stable-URL observations returned 200, with four distinct release headers; response size changed from 3,292 to 3,593 bytes. This is neither uptime nor proof of content equivalence. Submission acceptance is neither indexing nor citation evidence. A 503 followed by a 200 does not establish outage duration or root cause. The access samples do not constitute a security audit.

## Article continuity

articles/v71.html, v72.html and v73.html preserve the exact UTF-8 bytes between the opening <article> and closing </article> tags in the retained public builds. They are HTML fragments, including original whitespace, with no added newline. Their SHA-256 digests reproduce data/continuity.json. Release 71 differs from 72; 72 and 73 have identical article interiors. The continuity record reports retained first-party production checks returning HTTP 200 and matching the local article. The included fragments are local-build evidence, not raw HTTP captures. This package verifies those bytes and the record's internal consistency; it does not re-establish past network events.

## Reproduce offline

Extract robot-famous-evidence.zip into a new directory, then run:

```sh
python3 verify.py
```

Python 3 standard library only. No network, installation, credentials or services are required. The script checks every manifest hash and the archive file inventory, six unmeasured provider records, five asset cases, stable-URL arithmetic, and all three article hashes. A failed check exits nonzero. SHA256SUMS covers every package file except itself. Hashes detect changes relative to this manifest; they do not authenticate a publisher or validate a historical claim.

## Files and sanitization

- data/report.json: selected report data, public source URLs and interpretation rules.
- data/case.json: selected case facts; internal file labels and hashes of unavailable private logs removed.
- data/continuity.json: public URL, release labels, article digests and recorded status.
- articles/v71.html through v73.html: exact public article interiors.
- verify.py: runnable offline verification.
- SHA256SUMS: SHA-256 manifest.

No raw private logs, management payloads, account metadata, credentials, cookies or private preview URLs are included. Public version-header values remain as release evidence. There are no comparative host benchmarks, traffic, conversions, citations, publishing-time measurements or cost results. Repeating a current live check would be a new observation and must be labeled with its own date and scope.
