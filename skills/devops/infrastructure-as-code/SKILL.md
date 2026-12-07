---
name: infrastructure-as-code
description: Write, refactor, or review infrastructure as code - Terraform/OpenTofu, Pulumi, CloudFormation, AWS CDK, Kubernetes manifests, and Helm charts - covering modules, remote state and locking, environment separation, plan review, drift, least-privilege IAM, secrets, tagging, policy-as-code, cost, and imports or moved blocks. Use for .tf, Helm values, CDK stacks, or cloud resource changes. Not for container images (use `docker`), pipelines (use `ci-cd`), or rollout execution (use `deployment`).
---

# Infrastructure as Code

Produce infrastructure changes that are reviewable as a plan, reproducible across environments, least-privileged, and safe to apply by an authorized human. The deliverable is code plus a reviewed plan or diff and a clear statement of blast radius, not a changed cloud account.

## Working method

1. **Detect the toolchain before writing.** Identify the tool and exact versions (`terraform version`, `.terraform-version`, `required_version`, provider lock file, `Pulumi.yaml` runtime, `cdk.json`, Helm and chart versions, Kubernetes server version). Use version-matched official docs; provider and API schemas change between majors.
2. **Locate state and environments.** Find the backend configuration (S3+DynamoDB/S3 native locking, GCS, azurerm, Terraform Cloud, Pulumi service), workspaces or per-environment directories, stack names, and how credentials are supplied. Do not change backends as a side effect.
3. **Read existing conventions.** Module layout, naming, tagging, variable validation, provider aliasing, policy checks, and CI plan/apply workflow. Follow them unless they are the defect.
4. **Make the smallest change** that meets the requirement, expressed declaratively. Prefer composing existing modules over new ones.
5. **Validate statically.** Format, validate, lint, and policy-scan locally (see Verification).
6. **Produce a plan or diff** only if authorized to read the target, and summarize it: creates, updates in place, replacements, destroys, IAM and network exposure changes, and estimated cost delta.
7. **Hand apply to a human** with the plan, the rollback path, and any ordering constraints.

## Guardrails

- **MUST NOT** run `apply`, `destroy`, `pulumi up`, `cdk deploy`, `cloudformation deploy`/`execute-change-set`, `helm install|upgrade|uninstall`, `kubectl apply|delete|patch`, or state-mutating commands (`state rm|mv|push`, `import` against real state, `force-unlock`, `taint`) without explicit authorization naming the target environment.
- **MUST NOT** authenticate to or run commands against real cloud accounts or clusters unless the user has authorized that account/context. Confirm the active context (`kubectl config current-context`, cloud profile, workspace) before any authorized command.
- **MUST** require a human-reviewed plan before any apply. An apply must use the saved plan file that was reviewed, not a fresh implicit plan.
- **MUST** call out every replacement (`-/+`, "forces replacement") and destroy in the plan summary, especially for stateful resources (databases, volumes, buckets, DNS, KMS keys, IPs).
- **MUST NOT** place secrets in code, tfvars committed to git, default values, outputs, Helm values files, or plan output shared in reports. State files can contain secrets; treat state as sensitive.
- **MUST** grant least privilege: no wildcard actions or resources without a stated reason, no `0.0.0.0/0` ingress to admin ports or data stores, no public buckets unless the requirement is public hosting.
- **SHOULD** pin provider, module, and chart versions; upgrade them in separate changes.
- **SHOULD NOT** mix refactors (renames, module moves) with behavior changes in one plan.

## Reading a plan

Summarize a plan for the human reviewer rather than pasting it. Check, in order:

1. **Destroys and replacements** - list each by address and the attribute forcing replacement. Any stateful resource here stops the review until the user confirms data handling (snapshot, `prevent_destroy`, `create_before_destroy`).
2. **Exposure changes** - security groups, firewall rules, public access blocks, IAM policies and trust relationships, KMS key policies, Kubernetes RBAC and Services of type LoadBalancer.
3. **Unexpected changes** - diffs in resources the change did not touch usually mean drift, a provider upgrade side effect, or a non-deterministic value.
4. **Sensitive values** - confirm secrets are marked sensitive and not printed.
5. **Count sanity** - the create/update/destroy totals match what the change intended.

## Module and stack design

- A module should own one cohesive capability (network, service, data store) with a narrow input surface and documented outputs. Avoid "god modules" with dozens of toggles, and avoid one-resource wrappers that add nothing.
- Validate inputs (`validation` blocks, typed variables, schema in Pulumi/CDK constructs). Fail at plan time rather than at the cloud API.
- Keep provider configuration in root modules; child modules receive providers.
- Prefer `for_each` over `count` for collections keyed by identity so reordering does not cause replacement.
- Kubernetes/Helm: keep values per environment small and explicit; render templates (`helm template`, `kustomize build`) and review the rendered output, not only the template.

## State and environments

- Remote state with locking for anything shared. Local state is acceptable only for throwaway experiments.
- Separate state per environment and per blast-radius unit. A single state for all environments means one bad plan can touch production.
- Environment separation by directory/stack or account/project is safer than by workspace alone when environments differ materially or need different credentials.
- Cross-stack references: prefer explicit outputs, data sources, or parameter stores over reading another stack's raw state.

## Drift, import, and refactoring

- Detect drift with a read-only plan (`plan -detailed-exitcode`, `pulumi preview`, CloudFormation drift detection, `kubectl diff`). Decide per item whether code or reality is correct; do not blindly overwrite manual hotfixes from an incident.
- Bring existing resources under management with `import` blocks (Terraform 1.5+/OpenTofu) or the tool's import mechanism, and iterate until the plan shows no changes for the imported resource.
- Rename or move resources with `moved` blocks (or Pulumi aliases, CDK logical ID overrides) so the plan shows a move, not destroy and create. Use `removed` blocks to stop managing without destroying when supported.
- After a refactor, the plan should be empty or contain only intended changes; any unexpected replacement is a blocker.

## Security, policy, and tagging

- Run policy-as-code where the project uses it: Checkov, tfsec/Trivy config, OPA/Conftest, Sentinel, cfn-nag/cfn-guard, kube-linter, Kyverno/Gatekeeper policies. Fix findings or record a justified, scoped suppression.
- Encrypt data stores and logs with managed keys per the project's policy; enable access logging for buckets and load balancers where required.
- Apply the project's mandatory tags/labels (owner, environment, cost center, data classification) through provider default tags or a shared module.
- Kubernetes: set resource requests/limits, non-root security contexts, read-only root filesystems where possible, network policies, and scoped service accounts.

## Cost awareness

Flag changes that add always-on compute, NAT gateways, cross-AZ or cross-region traffic, provisioned throughput, large instance classes, or unbounded autoscaling maximums. Use Infracost or provider pricing if available; otherwise give a qualitative estimate and say so.

## Common failure modes

- Applying from a laptop with a different provider version than CI.
- Interpolating a value that changes on every plan (timestamps, random without keepers), causing perpetual diffs.
- Changing an immutable attribute (name, subnet, engine) and missing the resulting replacement.
- `lifecycle { ignore_changes }` used to hide drift instead of resolving it.
- Secrets passed as plain variables and then echoed in plan output or outputs.

## Verification

Run what is available and safe, locally and read-only:

- `terraform fmt -check`, `terraform validate`, `tflint` (or `tofu` equivalents); `pulumi preview` without `--yes` only where authorized; `cdk synth` (and `cdk diff`, which reads the deployed stack, only where authorized); `cfn-lint`; `helm lint` and `helm template`; `kubeconform` or `kubectl --dry-run=client`.
- Policy scanners listed above.
- A plan against the target environment only with authorization; otherwise state that the plan was not run.

## Report

Return: tool and versions detected; state backend and target environment; files changed; plan summary (counts of create/update/replace/destroy, with every replacement and destroy named) or "plan not run" and why; IAM, network-exposure, and secret-handling changes; policy scan results; cost impact; apply instructions and rollback path for the human operator; and which checks were run versus recommended.
