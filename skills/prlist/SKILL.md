---
name: prlist
description: List my open GitHub PRs or GitLab MRs across projects on the host selected by the current repository or workspace. Also supports a requested organization or group.
metadata:
  version: "1.1.0"
---

# List my open pull requests

## Select the scope

An explicit host, organization or group in the request takes precedence.
Otherwise use the working directory from which the user invoked the skill:

- In a Git checkout, inspect `git remote get-url origin` from that directory.
  Git resolves the checkout even inside a subdirectory or linked worktree.
  Read the hostname from the HTTPS, SSH or SCP-style URL. If origin is a
  local mirror, follow its origin to the network host, stopping on cycles.
  If origin is absent, inspect the configured remotes for a unique host.
- In a workspace above several checkouts, use the project context and the
  origins of immediate child checkouts. Use the host associated with the
  workspace when the workspace context and those remotes agree. A sibling
  checkout for another service can coexist in the same workspace. Inside
  that checkout, its own remote wins.
- Identify self-hosted GitLab or GitHub Enterprise from the configured CLI
  hosts. Resolve SSH aliases to their actual hostname when needed. If the
  context still points to multiple plausible hosts, ask which host to use.
  If the provider is unsupported, name it. Never fall back to another
  service after an authentication or network error.

By default, use the active account on that host and include all repositories
it can see where it authored an open request, including contributions to
other owners' repositories. A repository's owner alone is not a filter.
Apply a narrower organization, group or repository when requested. Never
print credentials or raw remote URLs that could contain them.

## Retrieve all pages

Set the shell variable `host` to the hostname selected above before running
the applicable command.

**GitHub** (including Enterprise). Use the authenticated viewer's authored
pull requests. For an organization filter, keep nodes whose base repository
owner matches the organization, case-insensitively.

```sh
gh api --hostname "$host" graphql --paginate -f query='
  query($endCursor: String) {
    viewer {
      pullRequests(first: 100, after: $endCursor, states: [OPEN],
                   orderBy: {field: UPDATED_AT, direction: DESC}) {
        nodes { repository { nameWithOwner } number title url isDraft }
        pageInfo { hasNextPage endCursor }
      }
    }
  }' --jq '.data.viewer.pullRequests.nodes[]'
```

**GitLab** (including self-managed). Use the instance endpoint. For a
requested group, substitute `groups/ENCODED_GROUP_PATH/merge_requests`
for `merge_requests`, preserving the query parameters.

```sh
glab api --hostname "$host" --paginate --output ndjson \
  'merge_requests?scope=created_by_me&state=opened&order_by=updated_at&sort=desc&per_page=100'
```

## Present the list

In the user's language, give the selected host, any narrower scope and the
total after filtering. List each title with a linked `owner/repo#number`
(GitHub) or `references.full` (GitLab). Preserve newest-update order and
include drafts. Report zero only after all pages succeed. On failure, give
the error and mark any results received as partial.
