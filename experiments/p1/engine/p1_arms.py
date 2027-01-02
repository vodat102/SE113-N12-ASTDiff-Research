"""P1 arm definitions. Only the selected context and immediately preceding response enter a prompt."""
from pathlib import Path

P = Path(__file__).parent / 'prompts/p0'
BASE, STYLE = [(P / name).read_text(encoding='utf8').strip() for name in ('test_base.txt','anti_smell.txt')]
ARM = {'A':('direct',), 'B':('direct',), 'C':('direct',),
       'D':('rationale','guided'), 'E':('rationale','guided'), 'F':('rationale','guided'),
       'G':('draft','review')}
RATIONALE = """For {entry}, infer the behavioral difference. Give a concise table of claims.
For each claim give its ID, concrete input, predicted Before and After outputs, and uncertainty.
Include a boundary and stable case. Distinguish observations from hypotheses.
Do not write tests or quote source code. Use only the supplied context."""
REVIEW = """Check the draft against the supplied source. Correct its calls, expected values,
boundary coverage and format as needed. Return only the final Python test block.
You have no execution results. Do not describe your review."""

def context(row, arm):
    if arm not in ARM:
        raise ValueError(arm)
    s = 'Before module:\n'+row['before_code']+'\nAfter module:\n'+row['after_code']
    if arm in 'BE':
        s += '\nUnified diff:\n'+row['line_diff']
    if arm in 'CF':
        s += '\nStructural diff:\n'+row['delta_ast']
    return s

def render(row, arm, step, previous=None):
    mode = ARM[arm][step]
    if bool(step) != bool(previous):
        raise ValueError('Missing intermediate response or unexpected cross-stage context')
    x = context(row, arm)
    if mode == 'rationale':
        return RATIONALE.format(entry=row['entry'])+'\n\n'+x
    if mode=='guided':
        x+='\nBehavioral claims (unverified):\n'+previous
    if mode=='review':
        x+='\nDraft under review:\n'+previous+'\n'+REVIEW
    return BASE.format(entry=row['entry'],context=x,rules=STYLE)
