
import gradio as gr
import json
from datetime import datetime
from typing import List, Dict

DATA_PATH = "tasks.json"

def load_tasks() -> List[Dict]:
    try:
        with open(DATA_PATH, "r") as f:
            return json.load(f)
    except Exception:
        return []

def save_tasks(tasks: List[Dict]):
    with open(DATA_PATH, "w") as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)

def add_task(task_text, priority, due_date):
    tasks = load_tasks()
    if not task_text or not task_text.strip():
        return gr.update(value="Please enter a task."), tasks, render_table(tasks)
    new_task = {
        "id": int(datetime.now().timestamp()*1000),
        "task": task_text.strip(),
        "priority": priority,
        "due": due_date if due_date else "",
        "done": False,
        "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    tasks.append(new_task)
    save_tasks(tasks)
    return "", tasks, render_table(tasks)

def toggle_done(task_id):
    tasks = load_tasks()
    for t in tasks:
        if str(t["id"]) == str(task_id):
            t["done"] = not t["done"]
            break
    save_tasks(tasks)
    return tasks, render_table(tasks)

def delete_task(task_id):
    tasks = load_tasks()
    tasks = [t for t in tasks if str(t["id"]) != str(task_id)]
    save_tasks(tasks)
    return tasks, render_table(tasks)

def clear_all():
    save_tasks([])
    return [], render_table([])

def render_table(tasks: List[Dict]):
    if not tasks:
        return "No tasks yet. Add one above!"
    # Simple markdown table
    header = "| ID | Task | Priority | Due | Done | Created |\n|---|---|---|---|---|---|"
    rows = []
    for t in tasks:
        rows.append(f"| {t['id']} | {t['task']} | {t['priority']} | {t['due'] or ''} | {'✅' if t['done'] else '❌'} | {t['created']} |")
    return header + "\n" + "\n".join(rows)

def ai_extract_tasks(paragraph):
    """
    'AI' helper: converts natural language text into actionable tasks.
    Heuristic approach to keep it dependency-free.
    Splits by ., ;, or new line, trims, and keeps non-trivial fragments.
    Detects simple due hints like 'tomorrow', 'today', 'next week'.
    """
    if not paragraph or not paragraph.strip():
        return []
    import re
    chunks = re.split(r"[.;\n]", paragraph)
    tasks = []
    for c in chunks:
        c2 = c.strip("-•* \t").strip()
        if len(c2) < 3:
            continue
        # Basic due inference
        due = ""
        lc = c2.lower()
        today = datetime.now().strftime("%Y-%m-%d")
        if "today" in lc:
            due = today
        elif "tomorrow" in lc:
            due = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        elif "next week" in lc:
            due = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        # Priority inference
        priority = "Medium"
        if any(k in lc for k in ["urgent", "asap", "immediately", "high priority"]):
            priority = "High"
        elif any(k in lc for k in ["low priority", "someday"]):
            priority = "Low"
        tasks.append({"task": c2, "priority": priority, "due": due})
    return tasks

def bulk_add(tasks_to_add):
    """
    tasks_to_add: list of dicts with keys task, priority, due
    """
    tasks = load_tasks()
    for t in tasks_to_add:
        new_task = {
            "id": int(datetime.now().timestamp()*1000),
            "task": (t.get("task") or "").strip(),
            "priority": t.get("priority") or "Medium",
            "due": t.get("due") or "",
            "done": False,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        if new_task["task"]:
            tasks.append(new_task)
    save_tasks(tasks)
    return [], tasks, render_table(tasks)

with gr.Blocks(title="AI-powered To-Do (Gradio)") as demo:
    gr.Markdown("# ✅ To-Do List — Gradio\nA minimal, clean To-Do app with a simple AI helper to extract tasks from text.\n\n- Add tasks with priority and due date\n- Toggle done / delete by ID\n- Use the AI Helper to parse a paragraph into tasks\n- Data is stored in `tasks.json` in the working directory")
    with gr.Row():
        task_text = gr.Textbox(label="Task")
        priority = gr.Dropdown(["High", "Medium", "Low"], value="Medium", label="Priority")
        due_date = gr.Textbox(label="Due (YYYY-MM-DD)", placeholder="2025-09-15")
    add_btn = gr.Button("Add Task")
    status = gr.Textbox(label="Status", interactive=False)
    tasks_state = gr.State([])
    table = gr.Markdown(render_table(load_tasks()))

    add_btn.click(add_task, [task_text, priority, due_date], [task_text, tasks_state, table])

    gr.Markdown("### Manage by ID")
    with gr.Row():
        toggle_id = gr.Textbox(label="Task ID to Toggle Done")
        toggle_btn = gr.Button("Toggle Done")
    toggle_btn.click(toggle_done, [toggle_id], [tasks_state, table])

    with gr.Row():
        delete_id = gr.Textbox(label="Task ID to Delete")
        delete_btn = gr.Button("Delete")
    delete_btn.click(delete_task, [delete_id], [tasks_state, table])

    clear_btn = gr.Button("Clear All Tasks")
    clear_btn.click(lambda: clear_all(), None, [tasks_state, table])

    gr.Markdown("### 🤖 AI Helper: Paste a paragraph and extract tasks")
    paragraph = gr.Textbox(lines=4, label="Paragraph with tasks, e.g., 'Urgent: pay rent today; email John tomorrow; clean desk next week'")
    extract_btn = gr.Button("Extract Tasks")
    extracted = gr.Dataframe(headers=["task", "priority", "due"], datatype=["str", "str", "str"], interactive=True)
    extract_btn.click(ai_extract_tasks, [paragraph], [extracted])

    bulk_add_btn = gr.Button("Add Extracted Tasks")
    bulk_add_btn.click(bulk_add, [extracted], [extracted, tasks_state, table])

demo.queue()

if __name__ == "__main__":
    # Use share=True to get a public URL when running locally/colab
    demo.launch(share=True)
