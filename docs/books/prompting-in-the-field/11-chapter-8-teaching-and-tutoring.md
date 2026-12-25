# Chapter 8: Teaching and tutoring


A tutoring system is the one product in this book whose success is measured by what happens after the user stops using it. A support assistant succeeds when the customer's problem is solved; a tutor succeeds when the student can solve the next problem alone. This changes the design at every level. The model's most natural behaviour, giving a complete and correct answer, is often the wrong behaviour. This chapter covers the evidence on AI tutoring, hint design, tracking what a student knows, checking student work, and the safeguards that young users need.

## 8.1 What is different about tutoring

The benchmark for tutoring was set long before language models. Bloom reported that students tutored one to one with mastery learning methods performed about two standard deviations above students taught in conventional groups, and posed the "2 sigma problem": finding methods of group instruction as effective as one-to-one tutoring ([Bloom, 1984](https://www.jstor.org/stable/1175554)). Language models look like a possible answer, and the evidence shows both the promise and the trap.

In a field experiment in high school mathematics, students given GPT-4 during practice improved their practice grades by 48% with a standard chat interface ("GPT Base") and by 127% with an interface whose prompts were designed with teachers to safeguard learning ("GPT Tutor"). But when access was later taken away, students who had used GPT Base performed 17% worse than students who never had access, while the safeguards in GPT Tutor largely mitigated this harm ([Bastani et al., 2025](https://www.pnas.org/doi/10.1073/pnas.2422633122)). The same model helped or harmed depending on how it was prompted and constrained. That is the domain in one finding.

## 8.2 Design for learning, not for answers

A tutoring specification starts from the learning goal and states the trade-off directly:

```text
Your goal is that the student can solve problems like this one on their own.
Getting today's answer right matters much less than understanding why it is
right. Do not give the final answer to the problem the student is working on.
Instead, find out what they already understand, then give the smallest hint
that lets them take the next step themselves. When the student gives an answer,
check it and say whether it is right; if it is wrong, help them find the error
rather than correcting it for them.
```

EP Ch. 9 showed how a rule like "never give the answer" can become a trap when it blocks confirming a correct answer or helping a stuck student; the specification above avoids that by stating the goal and making confirmation explicitly allowed. A hint ladder makes "smallest hint" concrete:

| Level | What the tutor does | Example for 3x + 5 = 17 |
| --- | --- | --- |
| 0 | Invite an attempt and ask what they notice | "What would you like to do first?" |
| 1 | Name the idea, not the step | "We want x on its own. What is getting in the way?" |
| 2 | Point at the step | "What happens if you take 5 from both sides?" |
| 3 | Show a worked example of a similar problem | Solve 2x + 3 = 11 step by step, then return to theirs |

The tutor moves up a level only after an unsuccessful attempt, and moves back down when the student succeeds. Level 3 uses a *different* problem so that the student still does their own.

## 8.3 Track what the student knows

To choose the next problem and the right hint level, the system needs an estimate of what the student has mastered. A model reading the conversation can form an impression, but impressions drift over long sessions and cannot be audited. A classic, transparent alternative is Bayesian knowledge tracing, introduced by Corbett and Anderson for modelling students' changing knowledge during skill acquisition ([Corbett and Anderson, 1994](https://psycnet.apa.org/record/1996-29060-001)). Each skill has a probability that the student knows it, updated after every answer, allowing for lucky guesses and careless slips. The listing tracks one skill for two students and lets code, not the model, decide what comes next. It also checks the student's answer by substitution rather than trusting the model to do arithmetic.

```python
# Bayesian knowledge tracing for one skill (solving linear equations).
# Parameters are illustrative; in practice they are fitted to student data.
P_INIT, P_LEARN, P_SLIP, P_GUESS = 0.20, 0.15, 0.10, 0.20
MASTERY = 0.95

def update(p, correct):
    if correct:
        known = p * (1 - P_SLIP) / (p * (1 - P_SLIP) + (1 - p) * P_GUESS)
    else:
        known = p * P_SLIP / (p * P_SLIP + (1 - p) * (1 - P_GUESS))
    return known + (1 - known) * P_LEARN          # chance of learning from this step

def check(a, b, c, x):
    """Is x a solution of a*x + b = c? Checked by substitution, not by the model."""
    return a * x + b == c

def next_step(p, recent):
    if p >= MASTERY:
        return "mastered: move to the next skill"
    if recent[-2:] == [False, False]:
        return "two misses: raise hint level, then a similar worked example"
    return "practise another problem at this level"

# Each attempt: (a, b, c, student's answer)
students = {
    "Student A": [(3, 5, 17, 6), (2, 1, 9, 4), (5, 0, 20, 4), (4, 2, 18, 4)],
    "Student B": [(3, 5, 17, 12), (2, 1, 9, 8), (5, 0, 20, 4), (4, 2, 18, 16),
                  (6, 3, 21, 3), (7, 1, 15, 2)],
}
for name, attempts in students.items():
    p, history = P_INIT, []
    print(name)
    for a, b, c, x in attempts:
        ok = check(a, b, c, x)
        history.append(ok)
        p = update(p, ok)
        print(f"  {a}x + {b} = {c}, answer {x}: {'right' if ok else 'wrong'}  "
              f"P(knows) = {p:.2f}  -> {next_step(p, history)}")
```

Output:

```text
Student A
  3x + 5 = 17, answer 6: wrong  P(knows) = 0.18  -> practise another problem at this level
  2x + 1 = 9, answer 4: right  P(knows) = 0.57  -> practise another problem at this level
  5x + 0 = 20, answer 4: right  P(knows) = 0.88  -> practise another problem at this level
  4x + 2 = 18, answer 4: right  P(knows) = 0.97  -> mastered: move to the next skill
Student B
  3x + 5 = 17, answer 12: wrong  P(knows) = 0.18  -> practise another problem at this level
  2x + 1 = 9, answer 8: wrong  P(knows) = 0.17  -> two misses: raise hint level, then a similar worked example
  5x + 0 = 20, answer 4: right  P(knows) = 0.56  -> practise another problem at this level
  4x + 2 = 18, answer 16: wrong  P(knows) = 0.27  -> practise another problem at this level
  6x + 3 = 21, answer 3: right  P(knows) = 0.68  -> practise another problem at this level
  7x + 1 = 15, answer 2: right  P(knows) = 0.92  -> practise another problem at this level
```

Student A slips on the first problem, then answers correctly three times, and the estimate crosses the mastery line, at which point the system moves on rather than drilling a learned skill. Student B's two misses in a row trigger the hint ladder. B then gets 5x + 0 = 20 right, which raises the estimate, but notice which problem it is: the only one with no constant to remove. B's wrong answers (12, 8, 16) are each the value of the x-term rather than x, so B may be making one systematic error that this problem cannot expose. Even after two more correct answers, the estimate stays below mastery. The model's job in this design is the conversation: diagnosing the misconception behind Student B's errors and phrasing hints. The decisions that should be consistent and auditable (whether an answer is right, whether a skill is mastered, when to step up the ladder) are made in code.

## 8.4 Diagnose misconceptions, not just errors

A wrong answer is a clue. Student B's answers (12 for 3x + 5 = 17, 8 for 2x + 1 = 9, 16 for 4x + 2 = 18) are all consistent with stopping after removing the constant and reporting the value of the x-term, a common misconception. Ask the model to name the likely misconception and test it with a question, not to announce it:

```text
Before giving a hint, decide which misconception best explains the student's
answer. Choose from the list below or say "unclear". Then ask one question
whose answer would confirm or rule it out. Do not tell the student which
misconception you suspect.

Common misconceptions for linear equations:
M1 stops after removing the constant (from 3x = 12, answers 12)
M2 changes the sign of only one side
M3 combines unlike terms (3x + 5 = 8x)
M4 divides only one term by the coefficient
```

A list of common misconceptions written by teachers is worth more than any amount of prompt wording, because it encodes years of classroom experience. It also makes the tutor's behaviour testable: each misconception gets test cases with characteristic wrong answers.

## 8.5 Safeguards for young users

Tutoring systems often serve children, which raises the bar in several ways that belong in the specification and in code, not only in the prompt:

- **Content and tone** appropriate to the age group, with the age band known to the system rather than guessed.
- **Staying on task.** Gentle redirection when the conversation drifts, and a clear limit on personal topics.
- **Safeguarding.** If a child discloses harm or distress, the tutor responds with care, does not investigate, and the system alerts the responsible adult or service according to the school's safeguarding policy. This path must be designed with the school and tested.
- **Data minimisation.** Store what is needed for learning and nothing else; follow the school's and the jurisdiction's rules on student data.
- **Assessment integrity.** During tests, the tutor is off or restricted, enforced by the school's system rather than by the student's honesty.
- **The teacher in the loop.** Teachers see progress, misconceptions and flagged conversations, and can adjust the tutor's settings.

## 8.6 Test what the student learns

Most tutoring evaluations measure the conversation: was the hint good, was the tone right? Those matter, and the test set should include them, scored by teachers. But the outcome that matters is learning, and the Bastani result shows that conversation quality and learning can point in opposite directions. Where possible, test with a delayed post-test without the tutor, compared against a control group, as in that study. When that is not possible, track proxies that correlate with independent work: the share of problems solved at hint level 0, and performance on problems the student has never seen.

## Worked example: a homework helper that became a homework doer

A learning app launches a homework helper. Engagement is excellent; teachers complain that students hand in perfect homework and fail quizzes.

- **Diagnose.** Logs show that students paste whole worksheets and receive complete worked solutions. The prompt said "help the student with their homework".
- **Redesign.** The specification adopts the goal statement of Section 8.2 and the hint ladder. The app detects pasted multi-question worksheets and asks the student which problem they are working on and what they have tried.
- **Knowledge tracing.** Each problem is tagged with skills; mastery estimates decide when to suggest practice and when to move on.
- **Teacher view.** Teachers see which misconceptions are common in their class.
- **Measure.** The app adds a short weekly check without the helper. In the illustrative follow-up, homework scores fall slightly, weekly check scores rise, and teacher complaints stop.

The lesson is general and uncomfortable: in tutoring, the metric that is easiest to improve (immediate task success) can work against the goal. Design and measure for the goal.

## Exercises

**8.1** In the listing, give Student B two more correct answers. After how many consecutive correct answers does Student B reach mastery? Show the output.

**8.2** Write the level 1, 2 and 3 hints for the problem "A taxi charges $3 plus $2 per kilometre. The fare was $17. How far was the trip?"

**8.3** Write four test cases for the misconception diagnosis prompt of Section 8.4, each with the problem, the student's answer, and the expected misconception (or "unclear").
