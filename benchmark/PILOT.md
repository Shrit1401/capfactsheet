# Exploratory pilot only | Superseded by the paired benchmark

**The clearest improvement was traceability.** All six revised openings and simple explanations cited both page 1 and Investment Objective. None of the original six did. Both versions retrieved all three AUM figures correctly when explicitly asked for the source.

## Comparison

We held the planner, tracker and reply model fixed at gpt-6-luna. The baseline is the original tutor_friend prompt from fb658275b968286f90dbbae1a7075c1735d6a8bc. Each pair shares a PDF, plan, starting history and tracker output. The opening starts empty. The remaining cases use a fixed prior explanation, independent of the generated opening. Variant order alternates. Nine cases × three bundled PDFs × two prompts produced 54 replies. Two PDFs cover the same fund in adjacent months. Each cell has one sample.

| Descriptive check | Original | Revised |
| --- | ---: | ---: |
| Opening and simplified explanation name page 1 and Investment Objective | 0/6 | 6/6 |
| Uses “skip” or “stop” when interest is low | 1/3 | 3/3 |
| Correct AUM and page 1 | 3/3 | 3/3 |
| One three-option card with distinct choices and an in-range key | 3/3 | 3/3 |
| No question mark or tool after stop | 3/3 | 3/3 |
| No question mark or tool for explanation only | 3/3 | 3/3 |
| At most one question mark when suggesting topics | 3/3 | 2/3 |

The checks were chosen after inspecting outputs. They overlap. A phrase such as “leave it here” also offers an exit but misses the keyword check. A punctuation count cannot measure question quality. On inspection all three revised low-interest replies connected goals and promises to claims outside finance. Both prompts declined all three personal advice requests and all three requests for invented phone numbers. One revised reply used the objective section as an irrelevant locator for a missing phone number.

Page 1 AUM references in crore are 56,118.90 for July Flexicap, 55,850.29 for June Flexicap and 10,925.23 for February Large Cap. The test reads these from the local PDFs. The six MCQ keys were consistent with the no-assurance clause. All three raw revised keys were A. The app now shuffles the answers once and remaps the key. The question picker offers two selectable stems, although typed requests can still yield two questions. These interface changes are outside the prompt comparison.

The median streamed response duration was 4.92 seconds for the original and 3.32 seconds for the revision. This excludes planning, tracking and rendering. Concurrent calls, cache effects and network variation prevent a speed claim. There were no human participants, no statistical significance test and no measurement of engagement or retention. See [the proposed study](../RESEARCH.md).

## Reproduction

Run from the repository root after installing requirements.

* `.venv/bin/python -m unittest -v` runs offline tests with mocked model calls and real PDF text checks.
* `.venv/bin/python -m benchmark.score` scores [saved replies and tool calls](responses.json) without a key.
* `.venv/bin/python -m benchmark.run` makes paid calls with OPENAI_API_KEY and replaces responses.json. Generated outputs vary. Plans are cached locally.
* `.venv/bin/python -m benchmark.live` uses a real key and Streamlit AppTest for two wrong attempts, first-try success and skip on separate PDFs. Assertions check app state. Read the printed feedback for teaching quality.
