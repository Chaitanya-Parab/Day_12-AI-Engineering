# Semantic Search Studio

A beginner-friendly local web app for saving text documents and finding them
with natural-language search. It uses Sentence Transformers to create
embeddings and ChromaDB to persist and search those vectors.

## Features

- Add documents with a title, text, and category.
- Search for the five closest documents using natural-language queries.
- Filter search results by category.
- View and delete individual saved documents.
- Keep documents and their embeddings between application restarts.
- Run locally without an LLM API key or paid API.

## Requirements

- Windows 10 or later
- Python 3.10 or later
- Visual Studio Code
- An internet connection the first time the embedding model is downloaded

The app downloads the free `all-MiniLM-L6-v2` model the first time it needs to
create an embedding. The model then runs locally on your computer.

## Install and run in VS Code on Windows

1. Open the `mini-semantic-search` folder in VS Code.
2. Open **Terminal → New Terminal**. The following commands use PowerShell.
   Check that the terminal is in the `mini-semantic-search` folder before
   continuing. If you opened its parent `Day 12` folder instead, run:

   ```powershell
   Set-Location .\mini-semantic-search
   ```

   Confirm the current folder with `Get-Location`. It should end in
   `Day 12\mini-semantic-search`; this is where `requirements.txt` is located.
3. Create a virtual environment inside the project:

   ```powershell
   py -m venv .venv
   ```

4. Install the project packages using that environment's Python:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install --upgrade pip
   .\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
   ```

5. In VS Code, press **Ctrl+Shift+P**, choose **Python: Select Interpreter**,
   and select the interpreter inside this folder's `.venv` directory.
6. Start the dashboard:

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run .\app.py
   ```

7. Streamlit opens the app in your browser. If it does not, open the local URL
   printed in the terminal (usually `http://localhost:8501`).

## Using the app

- **Add Documents:** enter a title, select a category, paste text, and choose
  **Add document**.
- **Search Documents:** enter a natural-language query, optionally select a
  category, and choose **Search**. Up to five results include a similarity
  score.
- **Manage Documents:** expand a document to read it or delete that document.

The sidebar shows how many documents are indexed.

## Project files

```text
mini-semantic-search/
├── app.py              # Streamlit pages, forms, and result cards
├── embedding.py        # Loads the Sentence Transformer and creates vectors
├── vector_store.py     # ChromaDB persistence, search, listing, and deletion
├── requirements.txt    # Python packages used by the app
└── vector_db/          # Local Chroma database files (created automatically)
```

Documents are embedded once when they are added. On later application
restarts, ChromaDB loads their saved vectors from `vector_db/`; searching only
embeds the new search query.

## Data and privacy

The ChromaDB database is stored locally in `vector_db/`. This app does not send
documents to an LLM or a paid API. The initial public model download requires
internet access; document embeddings and search run locally afterward.

## Troubleshooting

- **`py` is not recognized:** install Python from python.org and enable the
  Python launcher during setup.
- **`requirements.txt` cannot be found:** change into the project folder with
  `Set-Location .\mini-semantic-search` when starting from `Day 12`, then
  activate its `.venv` and retry the install command.
- **Virtual environment creation fails:** make sure the terminal is in the
  project folder, close any terminal or process using that folder's `.venv`,
  then remove only that project's incomplete `.venv` folder and create it
  again. Do not remove the `.venv` in the parent `Day 12` folder.
- **Want to activate the environment in the terminal?** Activation is
  optional. In PowerShell, run `.\.venv\Scripts\Activate.ps1`; alternatively,
  keep using the explicit `.venv\Scripts\python.exe` commands above.
- **Model download fails:** check your internet connection, then run the
  Streamlit command again.
- **Want a fresh database?** Stop the app and remove the contents of
  `vector_db/`. This permanently deletes the locally stored documents.
