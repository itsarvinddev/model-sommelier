# Project briefs and interrupted work

## Set the scope before assigning work

Build a short brief from the request and verified project facts. Keep it in the session unless the user asks to save it. Ask only about unknowns that change the scope, tools, risk or acceptance check.

- **Constraints** — put hard limits first. Include units, ownership, approved environments and data boundaries. Record only known non-goals.
- **Project and stack** — use only the facts needed for the assignment. Verify them in the current workspace or request. The agent host alone does not identify the application stack.
- **Outcome** — ask for the decision, implementation or review the user requested. Preserve all requirements. Label assumptions and surface any trade-off that would change the scope.
- **Checks** — choose concrete boundary and failure cases. Give the fixture, observable result and integration check. Use synthetic data where practical.

For a decision, compare the available options against the same criteria and recommend one. A short table works for trade-offs. For implementation, give each owner a testable outcome and state which shared contracts must hold. Preserve exact technical terms and use as much context as the work needs.

Plan by ownership and dependency. Separate independently testable work when that helps. Keep dependent changes together or sequence them. Each assignment needs the shared goal and constraints. Verify the combined result.

Consider a fictional puzzle booklet. Its index must trim spaces around titles, group matching titles and list each page once in numerical order. Agree on an entry format before assigning title cleanup and index rendering to separate owners. Test the complete index with `" Echo "` on page 12 and `"Echo"` on pages 2 and 12. Expect a single entry, `Echo 2, 12`.

## Interpret an interruption

Use the current host's structured status, stage, reported model, completed checks and observable side effects. Distinguish input rejection, a stopped response, a failed tool and an interrupted worker only when the evidence supports it. A generic notice or a cut-off response alone leaves the cause unknown. Never infer a keyword, responsible layer or false positive from timing. Do not collect prompts, attachments, credentials or full logs for diagnosis.

Consult only the relevant product contract when the host exposes it.

| Product | Evidence to check |
| --- | --- |
| [Claude Messages](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) | Check `stop_reason` and any `stop_details`. A tool request, output cap and refusal require different handling. |
| [OpenAI](https://developers.openai.com/api/docs/guides/structured-outputs) | Distinguish explicit refusal, incomplete output and [service errors](https://developers.openai.com/api/docs/guides/error-codes). |
| [Gemini](https://aistudio.google.com/api-reference/generate-content) | Check `promptFeedback.blockReason` for input and each candidate’s `finishReason` for the response. |
| [DeepSeek](https://api-docs.deepseek.com/api/create-chat-completion/) | Check `finish_reason` for completion, limits, resource exhaustion, filtering or a tool call. |
| [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html) | A timeout describes elapsed processing time. Check `stopReason` for an explicit intervention. |
| [Azure OpenAI](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/default-safety-policies) | A documented filter code can accompany a rejected request or appear as the response finish reason. |

## Choose the next action

- **Unknown cause** — preserve state. Check permitted job or tool status and ask for the smallest missing, non-sensitive detail if necessary. Avoid duplicate dispatch.
- **Confirmed transient failure** — check for active jobs, edits and other effects before one safe retry on the same authorized route. Respect cancellations, rate limits, budgets and permissions.
- **Missing permission** — pause the dependent action and use the normal approval process.
- **Safety stop** — leave that work incomplete, keep the restrictions and proceed only with independent permitted tasks. Never retry the same work by changing its wording, subdivision, context, model or provider. Offer official feedback for a suspected mistake. Send nothing without authorization.

If the user asks for an incident record, summarize the affected step, reported state, completed checks, decision and outstanding work. Do not persist a history of prompts, responses or sensitive inputs.

## Handover or configuration review on request

For a requested `HANDOVER.md`, include the goal and verified status, exact paths with one-line notes, agreed decisions and restrictions, checks and up to three next steps. Preserve unresolved limits without pasting messages or transcripts. Recheck the baseline before relying on it in a new session.

For a routing configuration audit, inspect relevant instructions, hooks, permissions and tool scope. Report the file and line, observed issue and proposed replacement. Separate evidence from hypotheses. Explain any suggested server scope changes. Show the diff and wait for approval before editing.
