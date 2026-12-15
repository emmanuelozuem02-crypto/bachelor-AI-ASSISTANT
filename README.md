# AI Student Grade Assistant

A Python assistant that grades exam scores (0-100) and remembers
everything in a SQLite database.

## How to run

1. Install Python 3. SQLite is built in, so there is nothing else to install.
2. Open a terminal in this folder.
3. Run: `python3 main.py`
4. Enter your name, then type a score from 0 to 100.

The database file `assistant.db` is created automatically on the first run.

## Commands

- `/history`: show the messages of the current conversation
- `/note add <text>`: save a note
- `/notes`: list your open notes
- `/done <number>`: mark a note as done
- `/search <word>`: search your old messages
- `/forget`: delete the current conversation
- `/stats`: messages per role, per day, and average length
- `/quit`: stop the program

## Files

- `main.py`: the assistant and its commands
- `db.py`: every database function
- `schema.sql`: the 4 tables (users, conversations, messages, notes)
- `queries.sql`: 11 commented test queries, with joins and GROUP BY
- `assistant.db`: the database, created automatically

## Design choices

- Every query uses `?` placeholders, so user text can never run as SQL.
- Each user only sees their own messages and notes.
- All SQL is in `db.py`. `main.py` only calls its functions.

Author: Emmanuel