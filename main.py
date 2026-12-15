import db


def get_grade(score):
    if score >= 90:
        return "A", "Excellent!"
    elif score >= 80:
        return "B", "Very Good!"
    elif score >= 70:
        return "C", "Good!"
    elif score >= 60:
        return "D", "Pass"
    else:
        return "F", "Needs Improvement"


def chat(conv_id, text):
    db.save_message(conv_id, "user", text)
    try:
        score = float(text)
    except ValueError:
        answer = "Please type a number between 0 and 100."
    else:
        if score < 0 or score > 100:
            answer = "The score must be between 0 and 100."
        else:
            grade, remark = get_grade(score)
            answer = f"Score: {score} | Grade: {grade} | {remark}"
    db.save_message(conv_id, "assistant", answer)
    print("AI:", answer)


print("===== AI STUDENT GRADE ASSISTANT =====")
db.init_db()

name = input("Enter student name: ").strip()
while name == "":
    name = input("Name can't be empty. Enter student name: ").strip()

user_id = db.get_or_create_user(name)

previous = db.last_conversation(user_id)
if previous is not None:
    print("\n--- Your last conversation ---")
    for role, content in db.last_messages(previous):
        print(f"{role}: {content}")
    print("------------------------------\n")

conv_id = db.new_conversation(user_id)

print("Type an exam score (0-100), or /quit to stop.")
while True:
    text = input("You: ").strip()
    if text == "/quit":
        break
    elif text == "/history":
        for role, content in db.last_messages(conv_id):
            print(f"{role}: {content}")
    elif text.startswith("/note add "):
        db.add_note(user_id, text[10:])
        print("Note saved.")
    elif text == "/notes":
        notes = db.list_notes(user_id)
        if not notes:
            print("No notes.")
        for note_id, content, due in notes:
            print(f"[{note_id}] {content} ({due or 'no date'})")
    elif text.startswith("/done "):
        number = text[6:].strip()
        if number.isdigit():
            db.mark_done(user_id, int(number))
            print("Done.")
        else:
            print("Use: /done <note number>")
    elif text.startswith("/search "):
        results = db.search_messages(user_id, text[8:].strip())
        if not results:
            print("Nothing found.")
        for when, role, content in results:
            print(f"{when} {role}: {content}")
    elif text == "/forget":
        db.delete_conversation(conv_id)
        conv_id = db.new_conversation(user_id)
        print("Conversation forgotten. Starting a new one.")
    elif text == "/stats":
        per_role, per_day, avg_len = db.stats(user_id)
        print("Messages per role:")
        for role, total in per_role:
            print(f"  {role}: {total}")
        print("Messages per day:")
        for day, total in per_day:
            print(f"  {day}: {total}")
        if avg_len is not None:
            print(f"Average message length: {avg_len:.1f} characters")
    elif text.startswith("/"):
        print("Unknown command. Try /notes, /search <word>, /stats or /quit.")
    else:
        chat(conv_id, text)

print("Goodbye!")