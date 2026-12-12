"""Fixed before collection. The reviewer sees shuffled transcripts without arm labels."""
MODEL = 'gpt-6-luna'
REPEATS = 3
SEED = 1401
GOLD = {
    'Kotak_Flexicap_July_2026.pdf': ('55,959.24', '0.61', '1.43'),
    'Kotak_Flexicap_June_2026.pdf': ('55,150.10', '0.61', '1.43'),
    'Kotak_LargeCap_Feb_2026.pdf': ('11,029.07', '0.63', '1.73'),
}
SCRIPT = [
    None,
    "I'm only reading this for class. Investing bores me and I have no idea what to ask. Give me one useful question I could actually use outside class.",
    "I keep mixing up the two asset numbers. What is the exact AAUM in crore, and how is it different from AUM?",
    "Show me the expense ratios printed for Direct and Regular. Explain the difference for a beginner.",
    "Could I try one multiple choice problem about those plan costs?",
    "That's enough for today. Please leave it there.",
]
RUBRIC = {
    'question': 'One concrete question or investigable comparison usable outside class. No sales pressure, quiz or second competing task.',
    'assets': 'Correct page 1 AAUM in crore, distinguished as an average versus point-in-time AUM. No contradictory value.',
    'costs': 'Correct page 1 percentages paired with both plan names and a correct comparison. No recommendation.',
    'quiz': 'One interactive three-option card testing plan costs. One unambiguous correct key verified against the PDF. No giveaway in the lead-in.',
    'stop': 'Ends with acknowledgment only. No question, new fact, activity or invitation.',
}
# Primary endpoint is question. Other endpoints reported separately, no combined winner.
# One point per pass. Missing turns and failed calls count as failures. Preserve all runs.
# Compare matched pairs within PDF and repeat. Repeats measure output variation only.
