# Intelligent Tutoring System

A Python programming tutor built with Streamlit, Owlready2, SQLite, Pandas and Plotly. This guide explains how to run the project locally using Visual Studio Code on macOS and Windows.

## 1. Prerequisites

- Install [Python](https://www.python.org/downloads/) (Python 3.11 recommended; the original archive also contains Python 3.10 bytecode).
- Install [Visual Studio Code](https://code.visualstudio.com/download).
- Install the Python extension by Microsoft from the VS Code Extensions panel.
- An internet connection is needed to install dependencies. No API key or external dataset is required.
- On Windows, select **Add Python to PATH** when installing Python, if offered.

## 2. Open the project

1. Extract the ZIP file completely into a writable folder.
2. Open VS Code and select **File > Open Folder**.
3. Select the `Intelligent_Tutoring_System` folder that directly contains `app.py` and `requirements.txt`.
4. Select **Terminal > New Terminal**. Run the commands for your operating system below, one at a time.

## 3. macOS (Intel and Apple Silicon)

Use the default zsh or bash terminal in VS Code.

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If `python3` is unavailable, install Python and restart VS Code. If installation of Owlready2 requires a compiler, install Apple's command-line tools using `xcode-select --install` and retry the dependency installation.

## 4. Windows (PowerShell)

Use the PowerShell terminal in VS Code.

```powershell
py --version
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If `py` is not recognised but `python` works, use `python --version` and `python -m venv .venv` for the first two commands instead.

### If PowerShell blocks activation

You can run everything using the virtual environment's Python executable without changing any execution policy. After creating `.venv`, run:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## 5. Open the application

Streamlit normally opens the browser automatically. If it does not, open the Local URL shown in the terminal, normally [http://localhost:8501](http://localhost:8501).

Keep the terminal running while using the application. Enter a learner name in the sidebar and explore:

- **Learning Dashboard:** view progress and recommended topics.
- **Learn a Topic:** explore Python concepts, objectives and examples.
- **Take a Quiz:** answer questions and receive feedback.
- **My Progress:** view recorded assessment results.
- **About & System Status:** inspect ontology and system status.

Press `Ctrl+C` in the terminal to stop the server.

## 6. Run again later

There is no need to reinstall dependencies each time. Open the same project folder and run:

macOS:

```bash
source .venv/bin/activate
python -m streamlit run app.py
```

Windows PowerShell (no activation required):

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## 7. Optional automated tests

Stop the application first or open another terminal. With the virtual environment activated, run:

```bash
python -m pip install pytest
python -m pytest tests/ -v
```

On Windows without activation, replace `python` in each command with `.\.venv\Scripts\python.exe`.

The three included tests check topic availability, topic details and the recommendation function. A successful run should report three passed tests.

## 8. Project structure

```text
Intelligent_Tutoring_System/
├── README.md
├── app.py
├── database.py
├── ontology_engine.py
├── requirements.txt
├── database/
│   └── students.db
├── ontology/
│   └── python_tutor.owl
└── tests/
    └── test_project.py
```

`app.py` is the main application. `database.py` manages the local SQLite database. `ontology_engine.py` loads the OWL ontology and handles topic recommendations. Keep the database and ontology folders in their original locations. SQLite is included with Python; no separate database server is needed.

## 9. Troubleshooting

| Problem | Solution |
| --- | --- |
| `requirements.txt` or `app.py` not found | Open the inner project folder containing both files. |
| `No module named streamlit` or another missing module | Install dependencies using the same Python executable used to launch the app. |
| Wrong Python interpreter in VS Code | Open the Command Palette (`Cmd+Shift+P` on macOS or `Ctrl+Shift+P` on Windows), select **Python: Select Interpreter**, and choose `.venv`. |
| Port 8501 already in use | Run `python -m streamlit run app.py --server.port 8502` and open `http://localhost:8502`. On Windows without activation use the virtual environment executable instead. |
| Ontology fails to load | Confirm `ontology/python_tutor.owl` exists and Owlready2 is installed. Check About & System Status. |
| Database is read-only | Extract the project to a writable local folder before running it. |

The standard launch command is `python -m streamlit run app.py`; do not launch the application using the ordinary Run Python File button.
