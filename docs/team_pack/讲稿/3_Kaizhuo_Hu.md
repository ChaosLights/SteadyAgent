# Kaizhuo 的部分

你负责：**第 4 页（编译器）** 和 **第 6–7 页（结果）**。约 3 分 30 秒。

---

## 第 4 页 · 编译器（2:30，1 分钟）

> Hi, this is Kaizhuo.
>
> So how do we turn a policy into code? There are four steps.
>
> First, we label every tool. We check if it's read-only, or if it actually changes something.
>
> Second, we pull out the rules. Each rule is one tool plus some conditions. And for each rule, we keep the exact policy sentence it came from, so anyone can check the rule against the policy itself.
>
> Third, we link each condition to real fields in the database, and write a tiny boolean function for it, that decides whether it passes or not.
>
> Lastly, the LLM writes test cases for the things that should pass, and the things that should be blocked. If a check still fails after one round of fixes, we don't enforce it, because a wrong check would block normal actions. The agent still has that rule in its prompt, like before.
>
> On the right is a real rule we got, for cancelling a flight. Here the policy says "no segment already flown". That's the one we will show in the demo. And Can will demonstrate it on a webpage.

（按 → 到第 5 页）

## 第 6 页 · RQ1：检查准不准（7:30，1 分钟）

> So, are the checks the compiler writes actually correct? To grade them, we wrote a separate reference checker from the policy, independent of the compiler, and used it as the ground truth. Then we compared their decisions on about five hundred real cases for each domain.
>
> As the chart shows, each compile run makes some mistakes, but different ones each time. So we compile three times and take a majority vote, and most of the mistakes cancel out.
>
> For retail, the score is perfect. For airline, the recall is 1. That means in our tests, it never let a bad action through. Precision is 0.954, so about one block in twenty wasn't needed. Most of those come from just one tool.
>
> And we didn't touch any rules for airline. Same pipeline, new domain.

## 第 7 页 · RQ3：真的有用吗（8:30，1 分 30 秒）

> Next, our third question: does it help in real conversations? We ran every test task in both domains, twice each.
>
> The left chart shows how often each agent setup broke the rules. Without our system, the airline agent broke the rules in one out of four conversations. Retail was lower, about four percent. With the guard, it was zero in both domains. Consensus by itself didn't fix this.
>
> The right chart is task success. It shows how many tasks the agent finished correctly. It's about the same with or without our checks. Airline looks a few points lower, but with this sample size, the error bars are about twenty points either way. So that difference is just noise.
>
> We also learned something the hard way. In our first small run, most of our blocks were actually wrong. For example, the customer said "San Francisco", but the check was looking for "SFO", so it blocked a normal request. We fixed this for all checks, not just this one. Now it's about one wrong block every five conversations.
>
> And it's cheap. With prompt caching, one conversation costs about a third of a cent. Our checks make it about 28 percent more expensive.
>
> That's our results. Now Xinmian will wrap up what we learned.
