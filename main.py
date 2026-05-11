from groq import Groq
from dotenv import load_dotenv
import os
import json
from datetime import datetime
import time

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

NOTES_FILE = "notes.json"

# ── COLORS (minimal) ──────────────────────────────────────────────────────────
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
RED    = "\033[91m"
BOLD   = "\033[1m"
RESET  = "\033[0m"
DIM    = "\033[2m"

# ── NOTES FUNCTIONS ───────────────────────────────────────────────────────────
def load_notes():
    if not os.path.exists(NOTES_FILE):
        return []
    with open(NOTES_FILE, "r") as f:
        return json.load(f)

def save_notes(notes):
    with open(NOTES_FILE, "w") as f:
        json.dump(notes, f, indent=4)

def add_note(topic, content):
    notes = load_notes()
    note = {
        "id": len(notes) + 1,
        "topic": topic,
        "content": content,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    notes.append(note)
    save_notes(notes)
    return note

def view_notes():
    notes = load_notes()
    if not notes:
        print(f"\n{YELLOW}📭 No notes yet. Add your first note!{RESET}\n")
        return
    print(f"\n{BOLD}{CYAN}── Your Study Notes ──────────────────────────────{RESET}\n")
    for note in notes:
        print(f"{BOLD}#{note['id']} — {note['topic']}{RESET}")
        print(f"{DIM}{note['date']}{RESET}")
        print(f"{note['content']}")
        print(f"{DIM}{'─'*50}{RESET}\n")

def delete_note(note_id):
    notes = load_notes()
    original_length = len(notes)
    notes = [n for n in notes if n["id"] != note_id]
    if len(notes) == original_length:
        print(f"\n{RED}❌ Note #{note_id} not found.{RESET}\n")
        return
    # Re-number notes after deletion
    for i, note in enumerate(notes):
        note["id"] = i + 1
    save_notes(notes)
    print(f"\n{GREEN}✅ Note #{note_id} deleted.{RESET}\n")

def search_notes(keyword):
    notes = load_notes()
    results = [n for n in notes if keyword.lower() in n["topic"].lower() 
               or keyword.lower() in n["content"].lower()]
    if not results:
        print(f"\n{YELLOW}🔍 No notes found for '{keyword}'{RESET}\n")
        return []
    return results

# ── AI FUNCTIONS ──────────────────────────────────────────────────────────────
def build_context(notes):
    if not notes:
        return "No notes available."
    context = ""
    for note in notes:
        context += f"Topic: {note['topic']}\n"
        context += f"Content: {note['content']}\n"
        context += f"Date: {note['date']}\n\n"
    return context

def ask_ai_about_notes(question, notes):
    context = build_context(notes)
    system_prompt = f"""You are a helpful study assistant. 
You have access to the user's personal study notes below.
Answer questions ONLY based on these notes.
If the answer is not in the notes, say so clearly.
Be concise and helpful.

USER'S STUDY NOTES:
{context}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ]
    )
    return response.choices[0].message.content

def ask_ai_specific_note(question, note):
    system_prompt = f"""You are a helpful study assistant.
Answer the question based ONLY on this specific note:

Topic: {note['topic']}
Content: {note['content']}

Be concise and helpful."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ]
    )
    return response.choices[0].message.content

# ── PRINT HEADER ──────────────────────────────────────────────────────────────
def print_header():
    os.system('cls' if os.name == 'nt' else 'clear')
    print(f"\n{BOLD}{CYAN}{'='*55}{RESET}")
    print(f"{BOLD}{CYAN}   📚  AI Study Notes Assistant{RESET}")
    print(f"{BOLD}{CYAN}   Save notes. Ask AI. Learn smarter.{RESET}")
    print(f"{BOLD}{CYAN}{'='*55}{RESET}\n")

def print_menu():
    notes = load_notes()
    count = len(notes)
    print(f"{DIM}   You have {count} note{'s' if count != 1 else ''} saved.{RESET}\n")
    print(f"{BOLD}What do you want to do?{RESET}\n")
    print(f"  {GREEN}{BOLD}1.{RESET} 📝  Add a new note")
    print(f"  {CYAN}{BOLD}2.{RESET} 📖  View all notes")
    print(f"  {YELLOW}{BOLD}3.{RESET} 🤖  Ask AI about all notes")
    print(f"  {YELLOW}{BOLD}4.{RESET} 🔍  Ask AI about a specific note")
    print(f"  {CYAN}{BOLD}5.{RESET} 🔎  Search notes by keyword")
    print(f"  {RED}{BOLD}6.{RESET} 🗑️   Delete a note")
    print(f"  {DIM}7.  🚪  Exit{RESET}")
    print(f"\n{DIM}{'─'*55}{RESET}")

# ── LOADING ───────────────────────────────────────────────────────────────────
def loading():
    print(f"\n{YELLOW}⏳ AI is thinking", end='', flush=True)
    for _ in range(3):
        time.sleep(0.4)
        print(".", end='', flush=True)
    print(f"{RESET}\n")

# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    print_header()

    while True:
        print_menu()
        choice = input(f"\n{BOLD}Enter choice (1-7): {RESET}").strip()

        # ── ADD NOTE ──
        if choice == "1":
            print(f"\n{BOLD}{GREEN}── Add New Note ──────────────────────────────────{RESET}\n")
            topic = input("Topic (e.g. RAG Systems, Transformers): ").strip()
            if not topic:
                print(f"{RED}❌ Topic cannot be empty.{RESET}")
                continue
            print("Content (paste your notes, press Enter twice when done):")
            lines = []
            while True:
                line = input()
                if line == "":
                    if lines:
                        break
                else:
                    lines.append(line)
            content = "\n".join(lines)
            note = add_note(topic, content)
            print(f"\n{GREEN}✅ Note #{note['id']} saved successfully!{RESET}\n")

        # ── VIEW NOTES ──
        elif choice == "2":
            view_notes()

        # ── ASK AI ABOUT ALL NOTES ──
        elif choice == "3":
            notes = load_notes()
            if not notes:
                print(f"\n{YELLOW}📭 No notes yet. Add some notes first!{RESET}\n")
                continue
            print(f"\n{BOLD}{YELLOW}── Ask AI About All Your Notes ───────────────────{RESET}\n")
            question = input("Your question: ").strip()
            if not question:
                continue
            loading()
            answer = ask_ai_about_notes(question, notes)
            print(f"{BOLD}{GREEN}AI Answer:{RESET}\n{answer}\n")
            print(f"{DIM}{'─'*55}{RESET}\n")

        # ── ASK AI ABOUT SPECIFIC NOTE ──
        elif choice == "4":
            notes = load_notes()
            if not notes:
                print(f"\n{YELLOW}📭 No notes yet. Add some notes first!{RESET}\n")
                continue
            view_notes()
            try:
                note_id = int(input("Enter note number to ask about: ").strip())
                note = next((n for n in notes if n["id"] == note_id), None)
                if not note:
                    print(f"{RED}❌ Note not found.{RESET}\n")
                    continue
                print(f"\n{BOLD}{YELLOW}── Asking about: {note['topic']} ─────────────────{RESET}\n")
                question = input("Your question: ").strip()
                if not question:
                    continue
                loading()
                answer = ask_ai_specific_note(question, note)
                print(f"{BOLD}{GREEN}AI Answer:{RESET}\n{answer}\n")
                print(f"{DIM}{'─'*55}{RESET}\n")
            except ValueError:
                print(f"{RED}❌ Please enter a valid number.{RESET}\n")

        # ── SEARCH NOTES ──
        elif choice == "5":
            print(f"\n{BOLD}{CYAN}── Search Notes ──────────────────────────────────{RESET}\n")
            keyword = input("Enter keyword to search: ").strip()
            if not keyword:
                continue
            results = search_notes(keyword)
            if results:
                print(f"\n{GREEN}Found {len(results)} note(s):{RESET}\n")
                for note in results:
                    print(f"{BOLD}#{note['id']} — {note['topic']}{RESET}")
                    print(f"{DIM}{note['date']}{RESET}")
                    print(f"{note['content']}\n")
                    print(f"{DIM}{'─'*50}{RESET}\n")

        # ── DELETE NOTE ──
        elif choice == "6":
            view_notes()
            try:
                note_id = int(input("Enter note number to delete: ").strip())
                confirm = input(f"{RED}Are you sure? (yes/no): {RESET}").strip().lower()
                if confirm == "yes":
                    delete_note(note_id)
                else:
                    print(f"{YELLOW}Cancelled.{RESET}\n")
            except ValueError:
                print(f"{RED}❌ Please enter a valid number.{RESET}\n")

        # ── EXIT ──
        elif choice == "7":
            print(f"\n{GREEN}👋 Goodbye! Keep studying! 🚀{RESET}\n")
            break

        else:
            print(f"\n{RED}❌ Invalid choice. Enter 1-7.{RESET}\n")

        input(f"{DIM}Press Enter to continue...{RESET}")
        print_header()

if __name__ == "__main__":
    main()