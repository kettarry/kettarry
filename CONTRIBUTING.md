# Adding a project

Choose a topic that describes the main task. The profile and saved repository
views use the same filters, not operating systems. For example, the Gaming view
uses `owner:kettarry topic:gaming`.

Choose the `topic` for your section in [categories.json](categories.json).
The profile and repository setup script use this file. To add a section, add a
unique topic and English title in display order, then create the corresponding
[repository view](https://github.com/repos) with `owner:kettarry topic:<topic>`.
A new topic should describe the project, not the environment it runs in.

Use one category by default. A project with two category topics appears in both
sections. Use `github-actions` for projects about workflows and repository
setup, not just because an app runs CI. If no category fits, add a matching
view and section before publishing. Without a category the generator warns and
skips the project.

For search, check the terms people use on similar projects. Pick specific
features, the audience, ecosystem, supported platforms and relevant tools.
For example, a campaign overlay can use `gaming`, `path-of-exile-2`, `poe2`,
`overlay`, `campaign-guide` and `windows`. Avoid unrelated trending terms.
Keep existing accurate topics. Check the saved view after updating the tags.

## Updating the English profile

Run `make refresh` with Python 3.10+ and an authenticated GitHub CLI, then
`make ci`. The generator updates `projects.json` and `README.md` from public,
non-archived repositories, excluding the profile itself. Forks and templates
are labeled. To feature a project, add its text to `FEATURED` in `catalog.py`
and its thumbnail to `docs/media/<repository>.svg`.

**Actions → Refresh profile** runs every six hours at 02:07, 08:07, 14:07 and
20:07 UTC. You can also run it manually from `main`. GitHub may delay scheduled
runs. The read-only job builds and tests
the two catalog files. If nothing changed, the write job stays skipped.

For changes, a fresh checkout rebuilds the public catalog. The job publishes a
review branch only when the complete Git tree matches the tested one and `main`
has not moved. Only `README.md` and `projects.json` can change. A different
result waits for a new run. No personal token or access to private projects is
needed. Pull requests do not trigger this workflow.

Open the comparison in the run summary to create a pull request. Confirm the
projects are still public before merging. The job cannot merge the PR and does
not push to `main`.
