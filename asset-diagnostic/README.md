# Missing asset diagnostic

A small local Playwright tool for CSS and image failures. Includes five runnable HTTP fixtures: relative paths under a subfolder, root paths under a subfolder, case-insensitive emulation, a case-sensitive server, and an HTML fallback. The fixture server runs in memory and closes after the run.

Requirements: Node.js, an existing `playwright-core` installation and Google Chrome. Dependencies and browser binaries are not included. No installation or download is performed by the tool.

From this folder with Node.js and Chrome installed, run the following commands. Skip the first command if playwright-core is already installed.

```sh
npm install --no-save --ignore-scripts playwright-core
node diagnose.cjs --self-test my-results.json
```

The browser uses `channel: 'chrome'`. Exit code 0 means every fixture matched the expected status, MIME type, paths, background and image rendering. Exit code 1 means a mismatch or execution error. `sample-output.json` is a real successful run; it omits origins, ports, timestamps and machine paths. Browser failure messages can differ between versions.

## Check your own local site

Start your existing local server, then supply its exact page URL, including any subfolder:

```sh
node diagnose.cjs --url http://127.0.0.1:3000/preview/ local-results.json
```

Only localhost, 127.0.0.1 and ::1 URLs without credentials are accepted. Requests to another origin are blocked, including third-party assets and another localhost port. This keeps the diagnostic local but can itself cause missing assets on sites that depend on other origins. Use a trusted local site; its scripts execute in Chrome. This is a single-page observation, not a crawler or security test.

Read `asset_requests` for HTTP status and Content-Type, `images` for successful image decoding, and `stylesheets` for readable nonempty CSS rules. `visible.background` records the actual body background. For your own site, the tool reports observations without assigning a pass/fail verdict: a transparent body can be intentional, unreadable CSS rules can have several causes, and loaded CSS does not prove the intended visual design. It does not capture screenshots, exercise interactions, scroll to trigger lazy loading or verify every CSS background image. A page that cannot reach network idle within 20 seconds exits with an error.

A 200 response with `text/html` for a CSS or image URL can indicate a fallback document. Compare all three: status, MIME type and rendering. The controlled fixtures reproduce the observations in the missing-assets section of the report; they do not establish any hosting provider's defaults or behavior.

Output paths can reveal site route names. Inspect your own results before sharing.
