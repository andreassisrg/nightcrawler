---
name: deliver
description: "Execute the agreed delivery destination, reconcile external effects and report delivery separately from pending cleanup."
---

# Deliver

Read the run agreement and [delivery contract](../../shared/delivery.md). Reuse the
existing project tools and provider authentication. Prepare missing delivery
facts during Dayshift; do not invent authority or a deployment mechanism.

For an authorized run use the installed plugin's absolute
`tools/nightcrawler.py run <work>` or `resume <work>`. The controller validates,
reviews, corrects and reaches the selected sink. Individual manual delivery remains
available under the same agreement and evidence requirements.

Record actual operations and results before reporting success. A worktree is
temporary unless the user explicitly agreed otherwise. Explain requested versus
attained destination, external conditions and cleanup in a short report.
