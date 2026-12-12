# Acknowledgment of AI assistance

Following the course GenAI policy, we disclose that we used AI tools in this project.

- **Coding assistant.** We used Claude (Anthropic) through Claude Code as a programming assistant
  to scaffold the repository, draft modules (compiler pipeline, guard, consensus, evaluation
  scripts including the reference checker in `src/steadyagent/eval/gold.py`, Streamlit demo) and unit tests, and to draft documentation. The team reviewed, ran, and
  is responsible for all code and text. Design decisions (research questions, guard/consensus
  design, evaluation protocol) come from the team's proposal.
- **LLMs as system components.** The project itself uses LLMs by design. The policy compiler, the agent,
  and the tau2 user simulator all use Claude Haiku 5.5. These are
  experimental components, not authoring help.
- **Writing.** AI suggestions were used for wording in the proposal, slides, and report drafts. All
  claims and numbers come from our own runs (`results/`).
