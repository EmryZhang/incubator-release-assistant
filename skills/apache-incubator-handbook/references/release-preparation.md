# One preparation PR per release

For each target repository and release version, complete the scoped preparation
before requesting upstream review. Use at most one preparation PR; use none
when the reviewed source already needs no changes. This is the Agent workflow,
not a new executable adapter or a server-enforced PR limit.

When several repositories share a release window, start the
[component and channel checks](#run-a-release-across-several-repositories)
before opening preparation PRs. Record each registry identity and owner while
there is still time to resolve an access or upgrade problem.

## Complete authorized work in one conversation

The user should be able to request a release once and have the Agent carry the
authorized work through in the same conversation, without repeated prompts to
continue, recheck readiness or look for missing requirements. This is the target
execution experience, not a promise that external reviewers or votes finish in
one turn. Preserve the requested scope, existing authorization and exclusions.

Recover the current record, apply every required check, investigate findings,
repair scoped defects, verify the combined result and continue to the next
authorized stage. A successful command, a new checklist, a saved checkpoint or
a small milestone is not by itself a reason to end unfinished release work.
An unperformed check or research task that the Agent can still execute is an
Agent-owned pending action, not an external blocker to send back to the user.

Before handing work back, finish independent actionable work and consolidate
genuine external dependencies into one concrete handoff: exact affected stage,
what was investigated, evidence, responsible role, prepared change or choices,
the minimum action needed, and what resumes afterward. Do not repeatedly ask
for the same evidence, approval or a generic instruction to continue. If new
external evidence arrives, reconcile it with the checkpoint and proceed without
requiring the user to repeat the release objective. Keep progress updates brief
and proactive; do not make the user act as the checklist runner.

Stop when the requested scope is complete, the user explicitly narrows/stops
the work, or no meaningful authorized action remains until a concrete external
event/decision. Record technical interruptions honestly and preserve a usable
checkpoint. Do not bypass votes, signing/publication authorization or the one-PR
boundary to meet this experience target, and do not claim background follow-up
unless a supported follow-up mechanism was actually arranged. A request only
to record progress is satisfied by recording it; it does not itself authorize
new external release actions.

## Finish foreseeable changes before the first PR

The intended sequence is: complete local preparation and validation -> submit
one preparation PR -> review and merge -> verify the actual merged candidate
and CI -> create, sign, stage and verify the RC -> vote -> publish the approved
originals and complete the announcement. Repeat this per repository/version;
coordinating several releases does not combine their source or approval gates.

The first preparation PR is the boundary for finishing all foreseeable scoped
changes, not the starting point for discovering standard release requirements.
Complete code, dependencies, versioning, legal files, packaging, metadata and
release-workflow changes and their local verification before submission.
Writing a new checklist is not completing its checks: apply new audit items to
the current candidate before declaring it ready for that first PR.

| Timing | What must be resolved or verified |
| --- | --- |
| Before the first preparation PR | All known scoped source/artifact changes and local checks; provenance, copyright, licensing or distribution decisions that can change source, bundled contents, coordinates or workflows |
| During review of that same PR | Reviewer feedback and new findings; batch corrections into its branch and revalidate affected evidence before merge |
| After merge | Rebind to the actual merged commit/CI and final archives; final reviewer and signing/KEYS/channel prerequisites; actual RC creation, signatures, staging and public verification; votes and approved publication |

Do not keep a PR waiting for evidence that can only exist later, such as an
actual staged RC, its signatures or a release vote. Conversely, do not postpone
an unresolved source-affecting decision as "release paperwork" until after
merge. Resolve known workflow/coordinate requirements before the PR even when
actual credential use and publication are later steps.

For Maven distribution, apply the [Maven staging checklist](release-maven-staging.md):
settle the staging/promotion route and known binary/Javadoc legal questions
before submission when they can change source or contents. Actual signed closed
repository URLs belong before the vote, not before the preparation PR. Include
source and Maven review links and the applicable dev ballot/result; replacement
candidates receive fresh votes rather than inheriting a cancelled RC's tally.

After merge the normal work is candidate verification and release execution,
not a planned second round of source repairs. This does not guarantee that no
unexpected problem can ever appear: report any new blocker and its effect,
stop the affected release step, and seek an explicit scope decision before
another preparation PR. Never conceal the problem or bypass review to preserve
the one-PR count. Later gates stay distinct; a passed vote still requires
promotion/publication of its approved originals.

## Prepare the complete change locally

Read the [mandatory readiness standard](release-readiness.md) and fill the
[per-release evidence record](release-readiness-record.md). PREP-01 through
PREP-08 are required before a completeness claim or preparation PR submission.
The table below is navigation, not a substitute for those gates. In particular,
RAT does not establish ASF header/provenance compliance, an advisory scan does
not clear dependency licenses, and a bundled DISCLAIMER does not satisfy
public incubation-display review. Unknown or unresolved items remain pending
or blocked. These checks are part of ordinary preparation, not an optional
audit to perform only after the user challenges a readiness claim.

Complete AUDIT-01 through AUDIT-07 within those PREP gates: origin/history,
nested license/NOTICE mapping, actual RAT coverage, artifact/display consistency,
all publication triggers, prior public review findings, and tool/reviewer limits.
Use the detailed rows in the evidence record, not a generic pass statement.
On resumption, check whether new public review findings affect the current
candidate and revalidate their dispositions before advancing its stage.

Fill the readiness record's project-specific matrix for each released component
and ecosystem, including actual package identity and source-affecting naming
decisions. Carry unresolved finding IDs across replacement commits and smaller
PR revisions; require specific closure evidence rather than treating merge or
an Agent's compatibility rationale as approval. Before signing, reconcile that
list again. A source-only RC still contains the manifests and workflows that
determine later distribution; do not defer their known identity changes.

Recover the release scope, existing preparation branch/PR and previous evidence.
Reuse decisions already made. Collect genuinely missing owner decisions in one
request after the available checks make the choices concrete.

Before opening the PR or asking a maintainer to approve its workflows, cover
the following areas together:

| Area | Evidence to prepare |
| --- | --- |
| Scope and version | Latest formal release and RC tags, chosen next version, included changes and explicit exclusions; version committed in the package manifest |
| Dependencies | Direct dependencies, relevant resolved dependencies and public advisories/update PRs; compatibility and a scoped fix or documented disposition |
| Source and licensing | Source archive layout, headers, LICENSE, NOTICE, DISCLAIMER, third-party material and precise RAT exclusions |
| Packaging and publication | Tag/version equality, RC versus final triggers, no-overwrite behavior, preservation of voted artifacts and required credentials/permissions |
| Build and tests | Appropriate full build/test run of the final locally prepared source extraction and checks of distributed artifacts |
| Review handoff | One coherent diff, latest source revision, results, unresolved decisions and the concrete next release action |

Resolve findings in the same local branch, then validate the combined result.
Batch related fixes before pushing; do not push each finding just to discover
the next one in upstream CI. Automated tests and scans do not each require
user approval. The IRA `prepare` engine still does not execute target code:
target builds run as separate, appropriately isolated verification work.

If Docker is unavailable, first check for an existing native toolchain and
disposable local database processes or an already authorized test environment.
Use separate test data directories and loopback ports, preserve existing
services, and stop temporary processes after verification. Record the actual
platform/runtime/TLS/database matrix and consumer/package checks. Do not turn
a Docker failure into a source defect or automatically skip tests that can run
without it; do not make unrelated dependency/toolchain changes to force a pass.

Keep dependency review within the selected release. Public affected-version
matches need assessment, not an unsupported claim of application exploitability.
A closed update PR needs its prior disposition checked. Optional upgrades and
unrelated hardening do not become new release blockers. Private security
material stays outside public PRs, reports and the distributed product.

## Review one PR

Before pausing for a blocker, record a stable finding ID, affected repository
and exact source/artifact, observed evidence, policy or project-decision basis,
the stage it actually blocks, responsible role, next action and evidence that
will close it. Distinguish a confirmed defect from missing evidence and from a
tool/environment failure. A project's public clarification may answer an older
question: read the complete relevant thread before asking for the same material
again. Do not demand a private grant copy when an applicable durable project
record is sufficient, or mistake a blank status-page field for proof of no grant.

Continue independent authorized work while a blocker is open. A blocker is not
a waiver, and recording it does not complete the affected gate. Keep the current
index, readiness record and PR/handoff draft consistent. When evidence arrives,
close or narrow the finding with the actual disposition and rerun only affected
checks. A later channel-administration task must not be confused with a local
source change; unresolved decisions that can change source remain pre-PR work.

For a defect discovered after merge, first report the affected merged commit
and blocked release stage. Prepare a minimal, reviewable correction and its
validation separately from the target branch. Do not silently create another
preparation PR, amend the merged candidate or push directly; record the agreed
exception/process before applying the correction to the release candidate.


Submit the combined version, dependency, legal and packaging changes in that
one PR. If a preparation PR already exists, update its branch, title and body;
do not open a separate dependency, license or workflow PR for the same release.
Apply reviewer feedback to the same PR and batch updates before requesting
another workflow run. Do not request merge until the scoped checks and required
decisions are resolved and the final PR revision has the required CI evidence.

A draft preparation PR counts as the same single PR and has the same PREP gate
requirements; draft status does not waive the submission gate. Resolve concrete
scope questions using the local diff and evidence before submission. After
merging, a newly discovered code blocker must be reported with its consequence;
do not silently open a second preparation PR or bypass review with a direct
push. An exception to the one-PR scope needs an explicit owner decision.

## Merge, verify the candidate and release

After merge, freeze the actual merged commit and verify its CI. Recreate and
check its final archives and digests: squash/merge metadata can change archive
bytes even when the source tree matches. Reuse applicable findings with an
explicit tree/toolchain link, but do not substitute old archive hashes or PR CI
for the actual merged candidate. Changed code/dependencies require affected
checks to run again. Unchanged checks are not repeated without a reason.

Continue with the RC tag, final archive/legal review, signing, staging, public
download verification, applicable community votes, promotion and announcement.
These stages do not need new preparation PRs. Promote the voted originals.
An actual change to staged artifacts requires a new RC under the existing
[release readiness standard](release-readiness.md).

Carry existing authorization forward; routine preparation, local checks and
same-PR repairs do not add confirmation prompts. When a distinct action still
requires authorization, prepare the exact reviewable action first and explain
the applicable requirement. Separate signing/staging commands and their exact
engine confirmations remain; they do not imply approval for each test.

## Run a release across several repositories

Use one row per component in the [readiness record](release-readiness-record.md#batch-publication-and-closeout).
Start with one sentence per component: "A user who installed **X** from **Y**
will upgrade with **Z**; **owner** can publish it; **consumer test** will prove it."
Record source-only delivery explicitly. A batch is a way to share work. Each
component still needs its own evidence, vote decision and publication result.
These are manual coordination steps for the release manager and Agent. Check
adapter support before proposing IRA commands.

### Before freezing the source

1. **Start at the user's last working install.** Fetch the previous public package.
   Compare its registry, exact name, namespace, tag, version, imports and dependency
   graph with the candidate manifest and packed metadata. Prefer continuity. A move
   to Apache or missing upload access alone does not justify renaming. Escalate a
   real migration with a clean upgrade test, rollback limits and release notes.
   Prove a breaking API change against an old consumer before selecting a version.
2. **Map access early.** Record who can merge, approve CI, sign, stage, promote,
   create the final tag and publish to the existing registry entry. Check the
   actual workflow file, allowed ref, environment, runner/tool versions, token
   lifetime and package scope. For trusted publishing, match repository owner,
   repository, workflow filename and environment on both sides; check OIDC
   permission and environment protections. A dry run can skip authentication.
   Record what remains untested. Give each owner the exact missing setting and
   a link, never a request to send credentials. Continue independent reviews.
3. **Rehearse the exact route without publishing.** Check what pushing a tag or
   creating a GitHub release triggers. Keep RC and formal triggers separate.
   Inspect the packed file list and metadata and test install/upgrade in clean
   consumers. Run the release job's directory layout and tools, including a
   Linux checksum check. Never publish a test version to claim a name.
   Record who owns each irreversible action and which automatic side effects
   it includes, particularly SVN publication, registry uploads and mail.

### From candidate to public downloads

- Freeze the reviewed merge commit. Keep the RC, ATR revision or SVN revision,
  signed source, checksums and applicable binary review repository together.
  Finish the legal, provenance, issue and independent extracted-build checks
  in the readiness standard. Use the
  [voting rules](release-readiness.md#concurrent-or-multi-component-votes)
  and record each ballot separately. Agree grouping with reviewers before
  opening. Prefer an individual thread for each independently replaceable RC
  when the two lists or tools cannot represent the same motions reliably.
- If a thread is cancelled, record the cancellation and open fresh votes.
  Preserve an unchanged RC only after matching all voted files. A changed
  candidate requires a new RC, refreshed affected checks and fresh approvals.
  If package metadata in approved source must change after publication, keep
  that release intact and propose a new version. Do not rename on upload.
- Before promotion, reconcile each result, public thread and tool state. With
  ATR, check both resolutions, automatic publishing, target path and pending
  tasks. Choose one publisher. If SVN already contains the expected files,
  compare them first. Stop on any mismatch. Promote only approved originals.
  Check public downloads, signatures and hashes again after propagation.

### Recover a stalled channel

First query the exact version, tag target, registry and running jobs. A timeout
or a missing GitHub release may follow a successful upload. If the package is
present, verify it and resume only missing downstream steps. On a digest conflict,
stop and investigate. If absent, distinguish a build failure from a registry
rejection. Fix the failing layer, recheck the reviewed artifact and rerun only
the permitted steps. Respect first-attempt-only guards. A new workflow run
may use an updated workflow revision while fetching the frozen source by
commit and verifying its digest. Record both revisions. Reassess any change
that could affect approved files. Never move a tag or overwrite a version.

For each promised channel, fetch that exact public version and verify contents,
origin and a clean consumer. Compare like artifacts: a registry may add a
repository signature. Document the transformation and verify the payload.
For source-only items verify the public source and its agreed tests.

### Decide what to repeat

| Observation | Action |
| --- | --- |
| Verification fails before upload | Reproduce it in the unpacked tree with the runner's tools. Repair the workflow if only the runner changed the result. If the voted source is wrong, replace the candidate under the readiness rules. |
| A registry owner is needed | Give the owner the existing project URL, exact publisher fields, one requested change and the read-only recheck. Do not ask the user to forward a token. |
| The public version appears between attempts | Cancel an unneeded retry if authorized. Compare the existing public package with the reviewed distribution before touching tags, attachments or downstream jobs. |
| A tool shows preview while the source is live | Verify the exact SVN revision and downloads. Check the publication and announcement queues separately. Avoid repeating either action based on the phase alone. |

### Announce once and close

Check the live project download page, archive links, propagation interval and
incubation text. Include a short project description, versions and an ASF
project download link. Wait at least one hour after upload before updating
the download page and sending the notice. Verify sender, recipients and plain-text layout.
Assign one sender per announcement. Check the queue, Sent and public archives
first. In ATR, inspect Finish and the actual form. A queued notice can send
automatically. Submitting Announce sends mail. For a combined external
notice, first establish how each record will close without a duplicate send.
After submission verify each version's
status and each intended list separately. A missing archive entry calls for
a delivery or moderation check before considering a retry.

Keep cleanup separate from publication. Protect staged candidates. After formal
publication, identify completed or superseded RCs using vote history and
verified release copies. For an authorized cleanup, list the exact paths and
contents at a fixed revision. Stop on unexpected changes. Compare the actual
commit with the allowlist and verify retained files.
For old official versions, check maintained branches,
archived bytes and download links separately. Never sweep a shared directory.

See [ASF release policy](https://www.apache.org/legal/release-policy.html),
[Incubation Policy](https://incubator.apache.org/policy/incubation.html) and
[ATR Finish](https://releases.apache.org/docs/finish-phase). Recheck current
project rules and the deployed service before acting.

## GitHub workflow approval is a separate policy

One PR does not guarantee one Actions approval. Public-fork runs may require a
maintainer with write access to approve them; later updates can trigger more
runs. Do not repeatedly request approval while the prepared change is still
being assembled.

An administrator can inspect the repository's Actions settings and any inherited
organization/enterprise constraints. GitHub offers approval policies for all
external contributors, first-time contributors, or first-time contributors new
to GitHub. Where project policy permits, the administrator can consider the
first-time-contributor policy for recurring contributors. A maintainer-owned
branch is another route for an authorized release manager with appropriate
repository access; branch/ruleset and release-environment controls still apply.
Do not grant access or relax organization policy as an incidental release edit.

Without the required permissions, report the observed run status and hand off
one concrete administration task; do not claim that the policy was changed.
Never replace fork CI with privileged execution of PR code to avoid approval.

Sources checked 2026-09-13: [GitHub fork-run approval](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks),
[repository Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository),
and [ASF release policy](https://www.apache.org/legal/release-policy.html).
Code review and Actions approval do not replace the applicable ASF release vote.
