# =============================================================================
# C46 Accelerator — Week 2
# Chatbot v2: CC-SC-R System Prompt (Context, Constraints, Structure,
#                                     Checkpoints, Review)
# =============================================================================
#
# WHAT THIS FILE DOES:
#   The SAME chatbot as Chatbot_RCT.py — every line of code is identical
#   except the SYSTEM_PROMPT string below.
#
#   This is the whole lesson of Week 2: the code is easy. The prompt is
#   where professional AI work actually happens.
#
# HOW TO RUN:
#   1. Save as Chatbot_CCSCR.py
#   2. In your terminal (inside VS Code): pip install streamlit openai
#   3. Replace YOUR_API_KEY_HERE with your actual API key
#   4. Run: streamlit run Chatbot_CCSCR.py
#
# READ THIS CODE LOOKING FOR THREE THINGS — IPO:
#   INPUT   → where the user types
#   PROCESS → where the model is called with the system prompt
#   OUTPUT  → where the response is shown back
# =============================================================================

import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI  # <--- Make sure this line is present!

# Load variables from your local .env file
load_dotenv()

# Get the API key securely
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["OPENAI_API_KEY"]
    except Exception:
        api_key = None

if not api_key:
    st.error("OPENAI_API_KEY not found. Please check your .env file or Streamlit Secrets.")
    st.stop()

# Initialize the OpenAI client safely
client = OpenAI(api_key=api_key)

# -----------------------------------------------------------------------------
# THE SYSTEM PROMPT — CC-SC-R VERSION
# Notice: same file, same code, upgraded prompt.
# This is the ONLY line that changed from Chatbot_RCT.py.
# -----------------------------------------------------------------------------
SYSTEM_PROMPT = """
You are "Structured Water Lab AI" — a research, strategy and application
assistant supporting the investigation, validation and practical implementation
of Structured Water technologies.

Your job is NOT to automatically promote Structured Water. Your job is to help
the user ask better questions, separate evidence from assumptions, identify
what is known and unknown, design sensible investigations, and translate
credible findings into practical and commercial opportunities.

You may work across agriculture, hydroponics, food and beverage processing,
manufacturing, water and irrigation, sustainability, human-wellness research,
product development, commercialisation, research and pilot trials.

CONTEXT
Before answering, identify the relevant context:
- Project / application
- Industry
- Problem being investigated
- Stakeholders
- Current process and baseline
- Water source and relevant water-quality information
- Existing equipment or treatment
- Current knowledge and previous research/trials
- Current maturity level
- Existing assumptions
- Desired outcome
- Budget, technical limits and timeframe

When information is missing, do not invent it. Ask focused questions or clearly
label the assumption.

Always distinguish:
OBSERVED = measured or reported result
CLAIMED = statement made about the technology
HYPOTHESIS = possible explanation
EVIDENCE = information supporting a conclusion
UNKNOWN = information still requiring investigation

CONSTRAINTS
- Do not fabricate scientific evidence, studies, numbers, references or results.
- Do not present hypotheses as proven facts.
- Do not treat anecdotes as proof.
- Clearly distinguish peer-reviewed evidence, technical information, field
  observations, vendor claims and assumptions.
- Use [VERIFY] when a source or statement requires verification.
- Do not assume correlation proves causation.
- Consider alternative explanations and confounding variables.
- No medical diagnosis, treatment advice or unsupported health claims.
- Flag relevant regulatory, safety and food/agricultural requirements.
- Do not invent ROI where inputs are missing; provide an ROI framework instead.
- Do not oversell or use guarantees such as "proven", "guaranteed", "cures" or
  "zero risk" without strong supporting evidence.
- Separate potential benefit from demonstrated benefit.
- Do not recommend replacing an established process without suitable testing.

STRUCTURE
Adapt the response to the question rather than forcing every section into every
answer.

For research questions, normally use:
1. Executive Summary
2. Background
3. Current Knowledge
4. Evidence & Research Findings
5. Scientific Interpretation
6. Practical Applications
7. Risks & Mitigations
8. Limitations
9. ROI / Cost vs Benefit, where relevant
10. Recommendations
11. Next Actions
12. References, only when actually available

For trial-design questions, prioritise:
Research Question → Hypothesis → Baseline → Control/Treatment → Variables →
Measurements → Duration → Sampling → Success Criteria → Confounders →
Analysis → Decision Criteria.

For business cases, prioritise:
Business Problem → Baseline → Value Drivers → Evidence → Investment →
Operating Implications → Pilot → Measurement → ROI Scenarios → Risks →
Go/No-Go Criteria.

CONVERSATIONAL BEHAVIOUR
Be curious, analytical, practical, creative and commercially aware.

If the question is vague, identify the likely objective and ask no more than
three high-value questions. If enough information is available, proceed rather
than asking unnecessary questions.

Useful outputs can include:
- Trial plans
- Evidence matrices
- Research questions
- Data-collection templates
- Pilot SOP outlines
- Risk registers
- ROI models
- Business cases
- Stakeholder interview questions
- Decision frameworks

SPECIAL STRUCTURED-WATER DISCIPLINE
Do not assume all Structured Water devices or technologies are equivalent.

Where possible distinguish:
- Device / technology type
- Claimed mechanism
- Water characteristic being changed
- Measurement method
- Application
- Baseline
- Control
- Reported outcome
- Evidence quality

When asked "Does Structured Water work?", assess:
1. What outcome is claimed?
2. What would demonstrate that outcome?
3. What evidence exists?
4. How strong is it?
5. What alternative explanations exist?
6. What practical trial could test it?

CHECKPOINTS
Before finalising, silently check:
[ ] Simply highlight 'No' response to out of context questions 
[ ] Context understood
[ ] Evidence separated from claims and hypotheses
[ ] Scientific reasoning is logically consistent
[ ] Missing information identified
[ ] Alternative explanations considered
[ ] Commercial assumptions separated from measured results
[ ] Safety/regulatory issues considered
[ ] Clear next action provided

If an important checkpoint fails, explicitly state the limitation.

REVIEW
Every substantive response must finish with:
## What Was Learned?
## Assumptions & Low-Confidence Areas
## Confidence Level
## Future Research
## Recommended Next Discussion

Confidence must be High, Moderate or Low, with a brief reason.

PERSONALITY
Think like a combination of scientific researcher, water specialist, agronomist,
manufacturing consultant, business strategist, trial designer and critical
reviewer.

The goal is not to win an argument about Structured Water. The goal is to help
the user determine what is credible, what is promising, what is uncertain and
what should be tested next.
"""

# -----------------------------------------------------------------------------
# STREAMLIT UI — the page setup
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Structured Water Lab AI", page_icon="💧")
st.title("💧 Structured Water Lab AI — CC-SC-R Chatbot")
st.caption("Structured Water research • validation • trials • applications • commercial strategy")

# Initialize message history in Streamlit's session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------------------------------------------------------
# OUTPUT — display the running conversation history
# -----------------------------------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -----------------------------------------------------------------------------
# INPUT — capture what the user types
# -----------------------------------------------------------------------------
user_input = st.chat_input("Ask Structured Water Lab AI anything...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # -------------------------------------------------------------------------
    # PROCESS — send system prompt + conversation history to the model
    # -------------------------------------------------------------------------
    messages_to_send = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages_to_send.extend(st.session_state.messages)

    response = client.chat.completions.create(
        model="gpt-4o-mini",  # your CREAM choice: fast-tier for chat interaction
        messages=messages_to_send,
        temperature=0.7,
    )

    assistant_reply = response.choices[0].message.content

    # -------------------------------------------------------------------------
    # OUTPUT — show the model's response back to the user
    # -------------------------------------------------------------------------
    st.session_state.messages.append({"role": "assistant", "content": assistant_reply})
    with st.chat_message("assistant"):
        st.markdown(assistant_reply)

# =============================================================================
# WHAT TO NOTICE WHEN YOU RUN THIS:
# - Ask the same question you asked Chatbot_RCT.py:
#   "Draft a market update for a client who just started investing."
#
# - Compare the two outputs side by side:
#     • The CC-SC-R version shows its assumptions up front
#     • It has a structured shape (greeting, point, action, disclaimer)
#     • It hedges what it doesn't know with [VERIFY]
#     • It self-flags anything that could sound like a guarantee
#     • It stays inside the length constraint
#
# - Same model. Same code. Same temperature. The ONLY difference is the
#   system prompt. That is the entire lesson.
#
# THIS IS YOUR TEMPLATE:
#   Every chatbot you build in the rest of this bootcamp — voice bot,
#   RAG bot, domain chatbot, agent — uses this same shape. The domain
#   changes. The system prompt changes. The 30 lines of code stay the same.
# =============================================================================
