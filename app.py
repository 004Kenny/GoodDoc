# app.py — Streamlit Medical Quiz (10 Questions)
# Run: streamlit run app.py

from __future__ import annotations
import time
import random
from typing import List, Dict, Any
import pandas as pd
import streamlit as st

# ----------------------------
# Question bank (10 items)
# ----------------------------
QUESTIONS: List[Dict[str, Any]] = [
    {"id": 1,  "prompt": "What is the largest organ of the human body?",
     "choices": ["Liver", "Skin", "Lungs", "Brain"], "correct_idx": 1,
     "explanation": "The skin is the body’s largest organ by surface area and weight."},
    {"id": 2,  "prompt": "A normal resting adult heart rate is typically:",
     "choices": ["30–50 bpm", "60–100 bpm", "110–140 bpm", "150–180 bpm"], "correct_idx": 1,
     "explanation": "Most healthy adults at rest fall between 60 and 100 beats per minute."},
    {"id": 3,  "prompt": "Which blood type is the universal donor for red blood cells?",
     "choices": ["AB+", "O−", "A−", "B+"], "correct_idx": 1,
     "explanation": "Type O negative lacks A, B, and Rh antigens, so it’s least likely to cause reactions."},
    {"id": 4,  "prompt": "What is the primary function of hemoglobin?",
     "choices": ["Blood clotting", "Carrying oxygen", "Digesting fats", "Fighting infections"], "correct_idx": 1,
     "explanation": "Hemoglobin in red blood cells binds oxygen in the lungs and releases it to tissues."},
    {"id": 5,  "prompt": "Deficiency of which vitamin causes scurvy?",
     "choices": ["Vitamin A", "Vitamin C", "Vitamin D", "Vitamin K"], "correct_idx": 1,
     "explanation": "Vitamin C deficiency impairs collagen synthesis, leading to scurvy."},
    {"id": 6,  "prompt": "First-line treatment class for typical bacterial infections is:",
     "choices": ["Antivirals", "Antibiotics", "Antifungals", "Antipyretics"], "correct_idx": 1,
     "explanation": "Antibiotics are designed to target bacteria (not viruses or fungi)."},
    {"id": 7,  "prompt": "Which organ helps regulate blood sugar by producing insulin?",
     "choices": ["Liver", "Pancreas", "Kidneys", "Thyroid"], "correct_idx": 1,
     "explanation": "Beta cells in the pancreas secrete insulin to lower blood glucose."},
    {"id": 8,  "prompt": "BMI stands for:",
     "choices": ["Basic Metabolic Index", "Body Mass Index", "Body Muscle Indicator", "Basal Mass Indicator"], "correct_idx": 1,
     "explanation": "Body Mass Index relates weight to height as a rough gauge of body fatness."},
    {"id": 9,  "prompt": "The recovery position for an unconscious, breathing adult places them:",
     "choices": ["Flat on their back", "On their side", "Sitting upright", "Face down (prone)"], "correct_idx": 1,
     "explanation": "On their side helps keep the airway clear and reduces aspiration risk."},
    {"id": 10, "prompt": "Influenza (the flu) is caused by a:",
     "choices": ["Bacterium", "Virus", "Parasite", "Fungus"], "correct_idx": 1,
     "explanation": "Influenza is a viral respiratory illness."},
]

# ----------------------------
# Session helpers
# ----------------------------
def init_state():
    if "phase" not in st.session_state:
        st.session_state.phase = "start"  # start | quiz | feedback | results
    if "questions" not in st.session_state:
        st.session_state.questions = QUESTIONS
    if "q_order" not in st.session_state:
        st.session_state.q_order = list(range(len(QUESTIONS)))
    if "a_order" not in st.session_state:
        st.session_state.a_order = {}  # per-question answer order
    if "q_idx" not in st.session_state:
        st.session_state.q_idx = 0
    if "score" not in st.session_state:
        st.session_state.score = 0
    if "answers" not in st.session_state:
        st.session_state.answers = []  # dicts: id, pick_idx, correct_idx, is_correct
    if "timer_on" not in st.session_state:
        st.session_state.timer_on = False
    if "time_per_q" not in st.session_state:
        st.session_state.time_per_q = 25
    if "shuffle_q" not in st.session_state:
        st.session_state.shuffle_q = False
    if "shuffle_a" not in st.session_state:
        st.session_state.shuffle_a = False
    if "auto_next" not in st.session_state:
        st.session_state.auto_next = False
    # deadline fields added when needed

def reset_quiz():
    st.session_state.q_idx = 0
    st.session_state.score = 0
    st.session_state.answers = []
    st.session_state.a_order = {}
    st.session_state.questions = QUESTIONS
    st.session_state.q_order = list(range(len(QUESTIONS)))
    if st.session_state.shuffle_q:
        random.shuffle(st.session_state.q_order)
    # clear any old deadline
    st.session_state.pop("deadline_ts", None)
    st.session_state.pop("deadline_qid", None)

def current_q():
    qi = st.session_state.q_order[st.session_state.q_idx]
    return st.session_state.questions[qi], qi

def build_ans_options(qi: int, q: Dict[str, Any]):
    if qi not in st.session_state.a_order:
        order = list(range(len(q["choices"])))
        if st.session_state.shuffle_a:
            random.shuffle(order)
        st.session_state.a_order[qi] = order
    order = st.session_state.a_order[qi]
    return [(q["choices"][i], i) for i in order]

def set_deadline_for(q_id: int):
    if not st.session_state.timer_on:
        return
    st.session_state.deadline_qid = q_id
    st.session_state.deadline_ts = time.time() + float(st.session_state.time_per_q)

# ----------------------------
# Start Screen
# ----------------------------
def render_start():
    st.title("Medical Knowledge Quiz (10 Questions)")
    st.caption("Quick knowledge check. No pressure—just practice and learn.")

    c1, c2, c3 = st.columns([1,1,1])
    with c1:
        st.session_state.shuffle_q = st.toggle("Shuffle questions", value=st.session_state.shuffle_q)
    with c2:
        st.session_state.shuffle_a = st.toggle("Shuffle answers", value=st.session_state.shuffle_a)
    with c3:
        st.session_state.timer_on = st.toggle("Timer per question", value=st.session_state.timer_on)

    if st.session_state.timer_on:
        st.session_state.time_per_q = st.number_input("Seconds per question", 10, 120, st.session_state.time_per_q, 1)
        st.session_state.auto_next = st.toggle("Auto-advance after feedback", value=st.session_state.auto_next)

    with st.expander("How it works"):
        st.markdown(
            "- You’ll see 10 multiple-choice questions.\n"
            "- Choose an answer and click **Submit**.\n"
            "- You’ll get immediate feedback and can move to the next.\n"
            "- View your score and explanations at the end.\n"
        )

    if st.button("Start Quiz", type="primary", use_container_width=True):
        reset_quiz()
        st.session_state.phase = "quiz"
        st.rerun()

# ----------------------------
# Quiz Screen
# ----------------------------
def render_quiz():
    q, qi = current_q()
    st.markdown(f"**Question {st.session_state.q_idx + 1} of {len(QUESTIONS)}**")
    st.progress(int(100 * st.session_state.q_idx / len(QUESTIONS)))

    # ensure a deadline exists for the current question
    if st.session_state.timer_on:
        if ("deadline_qid" not in st.session_state) or (st.session_state.deadline_qid != q["id"]):
            set_deadline_for(q["id"])

    sc, tc = st.columns([1,1])
    with sc:
        st.metric("Score", f"{st.session_state.score}")
    with tc:
        if st.session_state.timer_on:
            remaining = max(0.0, st.session_state.deadline_ts - time.time())
            st.metric("Time Left (s)", round(remaining, 1))
        else:
            remaining = None

    st.write("---")
    st.subheader(q["prompt"])

    options = build_ans_options(qi, q)
    labels = [lbl for (lbl, _) in options]
    idx_map = {lbl: idx for lbl, idx in options}

    choice = st.radio(
        "Choose one:",
        labels,
        index=None,
        key=f"q_{q['id']}_choice",
        label_visibility="collapsed",
    )

    submit_disabled = (choice is None)
    c1, c2 = st.columns([1,1])
    with c1:
        if st.button("Submit", type="primary", disabled=submit_disabled, use_container_width=True):
            orig_idx = idx_map[choice] if choice is not None else None
            is_correct = (orig_idx == q["correct_idx"])
            record_answer(q, orig_idx, is_correct)
            st.session_state.phase = "feedback"
            st.session_state.pop("deadline_ts", None)
            st.session_state.pop("deadline_qid", None)
            st.rerun()
    with c2:
        if st.button("Skip", use_container_width=True):
            record_answer(q, None, False)
            st.session_state.phase = "feedback"
            st.session_state.pop("deadline_ts", None)
            st.session_state.pop("deadline_qid", None)
            st.rerun()

    # ----- timer tick (no st.autorefresh) -----
    if st.session_state.timer_on:
        remaining = max(0.0, st.session_state.deadline_ts - time.time())
        if remaining <= 0:
            record_answer(q, None, False)
            st.session_state.phase = "feedback"
            st.session_state.pop("deadline_ts", None)
            st.session_state.pop("deadline_qid", None)
            st.rerun()
        else:
            # Allow UI to render fully, then trigger a gentle rerun
            time.sleep(0.25)
            st.rerun()

# ----------------------------
# Feedback Screen
# ----------------------------
def render_feedback():
    q, _ = current_q()
    last = st.session_state.answers[-1]
    is_correct = last["is_correct"]

    if is_correct:
        st.success("Correct! " + q["explanation"])
    else:
        correct_text = q["choices"][q["correct_idx"]]
        st.error(f"Incorrect. **Correct answer:** {correct_text}\n\n{q['explanation']}")

    is_last = (st.session_state.q_idx + 1) >= len(QUESTIONS)

    if st.session_state.auto_next:
        time.sleep(0.9)

    if is_last:
        if st.button("See Results", type="primary", use_container_width=True):
            st.session_state.phase = "results"
            st.rerun()
    else:
        if st.button("Next Question", type="primary", use_container_width=True):
            st.session_state.q_idx += 1
            st.session_state.phase = "quiz"
            st.session_state.pop("deadline_ts", None)
            st.session_state.pop("deadline_qid", None)
            st.rerun()

# ----------------------------
# Results Screen
# ----------------------------
def render_results():
    st.title("Results")
    score = st.session_state.score
    total = len(QUESTIONS)
    st.subheader(f"Final Score: {score} / {total}")

    if score == total:
        st.caption("Perfect! 🎉")
    elif score >= 8:
        st.caption("Great job! 🙌")
    elif score >= 5:
        st.caption("Nice effort—review the explanations and try again.")
    else:
        st.caption("Keep practicing—you’ll improve quickly!")

    df = build_results_df()
    st.dataframe(df, use_container_width=True)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download Results (CSV)", data=csv, file_name="quiz_results.csv", mime="text/csv")

    c1, c2 = st.columns([1,1])
    with c1:
        if st.button("Play Again", type="primary", use_container_width=True):
            reset_quiz()
            st.session_state.phase = "quiz"
            st.rerun()
    with c2:
        if st.button("Back to Start", use_container_width=True):
            st.session_state.phase = "start"
            st.rerun()

# ----------------------------
# Recording & Table helpers
# ----------------------------
def record_answer(q: Dict[str, Any], pick_idx: int|None, is_correct: bool):
    st.session_state.score += int(is_correct)
    st.session_state.answers.append({
        "id": q["id"],
        "pick_idx": pick_idx,
        "correct_idx": q["correct_idx"],
        "is_correct": is_correct
    })

def build_results_df() -> pd.DataFrame:
    rows = []
    for rec in st.session_state.answers:
        q = next(item for item in QUESTIONS if item["id"] == rec["id"])
        your = q["choices"][rec["pick_idx"]] if rec["pick_idx"] is not None else "—"
        correct = q["choices"][rec["correct_idx"]]
        rows.append({
            "Q#": q["id"],
            "Question": q["prompt"],
            "Your Answer": your,
            "Correct Answer": correct,
            "Correct?": "✓" if rec["is_correct"] else "✗",
            "Explanation": q["explanation"],
        })
    return pd.DataFrame(rows, columns=["Q#", "Question", "Your Answer", "Correct Answer", "Correct?", "Explanation"])

# ----------------------------
# Main
# ----------------------------
def main():
    st.set_page_config(page_title="Medical Quiz", page_icon="🩺", layout="centered")
    init_state()

    if st.session_state.phase == "start":
        render_start()
    elif st.session_state.phase == "quiz":
        render_quiz()
    elif st.session_state.phase == "feedback":
        render_feedback()
    elif st.session_state.phase == "results":
        render_results()
    else:
        st.session_state.phase = "start"
        st.rerun()

if __name__ == "__main__":
    main()
