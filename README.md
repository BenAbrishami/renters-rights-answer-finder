# Renters' Rights Answer Finder

**Question:** the renting rules in England changed on 1 May 2026. Can a small program point landlords and tenants to the right official passage, and admit when it can't?

**Answer:** it shows the right passage in its top three for 17 of 24 questions it had never seen. When it is confident enough to answer, that rises to 17 of 20. It turned away all 4 off-topic questions.

## Why I built it

I work in lettings in North London. The new rules touch everyday questions about pets, notice, deposits and rent increases. I wanted answers that come from the official text with a link, not from a chatbot's memory.

## Results

| | Right passage first | Right passage in top three | Off-topic questions refused |
|---|---|---|---|
| Plain keyword search | 12 of 24 | 17 of 24 | 0 of 4 |
| Final version | 12 of 24 | 17 of 24 | 4 of 4 |

These are the 28 held-back questions, scored after the settings were fixed. Another 28 practice questions were used to build it, where the final version scored 17 of 24 against 15 for plain keywords.

**What I learned:** on new questions, my extra ranking work did not find more right answers than plain keywords. The useful gain was knowing when not to answer. I also tried a small word-meaning model on the practice questions. It did not help enough to be worth the extra size, so I left it out.

## Try it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
rraf "My tenant wants a dog. How long do I have to reply?"
rraf --score
```

No account, key or internet connection is needed once it is installed.

## How it works

1. 13 GOV.UK guides were split into 339 passages, each with its own link.
2. Each question is ranked against them with BM25, a standard keyword method, with a little extra weight for headings.
3. A short word list links everyday words to official ones, such as "dog" to "pet".
4. If the best score is too low, it says it can't find a clear answer.

## Where it fails

- Questions that share few words with the guidance. "Is it legal to turn down families with kids?" is missed, because the guidance says "children" and "discrimination".
- Short questions made of common words. "How much notice does my tenant have to give" is turned away, although the guidance answers it.
- Several guides overlap, so the landlord version may appear when a tenant asks.
- The set of 56 questions is small, and I marked the right passages with the same help described below. Treat the scores as a guide.

## Next

- Ask colleagues for real questions and mark those instead.
- Test a stronger language model against the same held-back questions.

## Sources

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The passages were copied from GOV.UK on 27 December 2026 and will go out of date. Always check the linked page. This is a learning project, not legal advice.

## How it was made

The first version was drafted with Claude, including the code, the questions and the marking. My part so far is the problem and the lettings knowledge behind it. I will update this line as I extend it.
