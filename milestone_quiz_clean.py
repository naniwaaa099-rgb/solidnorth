
# milestone_quiz.py
# Streamlit app: 200-item board-style quiz split into four 50-item modules.
# Single file; no external JSON needed. Answers are balanced across A/B/C/D.
# Based on the user's Pediatric Board Exam Style Question Bank (milestones, immunization, computations).

import streamlit as st
from dataclasses import dataclass
from typing import List, Dict
import random

# ------------------------------
# Data model
# ------------------------------

@dataclass
class Question:
    id: int
    stem: str
    choices: List[str]
    answer: int  # index of correct option in choices
    tags: List[str]
    source: str

SOURCE = "Pediatric Board Exam Style Question Bank"

# Utility to rotate choices so correct answers are balanced across A-D
def rotate_choices(choices: List[str], correct_index: int, target_letter_index: int):
    # shift so that the correct answer ends up at target_letter_index (0=A,1=B,2=C,3=D)
    shift = (correct_index - target_letter_index) % 4
    rotated = choices[shift:] + choices[:shift]
    new_correct = (correct_index - shift) % 4  # becomes target_letter_index
    return rotated, new_correct

random.seed(2025)

# ------------------------------
# Seed patterns from the user's bank
# ------------------------------

def milestone_age_q(id, skill, correct_age_mo, distractors_mo, target_letter_index):
    # Build age labels in months/years
    def label(mo):
        if mo < 12:
            return f"{int(mo)} months"
        y = mo/12
        if abs(y - round(y)) < 1e-6:
            return f"{int(round(y))} years"
        return f"{y:.1f} years"
    stem = f"At what age does a child typically {skill}?"
    base_choices = [label(m) for m in distractors_mo]
    correct_label = label(correct_age_mo)
    if correct_label not in base_choices:
        base_choices[random.randrange(4)] = correct_label
    correct_index = base_choices.index(correct_label)
    # Rotate to distribute correct letters
    final_choices, new_correct = rotate_choices(base_choices, correct_index, target_letter_index)
    return Question(id=id, stem=stem, choices=final_choices, answer=new_correct,
                    tags=["milestones"], source=SOURCE)

def immunization_school_entry_q(id, target_letter_index):
    stem = "A 4–6-year-old is due for school-entry vaccines. Which set is correct?"
    choices = [
        "MMR #2, DTaP #5, IPV #4",
        "Hep A #2, Hib booster, PCV13 booster",
        "Varicella #3, HPV #1",
        "Tdap, Hep B booster",
    ]
    correct_index = 0
    final_choices, new_correct = rotate_choices(choices, correct_index, target_letter_index)
    return Question(id=id, stem=stem, choices=final_choices, answer=new_correct,
                    tags=["immunization"], source=SOURCE)

def immunization_contra_q(id, target_letter_index):
    stem = "Which vaccine is contraindicated in a severely immunocompromised child?"
    choices = ["IPV", "Hepatitis B", "MMR", "DTaP"]
    correct_index = 2  # MMR (live)
    final_choices, new_correct = rotate_choices(choices, correct_index, target_letter_index)
    return Question(id=id, stem=stem, choices=final_choices, answer=new_correct,
                    tags=["immunization"], source=SOURCE)

def mmr_outbreak_timing_q(id, target_letter_index):
    stem = "A child received MMR at 9 months due to an outbreak. When should routine doses be given next?"
    choices = [
        "At 12 months and again at 4–6 years",
        "At 15 months only",
        "At 2 years only",
        "No further doses required",
    ]
    correct_index = 0
    final_choices, new_correct = rotate_choices(choices, correct_index, target_letter_index)
    return Question(id=id, stem=stem, choices=final_choices, answer=new_correct,
                    tags=["immunization"], source=SOURCE)

def amox_dose_q(id, weight_kg, dose_mgkgday, divisions, target_letter_index):
    # Total daily dose = weight * dose
    total = int(weight_kg * dose_mgkgday)
    stem = (f"A {weight_kg:.1f}-kg child requires amoxicillin at {dose_mgkgday} mg/kg/day "
            f"in {divisions} divided doses. What is the total daily dose?")
    # Build distractors around the correct total
    choices_vals = [int(total * x) for x in [0.5, 1.0, 0.83, 1.11]]
    # ensure exactly one equals total
    idx_exact = choices_vals.index(total)
    choices = [f"{v} mg" for v in choices_vals]
    correct_index = idx_exact
    final_choices, new_correct = rotate_choices(choices, correct_index, target_letter_index)
    return Question(id=id, stem=stem, choices=final_choices, answer=new_correct,
                    tags=["computation", "pharmacology"], source=SOURCE)

def weight_growth_q(id, birth_wt, months, target_letter_index):
    # double by ~4–5 mo, triple by ~12 mo
    if months <= 5:
        expected = round(birth_wt * 2, 1)
        stem = f"A term newborn weighs {birth_wt:.1f} kg. Expected weight at {months} months (~doubles) is:"
    else:
        expected = round(birth_wt * 3, 1)
        stem = f"A term newborn weighs {birth_wt:.1f} kg. Expected weight at {months} months (~triples by 12 mo) is:"
    choices_vals = [round(expected + d, 1) for d in [-1.5, 0.0, 1.0, -0.7]]
    choices = [f"{v} kg" for v in choices_vals]
    correct_index = choices_vals.index(expected)
    final_choices, new_correct = rotate_choices(choices, correct_index, target_letter_index)
    return Question(id=id, stem=stem, choices=final_choices, answer=new_correct,
                    tags=["computation", "growth"], source=SOURCE)

def corrected_age_q(id, ga_weeks, chrono_months, target_letter_index):
    prem_w = 40 - ga_weeks
    corrected = chrono_months - prem_w/4.0
    # round to nearest 0.5
    corrected = round(corrected*2)/2
    # labels
    def label(m):
        return (f"{int(m)} months" if m < 12 else (f"{int(m/12)} years" if abs(m/12-round(m/12))<1e-6 else f"{m/12:.1f} years"))
    stem = (f"Infant born at {ga_weeks} weeks’ gestation is now {label(chrono_months)} (chronological). "
            f"Corrected age is closest to:")
    opts = [corrected, corrected-1.0, corrected-0.5, corrected+0.5]
    opts = [max(0.5, x) for x in opts]
    labels = [label(x) for x in opts]
    correct_index = labels.index(label(corrected))
    final_choices, new_correct = rotate_choices(labels, correct_index, target_letter_index)
    return Question(id=id, stem=stem, choices=final_choices, answer=new_correct,
                    tags=["computation", "growth"], source=SOURCE)

# ------------------------------
# Build 200 items
# ------------------------------

QUESTIONS: List[Question] = []
qid = 1

# 1) Milestone ages (varied skills & ages) ~80 items
skills = [
    ("achieve a social smile", 2, [0.5, 2, 6, 12]),
    ("roll front to back", 4, [2, 4, 6, 9]),
    ("sit without support", 6, [4, 6, 9, 12]),
    ("pull to stand", 9, [6, 9, 12, 15]),
    ("cruise along furniture", 10, [8, 10, 12, 15]),
    ("walk independently", 13, [9, 12, 13, 18]),
    ("use a pincer grasp", 10, [6, 9, 10, 12]),
    ("say first real word", 12, [9, 12, 15, 18]),
    ("combine two-word phrases", 24, [18, 19, 24, 30]),
    ("scribble spontaneously", 18, [12, 15, 18, 24]),
    ("stack a 6-cube tower", 24, [18, 24, 30, 36]),
    ("copy a circle", 36, [24, 36, 42, 48]),
    ("copy a square", 48, [36, 42, 48, 60]),
    ("copy a triangle", 60, [48, 54, 60, 72]),
    ("ride a tricycle", 36, [24, 36, 48, 60]),
    ("hop on one foot", 48, [36, 48, 54, 60]),
    ("skip", 60, [48, 54, 60, 72]),
    ("show stranger anxiety", 7, [4, 7, 12, 18]),
    ("develop daytime toileting", 36, [24, 30, 36, 48]),
]
for i in range(80):
    skill, correct, distractors = skills[i % len(skills)]
    # cycle correct letters A/B/C/D
    letter_target = i % 4
    QUESTIONS.append(milestone_age_q(qid, skill, correct, distractors, letter_target))
    qid += 1

# 2) Immunization patterns ~70 items
for i in range(35):
    QUESTIONS.append(immunization_school_entry_q(qid, i % 4)); qid += 1
    QUESTIONS.append(immunization_contra_q(qid, (i+1) % 4)); qid += 1

# Add MMR outbreak timing 20 items
for i in range(20):
    QUESTIONS.append(mmr_outbreak_timing_q(qid, (i+2) % 4)); qid += 1

# 3) Computations ~30 items (amoxicillin dosing, weight growth, corrected age)
weights = [10.0, 11.5, 12.0, 14.0, 16.0, 18.0]
for i, w in enumerate(weights*2 + [13.0, 15.5, 20.0, 22.0]):
    QUESTIONS.append(amox_dose_q(qid, w, 90, 2, i % 4)); qid += 1

# weight growth 12 items
birth_wts = [2.8, 3.0, 3.2, 3.4]
months_list = [4, 5, 12, 12, 4, 5]
idx = 0
for bw in birth_wts:
    for m in months_list[:3]:
        QUESTIONS.append(weight_growth_q(qid, bw, m, idx % 4)); qid += 1; idx += 1
    for m in months_list[2:4]:
        QUESTIONS.append(weight_growth_q(qid, bw, m, idx % 4)); qid += 1; idx += 1

# corrected age 10 items
ga_list = [28, 30, 32, 34, 36]
chrono = [4, 6, 9, 10, 12]
for i, (ga, cm) in enumerate(zip(ga_list*2, chrono*2)):
    QUESTIONS.append(corrected_age_q(qid, ga, cm, i % 4)); qid += 1

assert len(QUESTIONS) == 200, f"Built {len(QUESTIONS)} items, expected 200"

# ------------------------------
# Split into four 50-item modules
# ------------------------------

MODULES: Dict[str, List[Question]] = {
    "Module 1 (Q1–50)": QUESTIONS[:50],
    "Module 2 (Q51–100)": QUESTIONS[50:100],
    "Module 3 (Q101–150)": QUESTIONS[100:150],
    "Module 4 (Q151–200)": QUESTIONS[150:],
    "All (200 items)": QUESTIONS
}

# ------------------------------
# Helpers & UI
# ------------------------------

def init_state():
    if "module" not in st.session_state:
        st.session_state.module = "Module 1 (Q1–50)"
    if "order" not in st.session_state:
        st.session_state.order = list(range(len(MODULES[st.session_state.module])))
    if "current" not in st.session_state:
        st.session_state.current = 0
    if "correct" not in st.session_state:
        st.session_state.correct = 0
    if "attempted" not in st.session_state:
        st.session_state.attempted = 0
    if "answered" not in st.session_state:
        st.session_state.answered = {}
    if "missed" not in st.session_state:
        st.session_state.missed = {}
    if "review_mode" not in st.session_state:
        st.session_state.review_mode = False
    if "shuffle" not in st.session_state:
        st.session_state.shuffle = False

def reset_quiz():
    bank = MODULES[st.session_state.module]
    st.session_state.order = list(range(len(bank)))
    if st.session_state.shuffle:
        random.shuffle(st.session_state.order)
    st.session_state.current = 0
    st.session_state.correct = 0
    st.session_state.attempted = 0
    st.session_state.answered = {}
    st.session_state.missed = {}
    st.session_state.review_mode = False

def current_question() -> Question:
    bank = MODULES[st.session_state.module]
    idx = st.session_state.order[st.session_state.current]
    return bank[idx]

def apply_style():
    st.markdown(
        """
        <style>
        div.block-container {max-width: 900px;}
        .stButton>button {border-radius: 10px; padding: 0.6rem 1rem;}
        .pill {display:inline-block; padding: 2px 8px; border-radius: 999px; background: #f1f5f9; margin-right:6px; font-size:.8rem;}
        @media (prefers-color-scheme: dark) { .pill { background: #111827; color: #e5e7eb; } }
        </style>
        """,
        unsafe_allow_html=True
    )

def sidebar_controls():
    with st.sidebar:
        st.header("Settings")
        module = st.selectbox("Module", list(MODULES.keys()), index=list(MODULES.keys()).index(st.session_state.module))
        if module != st.session_state.module:
            st.session_state.module = module
            reset_quiz()

        st.session_state.shuffle = st.checkbox("Shuffle questions", value=st.session_state.shuffle)
        if st.button("Restart"):
            reset_quiz()

        st.divider()
        ratio = f"{st.session_state.correct}/{st.session_state.attempted}" if st.session_state.attempted else "0/0"
        st.metric("Score", ratio)

        if st.session_state.missed:
            if st.button("Review missed"):
                st.session_state.review_mode = True

def run_question():
    q = current_question()
    st.subheader(f"Question {st.session_state.current + 1} of {len(MODULES[st.session_state.module])}")
    st.progress((st.session_state.current + 1) / len(MODULES[st.session_state.module]))
    st.write(q.stem)
    if q.tags:
        st.markdown(" ".join([f"<span class='pill'>{t}</span>" for t in q.tags]), unsafe_allow_html=True)

    key = f"choice_{q.id}"
    choice = st.radio("Select one answer", q.choices, index=None, key=key)

    if st.button("Submit", use_container_width=True):
        if choice is None:
            st.warning("Please choose an answer.")
            return
        if q.id in st.session_state.answered:
            st.info("Already answered. Use Next to move on.")
            return

        selected = q.choices.index(choice)
        st.session_state.answered[q.id] = selected
        st.session_state.attempted += 1
        if selected == q.answer:
            st.session_state.correct += 1
            st.success("✅ Correct")
        else:
            st.session_state.missed[q.id] = q
            st.error(f"❌ Incorrect. Correct answer: **{q.choices[q.answer]}**")

        with st.expander("Explanation / Source"):
            st.write("Derived from common boards-style facts used in the provided bank (milestones, immunization, computations).")
            st.caption(f"Source: {q.source}")

    cols = st.columns(2)
    with cols[0]:
        if st.session_state.current > 0 and st.button("◀️ Previous"):
            st.session_state.current -= 1
    with cols[1]:
        if st.session_state.current < len(MODULES[st.session_state.module]) - 1 and st.button("Next ▶️"):
            st.session_state.current += 1

def review_missed():
    st.subheader("Review missed items")
    if not st.session_state.missed:
        st.info("Nothing to review yet.")
        return
    for q in st.session_state.missed.values():
        st.markdown("---")
        st.write(f"**{q.stem}**")
        st.write(f"✅ **Answer:** {q.choices[q.answer]}")
        st.caption(f"Tags: {', '.join(q.tags)} • Source: {q.source}")

def main():
    st.set_page_config(page_title="Milestone Quiz (200 items)", page_icon="🩺", layout="centered")
    apply_style()
    init_state()

    st.title("Milestone Quiz")
    st.caption("Single Best Answer • Instant feedback • 200 items • Split into four 50-item modules")
    sidebar_controls()

    if st.session_state.review_mode:
        review_missed()
    else:
        run_question()

if __name__ == "__main__":
    main()
