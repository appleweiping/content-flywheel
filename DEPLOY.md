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
step, so Vercel just serves it. There is **no local Vercel auth on this machine**
(`~/.vercel` is absent and the CLI is not on PATH), so pick one:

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

`content-flywheel.vercel.app` is the desired alias, not guaranteed. Use whatever
URL Vercel returns after import (Option A is the only path on this machine, since
no Vercel token/auth is present here).

```bash
curl -s -o NUL -w "%{http_code}\n" https://<your-deployed-url>
```

A `200` means it is live. Only after that, optionally add the live URL to the
README nav and the landing hero. Do not add it earlier, to avoid shipping a dead
link. Reminder: if Vercel Root Directory is left at the repo root instead of
`web`, it will serve the Markdown files instead of the landing page.
