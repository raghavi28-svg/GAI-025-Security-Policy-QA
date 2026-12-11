import streamlit as st
from security_qa import answer_question, load_policy

st.set_page_config(page_title="ABC Security Assistant", page_icon="🛡️", layout="centered")

st.title("🛡️ ABC Technologies")
st.subheader("Security Policy Q&A Assistant")
st.write("Ask a question about the fictional company's approved security policy.")

with st.expander("About this prototype"):
    st.write(
        "This is a standalone educational prototype using a local, rule-based mock generator. "
        "It does not connect to a real company or use a paid AI API."
    )

try:
    policy = load_policy()
except Exception as exc:
    st.error(f"Could not load the policy file: {exc}")
    st.stop()

question = st.text_area(
    "Your security question",
    placeholder="Example: What should I do if my company laptop is lost?",
    max_chars=500,
)

if st.button("Get answer", type="primary"):
    try:
        result = answer_question(question, policy)
        st.markdown("### Assistant response")
        st.write(result.answer)
        if result.citations:
            st.markdown("**Sources**")
            for citation in result.citations:
                st.write(f"- {citation}")
        else:
            st.caption("No policy citation is available for this response.")
        st.caption(f"Status: {result.status}  |  Confidence: {result.confidence}")
    except ValueError as exc:
        st.warning(str(exc))

st.divider()
st.caption("Prompt version: 1.0.0 | Mock model: keyword-based local generator")
