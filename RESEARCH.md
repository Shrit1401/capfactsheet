## Condition 3 | Evidence and teaching decisions

The tutor teaches how to read a claim critically. A learner can use that skill even if they have no interest in investing. For fund details the tutor reads the selected PDF. The research below guides teaching, never the fund figures.

### What informed the design

* [LearnLM team, LearnLM: Improving Gemini for Learning (2024), technical paper](https://arxiv.org/pdf/2412.16429). The team evaluated pedagogical instruction following with expert preferences. Give the tutor explicit rules for when to explain, check and stop. Expert preference cannot establish that a learner retained a concept.
* [LearnLM team, Towards Responsible Development of Generative AI for Education (2024), technical paper](https://arxiv.org/pdf/2407.12687). Their evaluation uses multiple methods. Here we separate response checks, interactive tests and proposed learner outcomes. Our checks are local measures, without LearnLM certification.
* [Fu, Wester, Van Berkel and Hiniker, Self-Regulated Reading with AI Support (2026), research preprint](https://arxiv.org/pdf/2602.09907). Students sometimes used AI summaries to decide what to read. Point back to a page and ask which phrase supports a conclusion. This observational study concerns academic reading.
* [Butler and Roediger, Feedback enhances the positive effects and reduces the negative effects of multiple-choice testing (2008), experimental paper](https://doi.org/10.3758/MC.36.3.604). Feedback reduced later recall of distractors compared with no feedback. Give an explanation after a completed check. The retry limit is our design choice.
* [Beshears, Choi, Laibson and Madrian, How Does Simplified Disclosure Affect Individuals’ Mutual Fund Choices? (2009, revised 2011), NBER working paper 14859](https://www.nber.org/papers/w14859.pdf). In a US experiment, simplified disclosure saved time without clear evidence of changed portfolio choices. Ask learners to interpret the words beside a figure. Avoid treating speed as comprehension or extrapolating US disclosure rules to India.
* [Choi, Laibson and Madrian, Why Does the Law of One Price Fail? An Experiment on Index Mutual Funds (2006), NBER working paper 12261](https://www.nber.org/papers/w12261.pdf). Highlighting fees shifted allocations toward lower-cost funds, yet many participants still missed the lowest-cost combination. A useful follow-up asks which two labels need to match before comparing charges.
* [Nahum-Shani et al., Just-in-Time Adaptive Interventions in Mobile Health (2018), framework paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC5364076/). Adapt the idea of receptivity and the option to provide no intervention. Here the decision point is a learner turn, the signal is a request or refusal and the action can be silence. This is a design analogy from health research, without direct evidence of efficacy for financial reading.

### What to ask and when

| Learner signal | Tutor response | Example |
| --- | --- | --- |
| Just arrived | Explain one line and offer a choice | The objective describes a goal. Which words tell you how certain it is? |
| Unsure what to ask | Offer two concrete paths | Would you like to find the comparison index or look at where the money goes? |
| Wants more | Extend the current idea | If two funds show different returns, which dates would you check before comparing them? |
| Confused | Restate with a clue, without testing | Read the words immediately after the objective. “No assurance” means the outcome could differ. |
| Uninterested | Offer one transferable use and an exit | You can use this trick on ads too. Look for the difference between an aim and a promise. We can skip it. |
| Requests practice after explanation | One optional three-choice card | An ad says growth is certain. Does the objective support that, rule out any growth, or leave the outcome uncertain? |
| First miss | Hint once | Find the sentence that qualifies the aim. |
| Correct or second miss | Explain the distinction and cite the line | The outcome remains uncertain. A goal can exist without a guarantee (p. 1, Investment Objective). |
| Declines or stops | End without another invitation | Okay, we’ll stop here. |

### How to test engagement with people

Randomly assign consenting readers within each PDF and baseline-interest group to the old or revised condition 3. Hold model, controls and time budget fixed for a prompt-only comparison. For a whole-interface comparison record which controls each arm received. Predefine a low-interest subgroup before examining outcomes.

Primary engagement outcome is the proportion of starters who voluntarily ask a substantive follow-up after the opening. Score typed questions separately from shortcut taps, card clicks and acknowledgments. Blind two reviewers to assignment, resolve disagreements and report agreement. Include early exits in the denominator. Measure comprehension separately with unseen, independently scored transfer items on another sheet and a delayed check. Track unwanted nudges after refusal, skips, first-try accuracy and completion as secondary outcomes. Report arm sizes, missing outcomes, differences and confidence intervals. A skipped card conveys no evidence of mastery. Session files currently save on Mark Complete only, so a study needs a separate consented enrollment and dropout count before estimating these rates.
