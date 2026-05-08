import streamlit as st
from agent import generate_pipeline

st.set_page_config(page_title="RocketRide AI Agent", page_icon="🚀")

st.title("🚀 RocketRide Text-to-Pipeline Agent")
st.markdown("Transform natural language requirements into deployable `.pipe` JSON workflows for RocketRide.")

st.markdown("""
**Try asking for:**
- *A multi-modal RAG pipeline that reads a PDF using OCR, embeds it in Redis, and answers questions using OpenAI.*
- *An automated threat intelligence pipeline that takes chat input, searches the web using Exa, and outputs a response.*
""")

user_input = st.text_area("Describe your pipeline architecture:", height=100)

if st.button("Generate Pipeline"):
    if not user_input.strip():
        st.warning("Please enter a pipeline description.")
    else:
        with st.spinner("Architecting pipeline..."):
            try:
                pipeline_json = generate_pipeline(user_input)
                st.success("Pipeline generated successfully!")
                
                # Provide download button for the .pipe file
                st.download_button(
                    label="⬇️ Download .pipe File",
                    data=pipeline_json,
                    file_name="generated_pipeline.pipe",
                    mime="application/json"
                )
                
                # Show the JSON in an expander
                with st.expander("View Pipeline JSON", expanded=True):
                    st.json(pipeline_json)
            except Exception as e:
                st.error(f"Error generating pipeline: {e}")
