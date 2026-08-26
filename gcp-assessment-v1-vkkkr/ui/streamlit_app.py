import requests
import streamlit as st


API_URL = "http://localhost:8080"


st.set_page_config(
    page_title="Aurora Assistant",
    page_icon="🤖",
    layout="wide"
)


st.title("Aurora Policy & Analytics Assistant")
st.caption("GCP RAG + BigQuery MVP")


# --------------------------------------------------
# Policy Assistant
# --------------------------------------------------

st.header("Ask Policy Assistant")

question = st.text_input(
    "Ask a question about refunds or warranty"
)

if st.button("Ask"):

    if not question.strip():

        st.warning("Please enter a question.")

    else:

        try:

            response = requests.post(
                f"{API_URL}/ask",
                json={
                    "question": question
                },
                timeout=60
            )

            response.raise_for_status()

            result = response.json()

            st.subheader("Answer")

            st.write(
                result["answer"]
            )

            if result.get("sources"):

                st.subheader("Sources")

                for source in result["sources"]:

                    st.write(
                        f"- {source}"
                    )

        except Exception as error:

            st.error(
                f"API error: {error}"
            )


# --------------------------------------------------
# Analytics
# --------------------------------------------------

st.header("Refund Analytics")

if st.button("Load Refund Analytics"):

    try:

        response = requests.get(
            f"{API_URL}/analytics/refunds",
            timeout=30
        )

        response.raise_for_status()

        result = response.json()

        st.dataframe(
            result["data"],
            use_container_width=True
        )

    except Exception as error:

        st.error(
            f"Analytics API error: {error}"
        )