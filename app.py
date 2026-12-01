
import streamlit as st
import joblib
import json
import os

PROJECT_PATH = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(PROJECT_PATH, "lingua_svm_model.pkl")

KB_PATH = os.path.join(PROJECT_PATH, "knowledge_base.json")

model = joblib.load(MODEL_PATH)

with open(KB_PATH, "r", encoding="utf-8") as f:
    knowledge_base = json.load(f)

st.set_page_config(
    page_title="Lingo AI",
    page_icon="🦆",
    layout="centered"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(160deg, #fffaf0, #fff1d9);
    color: #493c32;
}

header, footer {
    visibility: hidden;
}

.block-container {
    max-width: 850px;
    padding-top: 2rem;
}

.lingo-header {
    text-align: center;
    padding: 20px;
}

.duck {
    font-size: 100px;
    display: inline-block;
    animation: float 3s ease-in-out infinite;
    filter: drop-shadow(0 10px 8px #d9b96a);
}

@keyframes float {
    0%, 100% { transform: translateY(0) rotate(-3deg); }
    50% { transform: translateY(-12px) rotate(3deg); }
}

.bubble {
    background: #fff;
    border: 2px solid #f4dfae;
    border-radius: 25px;
    padding: 18px;
    box-shadow: 0 8px 20px #d9c7a355;
    margin: 15px 0;
}

.lesson-card {
    background: #fff7e8;
    border: 1px solid #efdfbf;
    padding: 13px;
    border-radius: 16px;
    margin: 7px 0;
}

h1, h2, h3 {
    color: #222222 !important;
}

.stButton button {
    background: #eabf66;
    color: #493c32;
    border: none;
    border-radius: 18px;
    font-weight: bold;
    min-height: 45px;
}

.stButton button:hover {
    background: #dca94d;
    color: white;
}

[data-testid="stChatMessage"] {
    background: #fffdf8;
    color: #111827 !important;
    border-radius: 18px;
    border: 1px solid #f2e3c8;
    padding: 10px;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] div {
    color: #111827 !important;
}

[data-testid="stChatInput"] {
    background: white;
    color: #111827 !important;
    border: 2px solid #e8cb8f;
    border-radius: 25px;
}

[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] input {
    color: #111827 !important;
}

</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown("""
<div class="lingo-header">
    <div class="duck">🦆</div>
    <h1>مرحباً! أنا Lingo</h1>
    <p>Learn with Lingo, grow with every word.</p>
    <p>أنا مساعدك لتعلّم اللغة الإنجليزية خطوة بخطوة 💛</p>
</div>
""", unsafe_allow_html=True)

st.markdown("### 💬 تحدث مع Lingo")

st.markdown("""
<div class="bubble">
    <b>أهلاً بك!</b><br>
    اسألني عن الإنجليزية بالعربي أو بالإنجليزي،
    وسأساعدك على فهم الدروس والأمثلة.
</div>
""", unsafe_allow_html=True)

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input("اكتب سؤالك هنا...")

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            topic = model.predict([question])[0]
            lesson = knowledge_base.get(topic)

            if lesson:
                st.markdown(f"### 🦆 {lesson['title']}")
                st.write(lesson["explanation"])

                st.markdown("#### أمثلة:")
                for example in lesson.get("examples", []):
                    if isinstance(example, dict):
                        english = example.get("english", "")
                        arabic = example.get("arabic", "")
                        translation = example.get("translation", "")
                        st.markdown(f"**{english}**")
                        if arabic:
                            st.write(arabic)
                        if translation:
                            st.caption(translation)
                    else:
                        st.write(example)

                if lesson.get("important_note"):
                    st.info(lesson["important_note"])

                practice = lesson.get("practice")
                if practice:
                    st.markdown("#### 📝 جرّب بنفسك")
                    st.write(practice["question"])
                    for option in practice.get("options", []):
                        st.write("• " + option)

                    st.caption("يمكنك محاولة الإجابة بنفسك.")

                answer = f"### {lesson['title']}\n\n{lesson['explanation']}"
                for example in lesson.get("examples", []):
                    if isinstance(example, dict):
                        answer += "\n\n**" + example.get("english", "") + "**"
                        answer += "\n" + example.get("arabic", "")
                        answer += "\n" + example.get("translation", "")
                    else:
                        answer += "\n\n" + str(example)
            else:
                answer = "عذراً، لم أجد درساً مناسباً لهذا السؤال."
                st.warning(answer)

        except Exception as e:
            answer = "حدث خطأ أثناء معالجة السؤال."
            st.error(str(e))

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

st.divider()

st.markdown("### 📚 استكشف دروسك")

cols = st.columns(2)

for index, (topic, lesson) in enumerate(knowledge_base.items()):
    with cols[index % 2]:
        if st.button(lesson["title"], key=f"lesson_{topic}",
                     use_container_width=True):
            st.session_state.messages.append({
                "role": "user",
                "content": f"أريد درس {lesson['title']}"
            })
            st.session_state.messages.append({
                "role": "assistant",
                "content": lesson["explanation"]
            })
            st.rerun()

st.markdown("""
<div style="text-align:center; padding:25px; color:#a18a69;">
    Made with 💛 for English learners
    <br>LINGO AI
</div>
""", unsafe_allow_html=True)
