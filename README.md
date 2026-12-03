<!-- ryze-readme-header-v7 -->

<p align="center">
  <a href="https://www.get-ryze.ai/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=ryze-display-asset-preflight&amp;utm_content=readme_logo">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/ryze-wordmark-dark.png">
      <img alt="Ryze AI" src="assets/ryze-wordmark-light.png" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Ryze Display Asset Preflight</h1>

<p align="center">Check local PNGs against Google Ads requirements for landscape images in responsive display ads. Get a clear result for each file before upload.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-ryze-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://www.get-ryze.ai/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=ryze-display-asset-preflight&amp;utm_content=readme_badge"><img alt="Ryze AI" src="https://img.shields.io/badge/Ryze_AI-FF6B35"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-and-ryze.gif" width="1280" height="640" alt="Ryze Display Asset Preflight workflow comparison"></p>

| Capability | Without [Ryze](https://www.get-ryze.ai/) | With [Ryze](https://www.get-ryze.ai/) |
| --- | :---: | :---: |
| Validate local PNG structure and required chunks | ✅ | ✅ |
| Check landscape dimensions, aspect ratio, and byte limit | ✅ | ✅ |
| Get a reason and status for each asset in a JSON report | ✅ | ✅ |
| Read the current campaign context and asset associations from the connected ad account | ❌ | ✅ |
| Check recent performance of the creative being considered for replacement | ❌ | ✅ |
| Review recent campaign delivery by placement before choosing the next creative test | ❌ | ✅ |

The tool checks local PNG ads against your Google Ads format profile without Ryze. [Connect Ryze](https://help.get-ryze.ai/claude/connect) to save time checking the associated campaign in a connected account.

## Quick start

Run the command from the repository root with Python 3.10 or later. The four sample PNGs are synthetic. You need no extra packages, credentials, or network access.

~~~sh
python -B preflight.py examples/landscape.png examples/square.png examples/oversize.png examples/broken.png
~~~

| Asset ID | Status | Observation |
| --- | --- | --- |
| examples/landscape.png | PASS | PNG, 1200 × 628 |
| examples/square.png | ASPECT | PNG, 800 × 800 |
| examples/oversize.png | BYTES | PNG, 2000 × 1047, exceeds the byte limit |
| examples/broken.png | UNKNOWN | Truncated header |

The JSON report lists the profile ID and review date. For each file, it shows the format, dimensions, aspect ratio, size in bytes, and reason for the result. Exit 0 means every input passed. Exit 1 means at least one asset needs attention. Exit 2 means the command was used incorrectly.

## Profile

This profile was reviewed on December 2, 2026. Google documents a minimum of 600 × 314 pixels and recommends 1200 × 628. The target aspect ratio is 1.91:1 with a ±1% tolerance, and the file size limit is 5120 KB. The CLI treats that limit as 5,242,880 bytes and checks the aspect ratio using integer arithmetic. [Google Ads Help](https://support.google.com/google-ads/answer/7005917?hl=en) · [Google Ads API field reference](https://developers.google.com/google-ads/api/fields/v25/ad#ad.responsive_display_ad.marketing_images)

The CLI checks PNG headers, chunk structure and checksums, required palettes, consecutive image-data chunks, dimensions, ratio, and size. It does not decode pixels or fully validate optional chunks or animations. It does not check JPEGs, GIFs, creative policy, or other placements, and it does not upload files or confirm approval. [W3C PNG specification, critical chunks](https://www.w3.org/TR/png-3/#11critical-chunks)

~~~sh
python -B preflight.py --version
python -B -m unittest -q
~~~

## Related [Ryze](https://www.get-ryze.ai/) repositories

- [Ryze AI - Google Ads Claude Skills for Audits, Search Terms, Smart Bidding, Performance Max, and Budget Pacing](https://github.com/Ryze-AI-Adgent/ryze-ai-agent-google-ads-skills): Google Ads Claude skills by [Ryze AI](https://www.get-ryze.ai/) for account audits, search terms, Smart Bidding, and Performance Max.
- [Ryze AI - Conversion Tracking Claude Skills for Google Ads, Meta Ads, and GA4](https://github.com/Ryze-AI-Adgent/ryze-ai-agent-conversion-tracking-skills): Claude skills to audit conversion counts, reconcile order IDs and gate checkout tracking changes from exports.
- [Ryze AI - Google Ads + Meta Ads + GA4 - MCP Server](https://github.com/Ryze-AI-Adgent/ryze-google-ads-meta-ads-ga4-mcp-client-guides): Setup guides, example prompts, and a tool reference for using Google Ads, Meta Ads, and GA4 through the hosted [Ryze AI](https://www.get-ryze.ai/) MCP connector.

## License

[MIT](LICENSE)

See [NOTICE](NOTICE) for attribution.

---

<p align="center"><a href="https://www.get-ryze.ai/">Ryze AI</a> · <a href="https://help.get-ryze.ai/">Help Center</a></p>
