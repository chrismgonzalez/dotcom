# Talks

This directory contains talk materials organized by talk slug.

## Structure

```
talks/
  <talk-slug>/
    index.md          # Talk metadata (title, description)
    abstract.md       # Talk abstract
    blog-post.md      # Full tutorial/blog post
    <other-files>.md  # Additional materials
```

## Adding a New Talk

1. Create a new directory: `talks/my-new-talk/`
2. Add `index.md` with frontmatter:
   ```markdown
   ---
   title: "Talk Title"
   description: "Brief description for the talks index"
   ---
   ```
3. Add content files (abstract.md, blog-post.md, etc.) with frontmatter:

   ```markdown
   ---
   title: "Page Title"
   ---

   Content here...
   ```

4. Run `make build` to generate HTML

## URLs

- Talks index: `/talks/`
- Individual talk: `/talks/<slug>/`
- Talk pages: `/talks/<slug>/<page>.html`

## Publishing

Draft pages can be excluded by adding `draft: true` to the frontmatter:

```markdown
---
title: "Work in Progress"
draft: true
---
```
