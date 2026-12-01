# Watchdog deployment trigger

This small project note is committed to the `main` branch to trigger the connected Cloudflare Workers Builds pipeline for `velvet-watchdog`.

The Worker entry point is `src/index.js` and the Wrangler configuration is `wrangler.jsonc` in this directory.

Deployment is not considered verified until the production `/health` endpoint returns the expected JSON response.
