# Adding a project

Choose a topic that describes the main task. The profile and saved repository
views use the same filters, not operating systems. For example, the Gaming view
uses `owner:kettarry topic:gaming`.

| Section | Topic |
| --- | --- |
| Gaming | `gaming` |
| System Monitoring | `hardware-monitoring` |
| Networking | `networking` |
| Audio & Books | `audiobooks` |
| AI & Automation | `ai` |
| Development | `github-actions` |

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

**Actions → Refresh profile** checks daily and can also run manually on `main`.
When something changes, review the comparison linked in the run summary and
open a pull request. Confirm visibility again before merging. The job never
merges or pushes to `main`. With no changes it creates no branch.
