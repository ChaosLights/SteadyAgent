"""SteadyAgent: reliable customer-service LLM agents for tau2-bench.

Two safeguards wrap a standard tool-calling LLM agent:

* Policy Guard  - checks every tool call against checks compiled offline from the
  natural-language policy ("is this action allowed?").
* Risk-based Consensus - for high-risk calls, samples several proposals and only
  acts when they agree ("is this the right action?").
"""

__version__ = "0.1.0"
