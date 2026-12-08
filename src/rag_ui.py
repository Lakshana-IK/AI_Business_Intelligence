
import streamlit as st
import tempfile
import os

from rag_pipeline import process_pdf, ask_pdf_question


def render_rag_section():

    st.header("AI Document Chatbot")
    st.write(
        "Upload a business PDF and ask questions "
        "about its contents using AI."
    )

    # PDF upload
    uploaded_file = st.file_uploader(
        "Upload your business PDF",
        type=["pdf"],
        key="rag_pdf_upload"
    )

    # Process uploaded PDF
    if uploaded_file is not None:

        if st.button("Process PDF", key="process_rag_pdf"):

            pdf_path = None

            try:
                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".pdf"
                ) as temporary_file:

                    temporary_file.write(uploaded_file.getvalue())
                    pdf_path = temporary_file.name

                with st.spinner("Processing PDF..."):

                    index, chunks = process_pdf(pdf_path)

                    st.session_state["rag_index"] = index
                    st.session_state["rag_chunks"] = chunks
                    st.session_state["rag_file_name"] = uploaded_file.name

                st.success("PDF processed successfully!")

            except Exception as error:
                st.error(f"PDF processing failed: {error}")

            finally:
                if pdf_path and os.path.exists(pdf_path):
                    os.remove(pdf_path)

    # Chat interface
    if "rag_index" in st.session_state:

        st.subheader(
            f"Ask questions about: {st.session_state['rag_file_name']}"
        )

        question = st.text_input(
            "Enter your question",
            key="rag_question"
        )

        if st.button("Ask AI", key="ask_rag_question"):

            if question.strip():

                try:
                    with st.spinner("AI is generating an answer..."):

                        answer = ask_pdf_question(
                            question,
                            st.session_state["rag_index"],
                            st.session_state["rag_chunks"]
                        )

                    st.markdown("### AI Answer")
                    st.write(answer)

                except Exception as error:
                    st.error(f"Unable to generate answer: {error}")

            else:
                st.warning("Please enter a question.")
