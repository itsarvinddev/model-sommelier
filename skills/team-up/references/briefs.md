# Writing briefs

A member should know only what the brief says: it has not read the
conversation, does not know what the user cares about, and cannot tell what
you already tried. (A few tools copy the coordinator's conversation into a
new agent by default; `harnesses.md` says how to turn that off, which an
auditor needs in order to be independent.) A short brief that feels
complete to you is usually missing the one thing that makes the task hard.
Three or four paragraphs is normal.

## Contents

1. What every brief carries
2. Builder brief
3. Builder brief for a shared checkout
4. Fix-pass brief
5. Handing over material
6. Auditor brief
7. Re-check brief
8. Notes on wording
9. Reading what comes back

## What every brief carries

- **The goal and what it serves.** Not only "fix the failing check" but what
  the result is for and what a good outcome protects.
- **What done looks like.** The member will otherwise stop too early or keep
  going past the task.
- **What is already known.** Things ruled out, fixes that failed and why, so
  nobody re-verifies them.
- **Where the hard part is.** If there is an obvious approach that is wrong
  and a subtle one that is right, name which is which.
- **Limits.** Files it may touch, things it must not change, what the user
  has and has not approved, and the project rules that matter for this
  piece (different harnesses read different instruction filenames and some
  run with a private profile that skips global files such as
  `~/.agents/AGENTS.md`).
  Also that the member does the work itself and starts no agents of its
  own: many tools give a member the same delegation tools you have. And
  that it leaves connected tool servers alone unless the brief names one:
  a member usually inherits every server the session has, including ones
  that can send mail, deploy or change live data.
- **A time budget.** How long the piece should take, and that the member
  hands back what it has, marked partial, when the time is spent. A member
  with no budget can run for hours on a detail.
- **What to send back**, in a shape that makes your next step easy.

Describe the situation and the reason for each limit instead of shouting
rules. A member that knows why a limit exists applies it sensibly to the
cases you did not foresee.

## Builder brief

```text
Goal: <what to build, and what it is for>
Done when: <the observable result; which tests must exist and pass>
Known: <what is already established or ruled out>
The hard part: <the trap, the subtle case, the thing a quick fix gets wrong>
You own: <files or folders>. Do not edit anything else; other people are
  working in the rest of the repository. Do not modify migrations, schema
  definitions, i18n/locale files, lockfiles or unrelated adapters unless
  they are explicitly listed here.
Project rules that apply here: <the few that matter for this piece>
Checks: run only the tests for the files you change while you work. Keep
  unit tests targeted to the behaviour you changed; do not generate
  exhaustive fuzz or permutation suites unless this brief asks for them.
  The coordinator runs the full check.
Commands: read, search and edit freely inside your files, and run tests,
  the type check and the formatter. Other commands the coordinator has
  checked and confirmed are entirely local: <commands, or "none">. Do not
  run generators, "codegen", "sync" or "dev" commands unless listed here;
  in many backend frameworks they upload code to a live environment. Do
  not call shared or live services. If your work needs a command that is
  not allowed, leave the resulting error in place and name it in your
  report. If any command prints something you did not expect, paste that
  output word for word in your report.
Connected tools: you may have tool servers (MCP) for mail, cloud
  accounts, deploys, analytics or data. Use none of them for this task,
  except: <the ones this item needs, or "none">. Reading documentation
  through one is fine; anything that sends, publishes, deploys, spends or
  changes data outside this checkout is not.
Shared machine: the machine's ports, local databases, caches and
  containers are shared with other builders working right now, even where
  your checkout is your own. For your tests use: <a port, a database name, or "the tests
  need none of these">. A database named here is yours to reset for
  those tests. Do not reset, migrate or empty any other local database,
  and do not stop a process or container you did not start.
Scope: solve only this item with the smallest clean diff, and do it
  yourself: do not start other agents or subagents. If you notice something
  else worth fixing, leave it and list it under "Noticed, not changed" in
  your report.
Time: about <N> minutes. If you are not done by then, stop and send back
  what you have, marked partial, with what remains.
Stop and ask instead of guessing if: the task needs a product decision, a
  file outside your scope, or a design choice this brief did not settle.
  For anything smaller, choose the sensible option and say what you chose.
Frozen files (read-only): <the shared base, if any>. If you need one
  changed, say what and why in your report instead of editing it.
<If committing is covered: Commit your work locally on your branch.
  Otherwise: Leave your changes uncommitted.> Do not push, deploy or open
  a pull request; the coordinator does those after the work is reviewed.
Send back: what you changed and why, what you verified and how, what you
  decided on your own, and anything you are unsure about, marked as unsure.
```

## Builder brief for a shared checkout

Use this instead when builders must work in the same checkout or directory
(see "When the starting point is not committed" in SKILL.md). Replace the
end of the brief, from "Frozen files" onward, with the text below. In a
project with no version control, drop the line about git state.

```text
You share this checkout with other builders who are working right now.
Do not change git state: no commit, stash, checkout, reset or branch.
Run only your own test files. Run the formatter only on your own files.
Do not run any generator, "codegen", "sync", "push" or "dev" command: it
  rewrites shared generated code and may upload everyone's unfinished work
  to a live environment. If a new file of yours needs generated code to
  type-check, keep it self-contained and say so in your report; the
  coordinator runs the generator once.
Frozen files (read-only): <the shared base>. If you need one changed, say
  what and why in your report instead of editing it.
A type error in a file you do not own is someone else's work in progress.
  Leave it alone and mention it.
Leave your changes uncommitted.
Send back: what you changed and why, what you verified and how, anything
  you need changed in a frozen file, and anything you are unsure about.
```

## Fix-pass brief

Use this when a large verified fix from the audit goes back to the builder
that wrote the piece. Send only the findings the coordinator has confirmed
and accepted, never the raw auditor report.

```text
These are coordinator-verified findings from the audit. Fix only the items
  listed below; ignore anything not listed here.
Findings to fix:
1. <file:line — concrete failure and smallest required correction>
<add remaining verified items>
You own: <files>. Keep each fix minimal. Do not refactor untouched code,
  generate exhaustive test matrices beyond a test that fails without each
  fix, or modify migrations, schema definitions, i18n/locale files,
  lockfiles or unrelated adapters unless explicitly named above.
Push back instead of complying blindly: if a finding turns out to be wrong,
  out of scope, or requires rewriting an unrelated module or roughly
  doubling the diff, stop and report why to the coordinator instead of
  forcing a fix.
Scope: do it yourself; do not start other agents or subagents. Leave
  connected tool servers alone unless named above.
Checks: run only the tests for the files you change. Add a test that fails
  without each behaviour-changing fix.
Time: about <N> minutes. If you are not done by then, stop and send back
  what you have, marked partial, with what remains.
<If committing is covered and the builder owns a branch: Commit your fixes
  locally on your branch. Otherwise: Leave your changes uncommitted.> Do
  not push, deploy or open a pull request.
Send back: what you changed per finding, the test that fails without each
  fix, and any finding you pushed back on with the evidence.
```

## Handing over material

- Put the files a member needs (samples, specifications, captured responses)
  in a folder of their own with nothing else in it. A folder that sits next
  to credentials or unrelated work invites a member to read what it should
  not.
- Captured samples can hold real people's names, emails and identifiers.
  Replace those with made-up values before the file goes to any member on
  another provider; if the real values are needed, keep the file to
  yourself and hand over shapes and counts. Tell builders to write made-up
  values in tests and never to copy sample content into the project.

## Auditor brief

```text
This is a correctness review of our own application code. It is read-only;
do not change any file in the project. The one thing you write is your
report. Do the review yourself; do not start other agents or subagents.
Use no connected tool server (MCP) that sends, publishes, deploys or
changes anything; this review needs only the checkout.
Where: <path of the checkout to review> on branch <name>, changes since
  <base: the commit the work started from>.
What the change is meant to do: <the intent, in two or three sentences>
Your focus: <one area, different for each auditor>
Already known, so look for something else: <problems you already know
  about and are fixing; "nothing yet" otherwise>
Do not read the other auditors' reports in <report folder>; we want your
  view without theirs.
Work from the code only. Read unchanged callers and contracts as needed to
  verify regressions, but report only defects caused or exposed by this
  change. <If stored data matters: made-up example rows that mirror the
  real shapes, never real records.>
The project's static checks (tests, type check, lint and formatting, where
  configured) already passed. Do not flag formatting, naming or lint nits,
  unsolicited refactors of untouched code, extra migrations or i18n edits,
  or exhaustive hypothetical test matrices.
Only report an actionable finding when you can give: the exact file and
  line, a concrete execution path under realistic inputs or state that goes
  wrong, what fails, the smallest fix required, and how you verified it
  from the code or a check. Skip theoretical, "just in case", or extreme
  synthetic edge cases that no real caller hits.
Label each finding. Important: it makes the result wrong for a real user
  or caller, loses, leaks or corrupts data, breaks the build, or misses a
  stated requirement. Minor: anything else. Put problems that were already
  there before this change in a separate list, unless this change exposes
  one or relies on it: then it is important.
Report at most 5 detailed findings, sorted by severity. If more than 5
  confirmed Important defects exist, add a short one-line list of the
  remaining locations and failures after the top 5 so serious bugs are not
  hidden. Put any unverified or suspected concern in a separate short
  "Unverified concerns" note (with why you suspect it) rather than mixing
  it into actionable findings.
If no finding meets this bar, respond with "No actionable findings" (do
  not invent feedback to appear thorough).
Time: about <N> minutes. Lead with the important findings. If the time
  runs out, stop and send what you have, and list the files or areas you
  did not get to.
In all cases, say what you checked and found correct, so we know what was
  covered.
Write your report to <report folder>/<your model or role>.md.
```

## Re-check brief

For the one re-check the audit budget allows. It covers every fix that
qualifies, together, and goes to a single auditor from a different provider
than whoever wrote the fixes, preferably one who did not report the
findings.

```text
This is a second look at fixes in our own application code. It is
read-only; the one thing you write is your report. Do it yourself; do not
start other agents or subagents, and use no connected tool server (MCP)
that sends, publishes, deploys or changes anything.
Where: <path of the checkout> on branch <name>. Review only these changes:
  <the fixes' commits or diff range>.
For each fix. What was wrong: <the finding, in two sentences>. What the
  fix is meant to do: <two sentences>.
Check two things for each: does the fix remove the problem, and does it
  break anything it touches, including callers elsewhere in this change
  that rely on the fixed code? Do not review the rest of the change; it
  has been reviewed.
Time: about <N> minutes. If the time runs out, send what you have and say
  which fixes you did not get to.
Answer per fix with: fixed or not fixed, and anything the fix broke (file,
  line, realistic inputs, what goes wrong, proved or suspected). Skip
  style nits and speculative edge cases. If something is wrong, say
  exactly what the smallest repair is. If every fix holds up, answer
  "Fixed; no actionable issues found." Nothing else.
Write your report to <report folder>/recheck.md.
```

Pick the report folder yourself: a place outside the builder's checkout, so
reports are not committed with the work and survive when the checkout is
removed. Where an auditor cannot write files, have it return the report in
its reply.

Useful focuses to hand out, one per auditor (pick the ones this change
makes risky, and combine two when there are fewer auditors): data that predates the change
and odd stored shapes; two things happening at once, retries and partial
failure; who is allowed to do what and what leaks; what happens on rollback
and on the unhappy paths; the inputs a real user sends that a builder does
not think to try (empty, very large, text outside plain English letters,
the same action twice, a sign-in that expired halfway, a permission that
is missing); whether the tests would actually fail if the code were wrong.

## Notes on wording

- **Plain review wording for every provider.** Words like "adversarial",
  "attack" and "exploit" in a brief have caused a provider's safety filter to
  refuse an ordinary code review. Ask what inputs or states make the code do
  the wrong thing. Write the same question as "correctness review of our own
  application code" and it runs.
- **Do not hand over your conclusion.** An auditor told what you think is
  wrong tends to confirm it. Give the intent and the code, and let it look.
- **Ask for proven and suspected to be marked apart, and permit a clean
  pass.** Otherwise a guess and a demonstrated failure read the same in the
  report, and thorough models at higher reasoning effort tend to pad a
  clean review with speculative edge cases.
- **No private data in a brief** to another provider: no real names, emails,
  keys or customer records. Counts and shapes are fine.
- **Tell the re-check what the audit found.** It reviews the qualifying
  fixes together, so give it each finding and its fix, with no unrelated
  work to hunt through.
- **State what is covered.** A member told only what it may not do will
  stop and ask about things the user already agreed to. Say which local
  actions are covered ("committing to this branch is approved"). Pushing,
  pull requests and deploys stay with the coordinator whatever was approved.

## Reading what comes back

Treat a member's report as good evidence, not as fact. It can describe a
simpler problem than the one you set, invent a detail, report success on
something that did not succeed, or wander outside its scope. Check in
proportion to the stakes: a search result needs little, while a claimed
root cause for a production bug deserves a second look and a failing test
before you build on it. For a minor finding, read the code around the
lines it cites before you fix it or drop it; auditors sometimes describe a
real fault mildly.

A report that says "ready to ship" or "needs another review round" is the
member's opinion. What ships is decided by the mandate, and how many
reviews run is decided by the audit budget in SKILL.md.
