# The Fireside Editorial — Handoff Document

> **For Claude:** Read this at the start of every new chat to get current project state. Update it as part of any significant change.

## What this is

A Christmas and winter traditions editorial magazine site. Q4-aligned content, monetized through stacked revenue streams (affiliate marketing → digital products → newsletter → display ads). Long-term goal: passive income, 1–2+ year horizon. Built in Blazor Web App (.NET 10) + SQLite/EF Core.

**Live URL:** https://firesideeditorial.azurewebsites.net (recreated 2026-12-06 on the free tier)
**Repo:** https://github.com/ct302/FiresideEditorial (public, `master` branch)
**Local path:** `C:\Users\heads\source\repos\FiresideEditorial`

## Current phase

**Recovery (2026-12-06).** Claude now acts as senior web manager / owner of the site (CT's standing assignment).

Audit found: the Azure app hostname no longer resolves (NXDOMAIN); every deploy since 2026-05-10 failed with "Site Disabled (403)", so the app was disabled and then apparently removed. Unconfirmed in Azure because the local `az` login expired — CT must run `az login` interactively. Meanwhile the article bot kept committing daily into a dead site and had produced 203 cards, mostly near-duplicates (40 mulled-wine, 33 Yule-log pieces) plus 2 junk `...` cards.

Recovery phase 1 (done, see Changelog): bot paused, generator fixed, library curated to 28 articles, affiliate tag made configurable, published admin password removed. Hosting restored 2026-12-06: the old "Azure subscription 1" no longer exists (SubscriptionNotFound); the site was recreated on F1 Free in the **DreamSpark** subscription (spending limit on). Bot re-enabled; end-to-end test run published, deployed and served a new article.

**Next:** CT signs up for Amazon Associates → set `Affiliate__AmazonTag`; CT sets `Admin__Password` app setting; fact-check the 28 kept articles; real 404 status for unknown slugs; bump vulnerable SQLitePCLRaw; SEO meta/OG.

Previously — Phase 6 (Deploy) ~95%: site was live on Azure F1 Free tier. Custom domain purchase deferred until CT is ready to upgrade to B1 Basic (~$13/mo) — F1 supports custom domain binding but **not** free managed SSL, so HTTPS on a custom domain requires the upgrade. Phase 7 (SEO/perf/a11y) and remaining revenue features (email drips, Advent countdown) still ahead.

## What's deployed and working on Azure

- Homepage with hero, snowflakes, navigation
- Journal index + all 20 articles (read from `.md` files via JsonContentService)
- Gift Guides (`/gift-guides/{slug}`), Recipes (`/recipes/{slug}` with JSON-LD + print), Shop (`/shop`)
- Search overlay (greps `.md` files at request time)
- Newsletter signup (Buttondown HTTP call)
- Affiliate components: `TopPicksBlock`, `ComparisonTable`
- Daily AI article generation pipeline (GitHub Actions, 3 AM EST)

## What's broken on Azure (works locally)

- **Admin panel CRUD** — depends on SQLite. Use local Visual Studio dev for content edits, then commit/push to deploy.
- **Tradition submissions** — currently `Console.WriteLine` instead of DB write.
- **Search performance** — greps files instead of indexed DB query. Fine at 20 articles, will need attention at 100+.

**Why:** Azure F1 Free Windows tier crashes the CLR worker when SQLitePCLRaw tries to load `e_sqlite3.dll` (32-bit native init bug). `Program.cs` wraps `EnsureCreatedAsync` in try/catch and registers `JsonContentService` instead of `EfContentService` so the request path never touches SQLite. Revert that one-line registration when on B1+.

## Architecture quick reference

**Stack:** Blazor Web App (.NET 10), SQLite + EF Core, Markdig for MD→HTML.

**Content data model:**
- `wwwroot/data/content.json` — card metadata only (title, slug, image, category, affiliate URL). No article body.
- `wwwroot/data/articles/{slug}.md` — individual article body. Markdig converts MD→HTML at runtime.
- To swap article content: edit the `.md` file. To swap title/image: edit `content.json`.
- `gift-guides.json`, `recipes.json`, `products.json` — separate data files for those sections.

**Services:**
- `IContentService` → `JsonContentService` (Azure) or `EfContentService` (local). Both implement `GetCardsAsync`, `GetCardBySlugAsync`, `SearchAsync`, `SubmitTraditionAsync`.
- `IGiftGuideService`, `IRecipeService`, `IShopService` — JSON-backed singletons.
- `INewsletterService` → `ButtondownNewsletterService` (HTTP).
- `AdminAuthService` — cookie auth, 8-hour sessions, `/admin` route. **No default password** (the old one was public in this repo); set `Admin:Password` via user-secrets locally or Azure app setting `Admin__Password`. Unset = admin login disabled.
- `AffiliateLinks` — content files keep the placeholder `YOUR-TAG-20`; the JSON services swap in `Affiliate:AmazonTag` (Azure app setting `Affiliate__AmazonTag`) at load. `EfContentService` does not apply it yet — wire it in before swapping back to EF.

**Design tokens:** Primary `#002f19` (forest green), Secondary `#b51a1b` (Christmas red), Background `#fff8ef` (warm cream). Noto Serif headlines, Plus Jakarta Sans body. Form focus rings use secondary (red). Footer tree icon uses sage `#7ab590`.

**Design source of truth:** `C:\Users\heads\OneDrive\Desktop\the_fireside_editorial_gallery_updated\code.html` (NOT the PNG). Stitch project ID `3833952611689320369`.

## AI article pipeline

- **Trigger:** GitHub Actions cron, daily at 8 AM UTC (3 AM EST).
- **Models:** `stepfun/step-3.5-flash:free` (text), `google/gemini-2.5-flash-image` (Nano Banana, image).
- **Script:** `scripts/generate_article.py`. Picks unused topic from `TOPIC_POOLS`, generates article + metadata as JSON, writes `.md` + appends to `content.json`, generates image PNG, commits as "Fireside Bot".
- **Image fallback (hardened):** If image generation returns empty, retries once after 5s; if still fails, `get_fallback_image()` reuses a random existing PNG from `wwwroot/images/articles/` instead of an external URL. Logs `IMAGE FALLBACK USED:` line on failure.
- **Non-JSON 200 guard (Jun 8 fix):** `call_openrouter` previously only caught `HTTPError`. OpenRouter can return HTTP 200 with a malformed/empty/HTML body (seen after a 429+retry), which crashed `json.loads` with `JSONDecodeError` and killed the run before the fallback chain could try the next model. Now the `json.loads` is wrapped: a non-JSON 200 is logged and treated as a model failure, falling through to the next model. (Run #77, 2026-06-08.)
- **DbSeeder:** Incremental slug-based sync (NOT empty-only guard) — runs on local startup to keep DB in sync with `content.json`.
- **Status (2026-12-06):** 28 articles (9 hand-written launch + 19 AI, one per topic). Workflow **disabled** pending hosting; re-enable with `gh workflow enable generate-article.yml`.
- **Topics:** `scripts/topics.py` — seasonal windows (christmas Oct 1–Dec 20, winter Nov–Feb, newyear Dec 26–Jan 31). A topic is used if a card stores it in `"topic"` or any of its `keys` appears in a card title/slug. Pool exhausted → script exits cleanly without writing (expected Mar–Sep; this is a Q4 site). Top up the pool, never let the model freewheel.
- **Validation:** `validate_article()` rejects short (<350 words), truncated, placeholder or `...` output; the run fails visibly instead of publishing junk.
- **Schedule:** Mon/Wed/Fri 08:00 UTC. After pushing, the job runs `gh workflow run deploy.yml` — pushes made with `GITHUB_TOKEN` never trigger the deploy's push trigger (that's why bot articles never deployed even when Azure was up).
- **Prompt guardrail:** no invented prices, stats, specs, brand claims or uncertain dates.

## Azure resources

- **Resource group:** `fireside-rg`
- **App Service Plan:** `fireside-plan` — F1 Free, **Windows**, **East US** (F1 quota is 0 in Central US on this subscription; resource group itself is Central US)
- **Web App:** `firesideeditorial`
- **Subscription:** `DreamSpark` (`86c5d397-…`, spending limit On). Old `Azure subscription 1` is gone.
- **Settings on the web app:** HTTPS only, web sockets on, 32-bit worker. F1 has no Always On (≈30s cold start after idle) and a daily CPU quota (site pauses until reset if exceeded).
- **Login gotcha:** creating/updating resources requires MFA; if `az` returns AADSTS50076, run `az login --tenant fd803aa9-2ee0-43e2-a6f4-6af13f375d3a --use-device-code` with the `--claims-challenge` value from the error.
- **Deploy workflow:** `.github/workflows/deploy.yml` — self-contained `win-x86` publish (F1 = 32-bit only) → `azure/webapps-deploy@v3`
- **GitHub secrets set:** `AZURE_WEBAPP_PUBLISH_PROFILE`, `OPENROUTER_API_KEY`

## Active placeholders (need replacing before launch)

- `YOUR-TAG-20` — Amazon Associates tracking tag. Now one config value (`Affiliate__AmazonTag`); content files keep the placeholder on purpose
- `YOUR-PRODUCT-ID` — Gumroad product ID, in shop integration
- Buttondown API key — newsletter sends won't actually go through until set

All three are blocked on the same thing: domain purchase → account signups → real credentials.

## Next steps (when CT is ready to launch publicly)

1. **Upgrade `fireside-plan` from F1 to B1 Basic** (~$13/mo) — required for free managed SSL on a custom domain. Run: `az appservice plan update --resource-group fireside-rg --name fireside-plan --sku B1`
2. **Revert one line in `Program.cs`:** change `IContentService` registration back from `JsonContentService` → `EfContentService`. Admin panel + DB-backed search work again.
3. **Buy `firesideeditorial.com`** on Spaceship (~$8.88 first year, ~$11/yr renewal).
4. **Bind custom domain in Azure:** add hostname → CNAME + TXT verification → create managed cert (B1+ only) → bind SSL.
5. **Sign up for Amazon Associates** using the live domain → replace `YOUR-TAG-20` throughout `content.json`.
6. **Sign up for Gumroad** → create first digital product → replace `YOUR-PRODUCT-ID`.
7. **Set Buttondown API key** as appsettings/env var → newsletter goes live.
8. **Phase 7:** SEO meta + OG tags per page, JSON-LD, image optimization (WebP + lazy load), Lighthouse 90+, ARIA audit.
9. **Remaining revenue features:** email drip sequences (Buttondown), Advent Countdown interactive component.

## Hard-won gotchas (don't relearn these)

**Azure F1 Free tier:**
1. Windows F1 = 32-bit only. Publish self-contained as `win-x86`, not `win-x64`, or get HTTP 500.32 ANCM dll load error.
2. SCM basic publishing credentials policy is OFF by default. Fresh publish profiles get rejected as "invalid" until you run: `az resource update --resource-type basicPublishingCredentialsPolicies --set properties.allow=true` for both `scm` and `ftp` children of the web app.
3. SQLite native init crashes the CLR worker on F1+win-x86 (`SQLitePCL.Batteries_V2.Init` fails inside `e_sqlite3.dll`). Fall back to JSON/files or upgrade to B1.
4. Custom domain binding **does** work on F1 (Microsoft's older docs are wrong). But free managed SSL certificates do **not** — that requires B1+. Verified via `az webapp config ssl create`.
5. Linux F1 hits quota limits on new accounts. Stick with Windows.

**Local dev workflow:**
- CT runs project from Visual Studio, NOT `dotnet run` from CLI.
- Use `dotnet build` for verification only. Skip the build entirely if VS has the project open (go straight to git commit + push — the GitHub Actions deploy does its own publish).
- If CLI build fails with file lock errors: `taskkill /f /im FiresideEditorial.exe` + 3-second sleep first.

**Cmd quoting:** Spaces in `git commit -m "..."` messages get split into pathspec args by cmd. Use single-word commit messages (`UseJsonContentServiceOnAzure`) or run from PowerShell/git bash.

**`desktop-commander` patterns:** `edit_block` requires exact whitespace match — read target section first before editing. After Azure CLI install via winget, refresh PATH in same session: `$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")`.

## Monetization reality check

- Amazon Associates commissions are low (1–4%; a $30 product ≈ $0.90). Real money comes from stacking: digital products (100% margin) + affiliates + newsletter + eventual display ads.
- Q4 alignment is a strategic asset — the entire content library is relevant exactly when holiday purchase intent peaks.
- Mediavine qualification = 50k sessions/month, then ~$900–1,500/mo at that scale.
- Higher-margin affiliate opportunities (Etsy, direct brand partnerships) supplement Amazon's low rates.
- Family member's existing Amazon affiliate sales groups = early traffic channel for the 3-qualifying-sale Amazon Associates requirement.

## Working principles

- CT reviews structured plans and gives explicit greenlight before execution.
- CT is hands-off on development — Claude makes architectural decisions independently. CT intervenes on visual/UI issues.
- Minimal diffs only. Change only requested lines. Never rewrite what wasn't asked.
- Always `git commit` + `git push` after significant feature work. Use descriptive commit messages with phase/feature labels (subject to cmd quoting workaround above).
- Update this `HANDOFF.md` as part of any significant change so future sessions stay current.

---

## Changelog

- **2026-12-06 — Hosting restored + nav fix.** Recreated site on F1 (DreamSpark, East US), new publish profile in GitHub secret, bot re-enabled and verified end to end ("Gingerbread Houses…" article live). Nav bar: desktop links now appear from 1280px (hamburger below) in normal flow, absolutely centered only from 1536px, `whitespace-nowrap` on links — fixes links overlapping the logo between 1024 and ~1340px.
- **2026-12-06 — Recovery phase 1 (Claude as owner).** Paused article workflow. Generator: topic pool moved to `scripts/topics.py` with seasonal windows + coverage detection (old slug check never matched AI titles → 40 mulled-wine repeats), output validation, factual guardrails in prompt, `topic` stored on cards, Mon/Wed/Fri schedule, explicit deploy dispatch. Library curated 203 → 28 (one best article per topic + 9 launch articles; removed 175 cards, 174 .md files, 173 images; dry-run plan kept outside repo). Fixed cassia "true cinnamon" error in the mulled-wine article. `JsonContentService` now sorts newest-first (homepage had been stuck on January articles). Amazon tag via config. Article CTA: replaced inaccurate "hand-selected by the editors" with the Amazon Associates disclosure. Removed published admin password.
- **2026-06-08** — Fixed AI pipeline crash (non-JSON 200 from OpenRouter, run #77).

**Last updated:** 2026-12-06 — Site live again on F1; nav overlap fixed. Waiting on CT for Amazon tag + admin password.
