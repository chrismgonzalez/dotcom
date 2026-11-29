# chrisdoescloud.com

Personal static site deployed to AWS (S3 + CloudFront via SAM).

## How it works

- `build.py` — Python script that converts Markdown → HTML and writes to `dist/`
- `posts/*.md` — blog posts with YAML frontmatter
- `about/index.md` — about page
- `cv/` — CV page (toggled via `CV_PUBLISHED` flag in `build.py`)
- `src/styles/main.css` — site stylesheet
- `static/` — assets copied verbatim to `dist/`
- `template.yaml` — AWS SAM template (S3 bucket + CloudFront distribution)
- `samconfig.toml` — SAM deploy config
- `.github/workflows/` — CI/CD via GitHub Actions with OIDC auth

## Common tasks

```bash
make build      # run build.py, output goes to dist/
make deploy     # sam build + sam deploy
```

## Adding a post

Scaffold a draft with the `new` command (non-interactive, prints the created path,
exits non-zero if the title is missing or the file already exists):

```bash
make new title="My Post"                    # creates posts/my-post.md
make new title="My Post" slug=custom-slug   # override the slug
.venv/bin/python build.py new "My Post"     # same thing without uv
```

The slug is the title lowercased with non-alphanumerics turned into hyphens. The
scaffold has today's date and `draft: true`, so it is skipped by the build until you
set `draft: false`. An empty `description:` falls back to the auto excerpt.

Or create `posts/<slug>.md` by hand with frontmatter:

```markdown
---
title: My Post
date: 2026-01-01
description: Optional. Overrides the auto-generated excerpt and meta description.
draft: false
---
```

`title` and `date` are required (the build fails without them). Without `description`,
the excerpt is the first 30 words of the first paragraph. Posts are also published
as an RSS feed at `/feed.xml`.

## Stack

Python 3.x · AWS SAM · S3 · CloudFront · GitHub Actions
