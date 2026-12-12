# Xinmian 的部分

你负责：**第 2–3 页（问题、系统）** 和 **第 8 页（总结）**。约 3 分 15 秒。

---

## 第 2 页 · 问题（0:15，1 分钟）

> Hi, this is Xinmian.
>
> So these agents get things wrong in two ways.
>
> The first one is breaking the rules. For example, a customer asked to cancel a business-class flight and get a refund. But they had already taken that flight. You can't cancel a flight you already flew. However, the agent cancelled it anyway, and gave the money back. Nothing in the system stopped it.
>
> The second one is guessing. Say the customer says "cancel my pending order", but they have two. If the agent just picks one, it might cancel the wrong one.
>
> So we ask three questions. Firstly, can we turn a policy document into automatic code checks? Secondly, if we ask the model three times and get different answers, is it more likely to make a mistake? Thirdly, does all this actually help, and does it still work on a new domain?

## 第 3 页 · 系统（1:15，1 分 15 秒）

> To answer these questions, we built two safety checks on top of the baseline agent, using the same model. Here's how it works, in three steps.
>
> First, we turn a policy document into a Policy Guard. Specifically, we give an LLM the policy, the tools, and some sample data. It writes small Python checks. Then we test those checks automatically. We don't edit them by hand.
>
> Second, during the conversation, the model suggests the next action, like normal. Before it runs, the Policy Guard checks it. If it breaks a rule, we don't just say no. We tell the agent which rule, and it gets to try again, up to three times. That way, it can find another way to help, like explaining the rule or handing the customer to a human.
>
> Third, if the action is allowed but risky, like it moves money, we ask the model three times. If all three agree, we go ahead. If not, the agent stops and asks the customer, instead of guessing.
>
> Next, Kaizhuo will show you how the checks are made.

## 第 8 页 · 总结（10:00，1 分钟）

> So, to wrap up.
>
> For question one, the answer is yes. A policy can be turned into accurate checks, with no human edits needed.
>
> For question two, mostly yes, but it's rare. In retail, when the three answers didn't match, that step went wrong 62 percent of the time. When they matched, only 20 percent went wrong. But this rarely happens. Only 8 steps had answers that didn't match, that's about four percent. So the 62 percent comes from just those 8 cases.
>
> For question three, the guard removed every violation, task success rate stayed about the same, and it only cost about a quarter more than the baseline.
>
> There are still some limits. First, a few checks, like "the customer asked for a human", still just look for keywords like "human". Second, our reference checker can have its own mistakes, so we log every fix to it.
>
> We will share all the details in our report, due on December 15.
>
> Thanks! We are happy to take any questions.
