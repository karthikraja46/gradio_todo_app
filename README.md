
# Gradio To-Do App (with AI-ish helper)

A minimal To-Do list built with **Gradio** (my favorite AI UI toolkit).  
It stores tasks to `tasks.json`, lets you add/complete/delete tasks, and includes a simple "AI helper" that parses a paragraph into tasks (no external model needed).

## Run locally

```bash
pip install -r requirements.txt
python app.py
```

When it launches, Gradio prints a **local URL** and a **public share URL**.  
Open the public URL to access the app from any device while it's running.

## Run in Google Colab (quick share URL)

1. Upload `app.py` and `requirements.txt` to Colab
2. `!pip install -r requirements.txt`
3. `!python app.py`  
   Gradio will display a **public URL** (valid while the cell is running).

## Files
- `app.py` — the Gradio app
- `requirements.txt` — dependencies
- `tasks.json` — created automatically to store tasks

