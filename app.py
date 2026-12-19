"""Streamlit interface for the mini semantic search engine."""

import streamlit as st

from vector_store import VectorStore


CATEGORIES = [
    "General",
    "Technology",
    "Education",
    "Business",
    "Health",
    "Personal",
]


@st.cache_resource
def get_vector_store() -> VectorStore:
    """Keep one database client alive across Streamlit reruns."""
    return VectorStore()


def show_add_documents(store: VectorStore) -> None:
    """Render the form used to add one document."""
    st.subheader("Add a document")
    st.write("Give your document a title, choose a category, and paste in its text.")

    with st.form("add_document_form", clear_on_submit=True):
        title = st.text_input("Document title")
        category = st.selectbox("Category", CATEGORIES)
        content = st.text_area("Document text", height=220)
        submitted = st.form_submit_button("Add document", type="primary")

    if not submitted:
        return
    if not title.strip():
        st.error("Please enter a document title.")
        return
    if not content.strip():
        st.error("Please enter some document text.")
        return

    try:
        store.add_document(title=title.strip(), content=content.strip(), category=category)
    except Exception as error:
        st.error(f"Could not add the document: {error}")
        return

    st.success("Your document was added and indexed successfully.")
    st.rerun()


def show_search_documents(store: VectorStore) -> None:
    """Render semantic search controls and matching document cards."""
    st.subheader("Search your documents")
    st.write("Ask a question or describe the information you want to find.")

    try:
        document_count = store.count_documents()
        categories = store.list_categories()
    except Exception as error:
        st.error(f"Could not load document categories: {error}")
        return

    category_options = ["All categories", *categories]
    with st.form("search_documents_form"):
        query = st.text_input(
            "Search query",
            placeholder="For example: How can I build healthy study habits?",
        )
        selected_category = st.selectbox("Filter by category", category_options)
        submitted = st.form_submit_button("Search", type="primary")

    if submitted:
        if not query.strip():
            st.error("Enter a search query before searching.")
            return
        try:
            results = store.search(
                query=query.strip(),
                category=None if selected_category == "All categories" else selected_category,
                limit=5,
            )
        except Exception as error:
            st.error(f"Search could not be completed: {error}")
            return

        st.session_state["search_results"] = results
        st.session_state["search_query"] = query.strip()

    results = st.session_state.get("search_results", [])
    if not results:
        if "search_results" in st.session_state:
            if document_count == 0:
                st.info("No documents have been added yet. Add a document before searching.")
            else:
                st.info("No matching documents were found. Try another query or category.")
        else:
            st.info("Your five closest matches will appear here.")
        return

    st.markdown(f"#### Results for “{st.session_state.get('search_query', '')}”")
    for result in results:
        with st.container(border=True):
            st.markdown(f"**{result['title']}**")
            st.caption(
                f"{result['category']} · Similarity: {result['similarity']:.1%}"
            )
            st.write(result["content"])


def show_manage_documents(store: VectorStore) -> None:
    """List saved documents and allow an individual document to be removed."""
    st.subheader("Manage documents")
    try:
        documents = store.list_documents()
    except Exception as error:
        st.error(f"Could not load your documents: {error}")
        return

    if not documents:
        st.info("No documents have been added yet.")
        return

    st.write(f"{len(documents)} document(s) in your library.")
    for document in documents:
        with st.container(border=True):
            details, delete_column = st.columns([5, 1])
            with details:
                st.markdown(f"**{document['title']}**")
                st.caption(document["category"])
                with st.expander("Read document"):
                    st.write(document["content"])
            with delete_column:
                if st.button("Delete", key=f"delete_{document['id']}"):
                    try:
                        store.delete_document(document["id"])
                    except Exception as error:
                        st.error(f"Could not delete the document: {error}")
                    else:
                        st.success("Document deleted.")
                        st.rerun()


def main() -> None:
    """Configure the dashboard and route to the selected section."""
    st.set_page_config(
        page_title="Semantic Search Studio",
        page_icon="🔎",
        layout="wide",
    )
    st.markdown(
        """
        <style>
        .block-container { max-width: 1050px; padding-top: 2rem; }
        [data-testid="stSidebar"] { background-color: #f4f7fb; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("🔎 Semantic Search Studio")
    st.caption("Find the right information in your own documents.")

    try:
        store = get_vector_store()
        document_count = store.count_documents()
    except Exception as error:
        st.error(f"Could not open the local document database: {error}")
        st.stop()

    with st.sidebar:
        st.header("Navigation")
        section = st.radio(
            "Choose a section",
            ["Add Documents", "Search Documents", "Manage Documents"],
            label_visibility="collapsed",
        )
        st.metric("Indexed documents", document_count)
    if section == "Add Documents":
        show_add_documents(store)
    elif section == "Search Documents":
        show_search_documents(store)
    else:
        show_manage_documents(store)


if __name__ == "__main__":
    main()
