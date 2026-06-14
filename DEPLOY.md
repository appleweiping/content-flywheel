# Deploy

Two independent things ship here: the **GitHub repo** (the product + skill) and
the **Vercel landing page** (`web/`). Neither needs a long-running local process.

## 1. GitHub (done via gh, already authenticated as appleweiping)

```bash
cd "D:/Company/content-flywheel"
git init
git add -A
git commit -m "feat: content-flywheel v1 — calibrated content review skill"
git branch -M main
gh repo create appleweiping/content-flywheel --public --source=. --remote=origin --push \
  -d "Turn every post into a calibrated experiment: score, blind-predict, retro, evolve."
```

To rename later (GitHub keeps redirects, non-destructive):

```bash
gh repo rename <new-name> --repo appleweiping/content-flywheel
```

## 2. Vercel landing page (static, zero build)

`web/` is a single static `index.html` + `vercel.json`. No framework, no build
step, so Vercel just serves it. It was deployed via the Vercel CLI (already
authenticated as `appleweiping`, team `weiping-yan-s-projects`). To redeploy, or
if you prefer the dashboard, any of:

**Option A — dashboard import (no CLI, recommended):**
1. Go to https://vercel.com/new
2. Import `appleweiping/content-flywheel`
3. Set **Root Directory** to `web`, Framework Preset **Other**, no build command.
4. Deploy. (Optionally alias to `content-flywheel.vercel.app`.)

**Option B — CLI with a token:**
```bash
# get a token at https://vercel.com/account/tokens, then:
cd "D:/Company/content-flywheel/web"
npx vercel deploy --prod --yes --token <VERCEL_TOKEN>
```

**Option C — interactive (will open a login prompt):**
```bash
cd "D:/Company/content-flywheel/web"
npx vercel login      # one-time
npx vercel deploy --prod --yes
```

## 3. Verify (your SOP: confirm HTTP 200)

Live (deployed 2026-06-14, verified HTTP 200): https://content-flywheel-delta.vercel.app

```bash
curl -s -o NUL -w "%{http_code}\n" https://content-flywheel-delta.vercel.app
```

Deployed via CLI as project `content-flywheel` under team `weiping-yan-s-projects`.
Re-deploy after changes with:

```bash
vercel deploy "web" --prod --yes --project content-flywheel --scope weiping-yan-s-projects
```

Reminder: keep Root Directory = `web` (or pass the `web` path), else it serves the Markdown.
