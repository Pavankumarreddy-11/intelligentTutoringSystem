import streamlit as st
import pandas as pd
import plotly.express as px
from database import init_db, get_or_create_student, save_attempt, get_progress, get_attempts
from ontology_engine import load_ontology, get_topics, get_topic_details, recommend_topic, ontology_status

st.set_page_config(page_title="Intelligent Python Tutor", page_icon="🎓", layout="wide")
init_db()

st.title("Intelligent Python Programming Tutor")
st.caption("Ontology-supported learning • Adaptive assessment • Personalised feedback")

with st.sidebar:
    st.header("Learner profile")
    student_name = st.text_input("Your name", value="Student")
    student_id = get_or_create_student(student_name.strip() or "Student")
    st.divider()
    page = st.radio("Navigation", ["Learning Dashboard", "Learn a Topic", "Take a Quiz", "My Progress", "About & System Status"])

topics = get_topics()
if not topics:
    topics = ["Variables", "Data Types", "Conditional Statements", "Loops", "Functions"]

progress = get_progress(student_id)
attempts = get_attempts(student_id)
mastered = {r["topic"] for r in progress if r["average_score"] >= 80 and r["attempts"] >= 1}
next_topic = recommend_topic(mastered, topics)

if page == "Learning Dashboard":
    st.subheader(f"Welcome, {student_name or 'Student'}")
    c1, c2, c3 = st.columns(3)
    c1.metric("Topics available", len(topics))
    c2.metric("Topics mastered", len(mastered))
    avg = round(sum(r["average_score"] for r in progress)/len(progress), 1) if progress else 0
    c3.metric("Overall average", f"{avg}%")
    st.markdown("### Your recommended next topic")
    st.info(f"**{next_topic}** — Start here based on your recorded learning progress.")
    st.markdown("### Learning pathway")
    for i, topic in enumerate(topics, 1):
        status = "Mastered" if topic in mastered else ("Recommended next" if topic == next_topic else "Not yet mastered")
        st.write(f"{i}. **{topic}** — {status}")
    if progress:
        df = pd.DataFrame(progress)
        st.markdown("### Topic performance")
        fig = px.bar(df, x="topic", y="average_score", range_y=[0,100], labels={"topic":"Topic","average_score":"Average score (%)"})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Complete a quiz to begin building your learning progress dashboard.")

elif page == "Learn a Topic":
    topic = st.selectbox("Choose a topic", topics, index=topics.index(next_topic) if next_topic in topics else 0)
    details = get_topic_details(topic)
    st.header(topic)
    st.write(details.get("description", "Study the concept and then complete the quiz."))
    st.markdown("#### Learning objectives")
    for objective in details.get("objectives", []):
        st.markdown(f"- {objective}")
    st.markdown("#### Example")
    st.code(details.get("example", "print('Hello, world!')"), language="python")
    st.markdown("#### Key concept")
    st.info(details.get("key_concept", "Practise the concept and check your understanding."))
    if st.button("I have studied this topic"):
        st.session_state["studied_topic"] = topic
        st.success(f"{topic} marked as studied for this session. Take the quiz when ready.")

elif page == "Take a Quiz":
    topic = st.selectbox("Select quiz topic", topics, index=topics.index(next_topic) if next_topic in topics else 0)
    question_bank = {
      "Variables": [
        ("Which statement assigns the integer 10 to x?", ["x == 10", "x = 10", "int x = 10", "10 = x"], 1, "The = operator assigns a value to a variable."),
        ("What is the output of x = 4; print(x)?", ["x", "4", "4.0", "Error"], 1, "print(x) displays the value stored in x."),
        ("Which is a valid Python variable name?", ["2score", "student-name", "student_score", "class"], 2, "Names cannot start with a digit, contain hyphens, or use reserved keywords.")
      ],
      "Data Types": [
        ("What is the type of 3.14?", ["int", "str", "float", "bool"], 2, "A number with a decimal point is a float."),
        ("Which value is a Boolean?", ["'True'", "True", "1.5", "'False'"], 1, "True and False without quotation marks are Boolean values."),
        ("Which function reports an object's type?", ["kind()", "type()", "typeof()", "classof()"], 1, "Python's built-in type() function returns an object's type.")
      ],
      "Conditional Statements": [
        ("Which keyword begins a conditional branch?", ["when", "if", "check", "case"], 1, "The if keyword starts a conditional statement."),
        ("Which keyword checks another condition after if?", ["elseif", "else if", "elif", "then"], 2, "Python uses elif for additional conditions."),
        ("What does an else block do?", ["Repeats code", "Runs when prior conditions are false", "Defines a function", "Imports a module"], 1, "The else block runs when none of the preceding conditions match.")
      ],
      "Loops": [
        ("Which loop iterates over a sequence?", ["for", "if", "def", "try"], 0, "A for loop iterates over items in an iterable."),
        ("Which keyword exits a loop immediately?", ["skip", "stop", "break", "exitloop"], 2, "break terminates the nearest enclosing loop."),
        ("What does range(3) produce?", ["1, 2, 3", "0, 1, 2", "0, 1, 2, 3", "3"], 1, "range(3) produces 0, 1 and 2.")
      ],
      "Functions": [
        ("Which keyword defines a function?", ["function", "define", "def", "fun"], 2, "Python function definitions begin with def."),
        ("Which keyword sends a value back from a function?", ["print", "return", "yieldto", "give"], 1, "return sends a result to the caller."),
        ("What is a parameter?", ["A value supplied to a function definition", "A loop", "A Python package", "An error"], 0, "Parameters are named inputs declared in a function definition.")
      ]
    }
    questions = question_bank.get(topic, question_bank["Variables"])
    with st.form("quiz_form"):
        answers = []
        for i, (question, options, correct, explanation) in enumerate(questions):
            st.markdown(f"**Question {i+1}. {question}**")
            answers.append(st.radio("Choose one answer", options, key=f"{topic}_{i}", index=None))
        submitted = st.form_submit_button("Submit quiz")
    if submitted:
        if any(a is None for a in answers):
            st.warning("Please answer every question before submitting.")
        else:
            score = sum(1 for a, q in zip(answers, questions) if q[1].index(a) == q[2])
            percentage = round(score / len(questions) * 100, 1)
            save_attempt(student_id, topic, score, len(questions), percentage)
            st.session_state["last_result"] = {"topic":topic, "score":score, "total":len(questions), "percentage":percentage}
            st.rerun()
    result = st.session_state.get("last_result")
    if result and result["topic"] == topic:
        st.divider()
        st.subheader("Assessment result")
        st.metric("Score", f'{result["score"]}/{result["total"]}', f'{result["percentage"]}%')
        if result["percentage"] >= 80:
            st.success("Excellent. You have demonstrated strong understanding. Continue to the next topic.")
        elif result["percentage"] >= 50:
            st.warning("Good attempt. Review the explanations and retry to strengthen your understanding.")
        else:
            st.error("This topic needs more practice. Revisit the lesson before attempting another quiz.")
        for i, (q, options, correct, explanation) in enumerate(questions):
            st.write(f"**Q{i+1}: Correct answer — {options[correct]}**")
            st.caption(explanation)

elif page == "My Progress":
    st.subheader("Learning progress")
    if progress:
        df = pd.DataFrame(progress)
        st.dataframe(df, use_container_width=True, hide_index=True)
        fig = px.line(df, x="topic", y="average_score", markers=True, range_y=[0,100], title="Average score by topic")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No quiz attempts recorded yet.")
    if attempts:
        st.markdown("### Recent attempts")
        st.dataframe(pd.DataFrame(attempts), use_container_width=True, hide_index=True)

elif page == "About & System Status":
    st.subheader("System architecture")
    st.write("Streamlit provides the learner interface. Python manages assessment and student modelling. Owlready2 loads the OWL ontology. SQLite stores learner assessment history.")
    st.markdown("### Ontology status")
    st.write(ontology_status())
    st.markdown("### Available ontology topics")
    st.write(", ".join(topics))
    st.markdown("### Academic prototype limitations")
    st.write("This prototype uses a small curated question bank and rule-based adaptation. It is not a validated commercial tutoring product. Learner recommendations depend on recorded quiz scores and the topic sequence encoded in the ontology.")
