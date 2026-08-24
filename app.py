import streamlit as st

from utils.speech_to_text import get_voice_input
from utils.resume_parser import extract_text_from_pdf
from question_generator import generate_questions
from feedback_generator import evaluate_answer
from overall_feedback import generate_overall_feedback
from database import (
    create_tables,
    save_user,
    save_interview,
    save_question,
    update_interview,
    get_interview_history
)
from utils.skill_extractor import extract_skills
from utils.interview_question_builder import build_leetcode_questions
from utils.code_runner import run_python_code
from database import get_asked_leetcode_ids



# ---------------- PAGE CONFIG ---------------- #

st.set_page_config(
    page_title="AI Mock Interview Coach",
    page_icon="🤖",
    layout="wide"
)

create_tables()



if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "interview_id" not in st.session_state:
    st.session_state.interview_id = None

st.title("🤖 AI Mock Interview Coach")
st.write("Upload your resume and start your AI-powered mock interview.")

# ---------------- SIDEBAR ---------------- #

with st.sidebar:

    st.title("🤖 AI Mock Interview Coach")

    st.markdown("---")

    st.write("### 📌 Features")

    st.write("✅ Resume Upload")
    st.write("✅ AI Question Generation")
    st.write("✅ AI Feedback")
    st.write("✅ Overall Interview Report")

    st.markdown("---")

    st.info(
        "This application generates personalized interview questions "
        "based on your uploaded resume using Large Language Models."
    )

# ---------------- SESSION STATE ---------------- #

if "questions" not in st.session_state:
    st.session_state.questions = []

if "leetcode_questions" not in st.session_state:
    st.session_state.leetcode_questions = []  

if "current_question" not in st.session_state:
    st.session_state.current_question = 0

if "answers" not in st.session_state:
    st.session_state.answers = []

if "feedbacks" not in st.session_state:
    st.session_state.feedbacks = []

if "submitted" not in st.session_state:
    st.session_state.submitted = False

if "code_output" not in st.session_state:
    st.session_state.code_output = None

if "voice_answer" not in st.session_state:
    st.session_state.voice_answer = ""    

if "overall_feedback" not in st.session_state:
    st.session_state.overall_feedback = ""

# ---------------- TOKEN USAGE ----------------

if "input_tokens" not in st.session_state:
    st.session_state.input_tokens = 0

if "output_tokens" not in st.session_state:
    st.session_state.output_tokens = 0

if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0

# Answer evaluation token usage    

if "feedback_input_tokens" not in st.session_state:
    st.session_state.feedback_input_tokens = 0

if "feedback_output_tokens" not in st.session_state:
    st.session_state.feedback_output_tokens = 0

if "feedback_total_tokens" not in st.session_state:
    st.session_state.feedback_total_tokens = 0 

# Overall feedback token usage

if "overall_input_tokens" not in st.session_state:
    st.session_state.overall_input_tokens = 0

if "overall_output_tokens" not in st.session_state:
    st.session_state.overall_output_tokens = 0

if "overall_total_tokens" not in st.session_state:
    st.session_state.overall_total_tokens = 0 

if "final_input_tokens" not in st.session_state:
    st.session_state.final_input_tokens = 0

if "final_output_tokens" not in st.session_state:
    st.session_state.final_output_tokens = 0

if "final_total_tokens" not in st.session_state:
    st.session_state.final_total_tokens = 0          

# ---------------- RESUME UPLOAD ---------------- #

st.header("📄 Upload Your Resume")
name = st.text_input("👤 Enter Your Name")

email = st.text_input("📧 Enter Your Email")

level = st.selectbox(
    "🎯 Interview Difficulty",
    ["Beginner", "Intermediate", "Advanced"]
)

interview_type = st.selectbox(
    "💼 Interview Type",
    ["Technical", "HR", "Behavioral", "Mixed"]
)

uploaded_file = st.file_uploader(
    "Upload your Resume (PDF only)",
    type=["pdf"]
)

# ---------------- GENERATE QUESTIONS ---------------- #

if uploaded_file is not None:

    st.success("✅ Resume uploaded successfully!")

    if st.button("Generate Interview Questions"):

      with open("uploaded_files/resume.pdf", "wb") as f:
       f.write(uploaded_file.getbuffer())

      # Save user into database
      user_id = save_user(
        name,
        email,
        uploaded_file.name
      )
      # Store user_id in session
      st.session_state.user_id = user_id

      # Extract resume text
      resume_text = extract_text_from_pdf(
         "uploaded_files/resume.pdf"
      )
        
      # Reset token usage for new interview
      st.session_state.input_tokens = 0
      st.session_state.output_tokens = 0
      st.session_state.total_tokens = 0

      st.session_state.feedback_input_tokens = 0
      st.session_state.feedback_output_tokens = 0
      st.session_state.feedback_total_tokens = 0

      st.session_state.overall_input_tokens = 0
      st.session_state.overall_output_tokens = 0
      st.session_state.overall_total_tokens = 0 

      # Generate questions and get token usage
      questions, token_usage = generate_questions(
          resume_text,
          level,
          interview_type,
          return_usage=True
      )


      # ---------------- LEETCODE QUESTION ----------------

         
      # Extract skills from resume
      skills = extract_skills(resume_text)

      # Get previously asked LeetCode problems
      already_asked = get_asked_leetcode_ids(user_id)

      # Select 4 relevant and new LeetCode questions
      leetcode_questions = build_leetcode_questions(
          skills=skills,
          level=level,
          number_of_questions=4,
          excluded_problem_ids=already_asked
      )

      st.session_state.leetcode_questions = leetcode_questions

      # Store token usage in session
      st.session_state.input_tokens = token_usage["input_tokens"]
      st.session_state.output_tokens = token_usage["output_tokens"]
      st.session_state.total_tokens = token_usage["total_tokens"]


      # Create interview and save interview_id
      interview_id = save_interview(
          user_id,
          "",   # overall score is not known yet
          "",   # overall feedback is not known yet
          input_tokens=st.session_state.input_tokens,
          output_tokens=st.session_state.output_tokens,
          total_tokens=st.session_state.total_tokens
      )

      # Store interview_id in session
      st.session_state.interview_id = interview_id

      # ---------------- BUILD FINAL INTERVIEW ----------------

      question_list = []

      # Add LLM-generated questions
      for q in questions.split("\n"):
          if q.strip() != "":
              question_list.append({
                "type": "normal",
                "question": q
              })


      # Add real LeetCode questions
      for lc_question in st.session_state.leetcode_questions:

          question_list.append({
              "type": "leetcode",
              "question": lc_question
          })


      st.session_state.questions = question_list

      st.session_state.current_question = 0
      st.session_state.answers = []
      st.session_state.feedbacks = []
      st.session_state.submitted = False
      st.session_state.voice_answer = ""
      st.session_state.overall_feedback = ""
      
      

# ---------------- SHOW QUESTIONS ---------------- #

if (
    len(st.session_state.questions) > 0
    and st.session_state.overall_feedback == ""
):
    # ---------------- TOKEN USAGE ----------------
    
    st.subheader("📊 LLM Token Usage")


    # Question generation tokens
    st.markdown("### 🔹 Question Generation")


    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
          "Input Tokens",
           st.session_state.input_tokens
        )

    with col2:
        st.metric(
         "Output Tokens",
         st.session_state.output_tokens
        )

    with col3:
        st.metric(
            "Total Tokens",
            st.session_state.total_tokens
        )

    # Answer evaluation tokens
    st.markdown("### 🔹 Answer Evaluation")

    col4, col5, col6 = st.columns(3)

    with col4:
       st.metric(
           "Input Tokens",
           st.session_state.feedback_input_tokens
        )

    with col5:
       st.metric(
           "Output Tokens",
           st.session_state.feedback_output_tokens
        )

    with col6:
       st.metric(
           "Total Tokens",
           st.session_state.feedback_total_tokens
    )


    # Complete running total
    current_input_tokens = (
        st.session_state.input_tokens
        + st.session_state.feedback_input_tokens
    )

    current_output_tokens = (
        st.session_state.output_tokens
        + st.session_state.feedback_output_tokens
    )

    current_total_tokens = (
        st.session_state.total_tokens
        + st.session_state.feedback_total_tokens
    )


    st.markdown("### 🔥 Running Total")

    col7, col8, col9 = st.columns(3)

    with col7:
        st.metric(
            "Total Input Tokens",
            current_input_tokens
        )

    with col8:
        st.metric(
            "Total Output Tokens",
            current_output_tokens
    )

    with col9:
        st.metric(
            "Total Tokens",
            current_total_tokens
    )    



    st.subheader(
         f"Question {st.session_state.current_question + 1} "
         f"of {len(st.session_state.questions)}"
    )

    current_item = st.session_state.questions[
    st.session_state.current_question
    ]


    # ==========================================
    # NORMAL QUESTION
    # ==========================================

    if current_item["type"] == "normal":

        question = current_item["question"]

        st.write(question)

        # ---------------- VOICE INPUT ----------------

        st.subheader("🎤 Voice Answer")

        voice_text = get_voice_input()

        if voice_text:

            st.success("✅ Voice converted to text")

            st.session_state.voice_answer = voice_text

        # ---------------- TEXT ANSWER ----------------
    

        answer = st.text_area(
            "💻 Your Python Code / Answer",
            value=st.session_state.voice_answer,
            height=300,
            placeholder="""Write your Python solution or answer here...

        Example:

        def solution():
            print("Hello")
        """
        )
         # ---------------- RUN CODE ----------------
        if st.button("▶ Run Code"):

            if answer.strip() == "":
                st.warning("Please write your code first.")

            else:
                result = run_python_code(answer)

                st.session_state.code_output = result

                if result["success"]:

                    st.success("✅ Code executed successfully!")

                    st.code(
                        result["output"]
                        if result["output"]
                        else "Program executed successfully with no output."
                    )

                else:

                    st.error("❌ Code execution failed.")

                    st.code(result["error"])

    # ==========================================
    # LEETCODE QUESTION
    # ==========================================

    elif current_item["type"] == "leetcode":

        leetcode_question = current_item["question"]

        st.subheader(
            f"💻 {leetcode_question['title']}"
        )

        st.write(
            f"**Difficulty:** "
            f"{leetcode_question['difficulty']}"
        )

        st.write(
            f"**Topics:** "
            f"{', '.join(leetcode_question['topics'])}"
        )

        st.markdown("### Problem")

        st.write(
            leetcode_question["description"]
        )

        # ---------------- EXAMPLES ----------------

        if leetcode_question.get("examples"):

            st.markdown("### Examples")

            for example in leetcode_question["examples"]:

                st.markdown(
                    f"**Example {example['example_num']}**"
                )

                st.code(
                    example["example_text"]
                )


        # ---------------- CONSTRAINTS ----------------

        if leetcode_question.get("constraints"):

            st.markdown("### Constraints")

            for constraint in leetcode_question["constraints"]:

                st.write(f"• {constraint}")

        # ---------------- CODE EDITOR ----------------        

        answer = st.text_area(
            "💻 Your Python Code",
            height=300,
            placeholder="""Write your Python solution here...

Example:

def solution():
    # your code
    pass
"""
       )  

        # ---------------- RUN CODE ----------------

        if st.button("▶ Run Code"):

            if answer.strip() == "":
                st.warning("Please write your code first.")

            else:

                result = run_python_code(answer)

                st.session_state.code_output = result

                if result["success"]:

                    st.success("✅ Code executed successfully!")

                    st.code(
                        result["output"]
                        if result["output"]
                        else "Program executed successfully with no output."
                    )

                else:

                    st.error("❌ Code execution failed.")

                    st.code(result["error"])
    

    if st.button("Submit Answer"):

        if answer.strip() == "":

            st.warning("Please enter your answer.")

        else:

            if current_item["type"] == "normal":

                feedback, token_usage = evaluate_answer(
                    question,
                    answer,
                    return_usage=True
                )

            else:

                feedback, token_usage = evaluate_answer(
                    leetcode_question["description"],
                    answer,
                    return_usage=True
                )

            # ---------------- TOKEN USAGE ----------------

            st.session_state.feedback_input_tokens += (
                token_usage["input_tokens"]
            )

            st.session_state.feedback_output_tokens += (
                token_usage["output_tokens"]
            )

            st.session_state.feedback_total_tokens += (
                 token_usage["total_tokens"]
            )

            # ---------------- SAVE ANSWER ----------------

            st.session_state.answers.append(answer)
            st.session_state.feedbacks.append(feedback)

            st.session_state.submitted = True

            st.success("✅ Answer Submitted!")

            st.rerun()



          
    if st.session_state.submitted:

        st.subheader("🤖 AI Feedback")

        st.write(
            st.session_state.feedbacks[
                st.session_state.current_question
            ]
        )

        if st.button("Next Question"):

            # Not the last question
            if (
                st.session_state.current_question
                < len(st.session_state.questions) - 1
            ):

                st.session_state.current_question += 1
                st.session_state.submitted = False
                st.session_state.voice_answer = ""

                st.rerun()

            # Last question
            else:

                interview = ""

                for i in range(len(st.session_state.questions)):

                    interview += f"""

Question:
{st.session_state.questions[i]}

Answer:
{st.session_state.answers[i]}

Feedback:
{st.session_state.feedbacks[i]}

"""

                overall, overall_token_usage = generate_overall_feedback(
                    interview,
                    return_usage=True
                )

                # Store overall feedback token usage

                st.session_state.overall_input_tokens = (
                    overall_token_usage["input_tokens"]
                )

                st.session_state.overall_output_tokens = (
                    overall_token_usage["output_tokens"]
                )

                st.session_state.overall_total_tokens = (
                    overall_token_usage["total_tokens"]
                )



                
            
                print("Interview ID:", st.session_state.interview_id)

                for i in range(len(st.session_state.questions)):

                    print("Saving:", st.session_state.questions[i])

                    save_question(
                       st.session_state.interview_id,
                       st.session_state.questions[i],
                       st.session_state.answers[i],
                       st.session_state.feedbacks[i],
                       ""
                    )

                # ---------------- COMPLETE INTERVIEW TOKEN USAGE ----------------
                final_input_tokens = (
                     st.session_state.input_tokens
                     + st.session_state.feedback_input_tokens
                     + st.session_state.overall_input_tokens
                )

                final_output_tokens = (
                     st.session_state.output_tokens
                     + st.session_state.feedback_output_tokens
                     + st.session_state.overall_output_tokens
                )

                final_total_tokens = (
                     st.session_state.total_tokens
                     + st.session_state.feedback_total_tokens
                     + st.session_state.overall_total_tokens
                )

                st.session_state.final_input_tokens = final_input_tokens
                st.session_state.final_output_tokens = final_output_tokens
                st.session_state.final_total_tokens = final_total_tokens




                update_interview(
                    st.session_state.interview_id,
                    "",
                    overall,
                    input_tokens=final_input_tokens,
                    output_tokens=final_output_tokens,
                    total_tokens=final_total_tokens
                )

                st.session_state.overall_feedback = overall

                st.rerun()

# ---------------- OVERALL FEEDBACK ---------------- #

# ---------------- OVERALL FEEDBACK ---------------- #


    
if st.session_state.overall_feedback != "":

    st.header("🎉 Interview Completed")

    st.subheader("📊 Complete Interview Token Usage")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Input Tokens",
            st.session_state.final_input_tokens
        )

    with col2:
        st.metric(
            "Total Output Tokens",
            st.session_state.final_output_tokens
        )

    with col3:
        st.metric(
            "Total Tokens",
            st.session_state.final_total_tokens
        )

    st.subheader("Overall Interview Report")

    st.write(st.session_state.overall_feedback)

    if st.button("Show Interview History"):

        history = get_interview_history(
            st.session_state.user_id
        )

        st.dataframe(history)