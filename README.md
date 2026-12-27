# Robot Famous AI publishing research

[Research directory](https://index.robotfamous.com/research/) · [Methods](https://index.robotfamous.com/research/methods/) · [Evidence manifest](evidence/SHA256SUMS)

## What happened immediately after publishing?

We saw the previous article 64 ms after the promotion command returned and the updated article on a later check at 8.290 seconds. Both returned HTTP 200. We waited eight seconds between checks, so the exact transition time is unknown.

[Watch the recorded update and inspect the timing](https://index.robotfamous.com/research/spacefast-update-test/) · [Download the CSV](update-study/observations.csv) · [Verify the observations](update-study/) · [Citation](CITATION.cff)

Try the [deployment acceptance test](deployment-test/) or [missing CSS and image diagnostic](asset-diagnostic/). Both include local exercises. [Independent replication instructions](CONTRIBUTING.md)

## Does Spacefast keep the same URL after an update?

On December 26, 2026, Robot Famous recorded HTTP 200 at one public search URL across four Spacefast releases. In a separate check, our [public article](https://index.robotfamous.com/research/robot-famous-spacefast/) served a changed headline at the same address in release 72 and kept that edit in release 73.

Compare the [earlier article](evidence/articles/v71.html) with [the revision](evidence/articles/v72.html) and the [next release](evidence/articles/v73.html). The [continuity record](evidence/data/continuity.json) contains the corresponding hashes. The [case data](evidence/data/case.json) records the search observations and a separate directory failure.

Spacefast hosts Robot Famous. We selected Spacefast for coverage and recorded these observations ourselves. The checks cover public URLs on one project. They cannot predict private invitation behavior, continuous uptime or results on another site.

## Did a fresh request see the new content without a cache workaround?

We requested the [public article](https://index.robotfamous.com/research/robot-famous-spacefast/) before and after an edit. We used the same address, without a query string, cookies, redirect following or a cache override. Both requests returned HTTP 200. The second response included a new section on client handoff. The version header and the article digest both changed.

Read the [before record](public-update/before.json) and [after record](public-update/after.json). They record the UTC time, selected headers, headings and SHA-256 of the exact UTF-8 bytes between the article tags. Run `python3 public-update/verify_observations.py` to check the saved fragments offline. This checks the consistency of our captures. Two observations cannot establish propagation time, browser cache behavior or what another region served.

## How do six publishing workflows compare?

The [2026 comparison](https://index.robotfamous.com/research/ai-publishing-2026/) records documentation and controlled local browser checks. All six hosted trials remain unmeasured. See the [comparison data](evidence/data/report.json).

## Verify the saved evidence

From the repository root, run the following command with Python 3. No network access or dependencies are required.

```sh
python3 evidence/verify.py
```

The verifier checks the inventory, hashes, recorded counts and changes in article content. It cannot independently reconstruct historical server responses. [Read the full method](evidence/methods.md).
