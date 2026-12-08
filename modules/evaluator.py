
import os
import json

import streamlit as st
from dotenv import load_dotenv
from google import genai


# ==================================================
# GEMINI CONFIGURATION
# ==================================================

load_dotenv()


def get_api_key():
    # First check local environment / .env
    api_key = os.getenv("GEMINI_API_KEY")

    # If unavailable, check Streamlit Cloud Secrets
    if not api_key:
        try:
            api_key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            api_key = None

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found. Configure it in your "
            ".env file or Streamlit Cloud Secrets."
        )

    return api_key


client = genai.Client(api_key=get_api_key())

MODEL_NAME = "gemini-3.5-flash-lite"


# ==================================================
# EVALUATION FUNCTION
# ==================================================

def evaluate_explanation(
    topic,
    explanation,
    follow_up_history=None,
    initial_result=None,
    previous_result=None
):

    follow_up_history = follow_up_history or []

    is_follow_up = len(follow_up_history) > 0

    history_text = json.dumps(
        follow_up_history,
        indent=2
    )

    initial_score = (
        float(initial_result["total_score"])
        if initial_result else None
    )

    previous_score = (
        float(previous_result["total_score"])
        if previous_result else initial_score
    )

    prompt = f"""
You are an expert educational evaluator.

Your job is to assess a student's conceptual understanding
fairly, accurately, and strictly.

TOPIC:
{topic}

ORIGINAL STUDENT EXPLANATION:
{explanation}

FOLLOW-UP QUESTIONS AND ANSWERS:
{history_text}

INITIAL OVERALL SCORE:
{initial_score}

PREVIOUS OVERALL SCORE:
{previous_score}


==================================================
PART 1: OVERALL EVALUATION RUBRIC
==================================================

Evaluate the student's understanding out of 10.

1. Conceptual correctness: 4 marks
2. Completeness: 2 marks
3. Clarity: 2 marks
4. Application and reasoning: 2 marks

Understanding levels:

Beginner: 0 to 2.4
Developing: 2.5 to 4.9
Proficient: 5 to 7.4
Advanced: 7.5 to 10


==================================================
PART 2: FOLLOW-UP ANSWER EVALUATION
==================================================

Evaluate the MOST RECENT follow-up answer against the
specific question that was asked.

Return a separate score out of 10.

Scoring guidelines:

9-10: Completely correct and demonstrates strong understanding.
7-8: Mostly correct with minor omissions.
4-6: Partially correct or incomplete.
1-3: Mostly incorrect.
0: Completely incorrect or irrelevant.

IMPORTANT RULES:

1. A factually correct answer must be marked Correct.
2. Do not penalize different wording if the meaning is correct.
3. Evaluate only what the question asks.
4. Do not demand unrelated details.
5. A long answer is not automatically a correct answer.
6. A short but accurate answer can receive full marks.
7. Do not mark a correct answer incorrect due to minor
   grammatical mistakes.
8. Status must be one of:
   - Correct
   - Partially Correct
   - Incorrect
   - Not Attempted
9. If the answer is completely correct, assign 9 or 10.
10. If the answer is incomplete, assign an appropriate score
    and mark it Partially Correct.
11. Explain why the answer received its score.


==================================================
PART 3: ADAPTIVE QUESTIONING
==================================================

If this is the initial evaluation:

- Set follow-up status to Not Attempted.
- Set follow-up score to 0.
- Generate one relevant follow-up question.

If a follow-up answer has been submitted:

- Evaluate the latest answer.
- Do not repeat previous questions.
- Ask a new question targeting an actual remaining gap.
- If the latest answer is Correct, set follow_up_question
  to an empty string.
- If the latest answer is Partially Correct or Incorrect,
  generate another relevant question.

Do not ask unnecessary questions when the student has
already demonstrated the required understanding.


==================================================
PART 4: OVERALL SCORE RULES
==================================================

1. Calculate the overall score using the original explanation
   and the complete follow-up conversation.

2. Correct follow-up answers can improve the overall score.

3. Incorrect answers must not increase the previous overall
   score.

4. Do not increase the overall score merely because a student
   submitted an answer.

5. Each individual criterion must respect its maximum marks.

6. The total score must equal the sum of the four criteria.

7. The total must be between 0 and 10.


==================================================
RETURN JSON ONLY
==================================================

Return valid JSON in exactly this structure:

{{
    "scores": {{
        "conceptual_correctness": 0,
        "completeness": 0,
        "clarity": 0,
        "application_reasoning": 0
    }},
    "total_score": 0,
    "understanding_level": "Beginner",
    "correct_statements": [],
    "incorrect_statements": [],
    "misconceptions": [
        {{
            "statement": "",
            "correction": ""
        }}
    ],
    "missing_concepts": [],
    "feedback": "",
    "follow_up_question": "",
    "follow_up_assessment": {{
        "status": "Not Attempted",
        "score": 0,
        "evaluation": ""
    }}
}}
"""

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config={
                "response_mime_type": "application/json"
            }
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        result = json.loads(response.text)

        # ------------------------------------------
        # VALIDATE REQUIRED FIELDS
        # ------------------------------------------

        required_keys = [
            "scores",
            "total_score",
            "understanding_level",
            "correct_statements",
            "incorrect_statements",
            "misconceptions",
            "missing_concepts",
            "feedback",
            "follow_up_question",
            "follow_up_assessment"
        ]

        for key in required_keys:

            if key not in result:
                raise ValueError(
                    f"Missing evaluation field: {key}"
                )

        # ------------------------------------------
        # VALIDATE OVERALL SCORE
        # ------------------------------------------

        limits = {
            "conceptual_correctness": 4,
            "completeness": 2,
            "clarity": 2,
            "application_reasoning": 2
        }

        total = 0

        for key, maximum in limits.items():

            if key not in result["scores"]:
                raise ValueError(
                    f"Missing score: {key}"
                )

            score = float(result["scores"][key])

            if not 0 <= score <= maximum:
                raise ValueError(
                    f"Invalid score for {key}"
                )

            total += score

        if abs(
            total - float(result["total_score"])
        ) > 0.01:

            raise ValueError(
                "Overall score does not match score breakdown."
            )

        if not 0 <= total <= 10:
            raise ValueError("Overall score must be between 0 and 10.")

        # ------------------------------------------
        # VALIDATE FOLLOW-UP ASSESSMENT
        # ------------------------------------------

        assessment = result["follow_up_assessment"]

        for key in ["status", "score", "evaluation"]:

            if key not in assessment:
                raise ValueError(
                    f"Missing follow-up field: {key}"
                )

        valid_statuses = [
            "Correct",
            "Partially Correct",
            "Incorrect",
            "Not Attempted"
        ]

        if assessment["status"] not in valid_statuses:
            raise ValueError("Invalid follow-up status.")

        followup_score = float(assessment["score"])

        if not 0 <= followup_score <= 10:
            raise ValueError("Follow-up score must be between 0 and 10.")

        # Initial evaluation has no submitted follow-up answer.
        if not is_follow_up:

            assessment["status"] = "Not Attempted"
            assessment["score"] = 0

        # ------------------------------------------
        # SCORE SAFEGUARD
        # ------------------------------------------

        if is_follow_up and previous_result:

            status = assessment["status"]

            # An incorrect answer cannot increase
            # the previous overall score.
            if status == "Incorrect" and total > previous_score:

                result["scores"] = (
                    previous_result["scores"].copy()
                )

                result["total_score"] = previous_score

                result["understanding_level"] = (
                    previous_result["understanding_level"]
                )

        return result

    except json.JSONDecodeError as error:

        raise ValueError(
            "Gemini returned invalid JSON."
        ) from error
