# Problem Hub

The Problem Hub is available from the main navigation. Visitors can submit public or private statements and supporting files. Public statements appear after review. Visitors can propose solutions to open statements. Accepted solutions move a statement to Solved problems.

Names and affiliations are self-reported. Google sign-in is not included. Private records and attachments are available to the review team through the server's local review commands.

## Review

Run these commands from the app directory on the server that hosts the database.

```text
python problem_hub.py list
python problem_hub.py show problem RECORD_ID
python problem_hub.py attachment problem RECORD_ID output.pdf
python problem_hub.py review problem RECORD_ID open
python problem_hub.py review problem RECORD_ID reject
python problem_hub.py show solution RECORD_ID
python problem_hub.py review solution RECORD_ID accept
python problem_hub.py review solution RECORD_ID reject
python problem_hub.py review problem RECORD_ID solve
```

The `solve` action also supports private problems. Private problems never appear on the public board. Review the content before opening or marking a public problem solved. Attachment export creates a new file and will not overwrite an existing one.

## Hosting and notifications

The database defaults to `data/problem_hub.sqlite3` beside the app. For hosting, set `IDEA_LAB_HUB_DB` to a path on a persistent disk accessible to the Streamlit service. Ephemeral hosting will lose records on restart. Review commands must use the same database path. Arrange backups for the disk.

Notifications use the existing contact email service and its configured receiver. A saved record remains in the review list if email delivery fails or is unconfirmed. The `notified` column indicates whether the service confirmed the notification. The team can review pending records from the server even when email is unavailable.

Run `python -m unittest test_problem_hub.py` for the local workflow tests.
