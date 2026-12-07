## Reviewing delivery changes

* A profile rules file applies when `.dev-standard/config.json` lists its stack or a stack that builds on it; a file left from an earlier config is skipped.
* OPS-PIPE-P07 is checked against the repository as it stands, once per review: it is the one finding reported even when the change did not introduce it. What the repository deploys with: production deployed by a `vX.Y.Z` tag is `flow-tag`, by a merge to `main` is `flow-branch`; production Compose files are `compose`, or `compose-blue-green` when slot services (`*-blue`, `*-green`) sit behind a balancer; Kubernetes manifests, Helm charts or Kustomize are `k8s`.
* When the config lists both release models, apply the rules of the model the workflows use.
* A Compose profile listed together with `k8s`: apply both sets and name them in the summary as information, without a severity.
* OPS-TAG-P04: a human checks whether the production Environment requires reviewers. When a workflow skips staging, list it under "Open questions".
* In the summary, name the DevOps profiles checked and not checked, with the reason or the recorded exception (for example "DevOps profiles: flow-branch, compose-blue-green. Not checked: flow-tag, k8s." or "No deployment method: the standard does not describe this technology, see 8.15.").
