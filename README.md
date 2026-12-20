# GitHub Actions

## checkout-lfs

Run after actions/checkout with lfs and persist-credentials both false.
Use a fresh GitHub-hosted Ubuntu runner with contents: read and the current repository at the workspace root.

```yaml
- uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
  with:
    persist-credentials: false
    lfs: false
- uses: bezoro/github-actions/checkout-lfs@main
  with:
    include: 'Assets/**,Packages/**'
```

Pin the action to a reviewed commit in production. Omit include for full checkouts.
Skip this action for code-only jobs. Use a comma-separated list of positive directory globs for sparse jobs.
The action restores objects by content ID, removes stale or corrupt entries from the disposable object store,
fetches missing objects from GitHub and verifies hashes before checkout. Empty selections skip the cache.
Caches follow the caller's repository and branch access rules. Never cache secrets.
