"""Mock email inbox + tools for listing and summarising emails.

Swap `_MOCK_INBOX` and the two functions below for real Gmail/Outlook API calls
when you're ready to go live — the tool interface (arguments in, string out)
stays the same.
"""

from langchain_core.tools import tool

_MOCK_INBOX = [
    {
        "id": "1",
        "from": "Priya Sharma <priya@company.com>",
        "subject": "Q3 report — need this by EOD",
        "body": (
            "Hi, can you send me the Q3 numbers before end of day? "
            "Client call is tomorrow morning and I need to prep."
        ),
        "unread": True,
        "urgent": True,
    },
    {
        "id": "2",
        "from": "GitHub <notifications@github.com>",
        "subject": "[repo] New pull request opened",
        "body": "A new pull request #42 was opened on your repository.",
        "unread": True,
        "urgent": False,
    },
    {
        "id": "3",
        "from": "Newsletter <news@techdigest.com>",
        "subject": "This week in AI",
        "body": "Top 10 AI stories this week, curated for you.",
        "unread": True,
        "urgent": False,
    },
    {
        "id": "4",
        "from": "Rahul Mehta <rahul@company.com>",
        "subject": "Lunch tomorrow?",
        "body": "Free for lunch tomorrow at 1pm? Want to catch up.",
        "unread": True,
        "urgent": False,
    },
]


@tool
def list_emails(unread_only: str = "true") -> str:
    """List emails in the inbox. Set unread_only to 'false' to include read emails too.
    Returns each email's id, sender, subject, and whether it looks urgent."""
    only_unread = str(unread_only).lower() not in ("false", "0", "no")
    emails = [e for e in _MOCK_INBOX if e["unread"] or not only_unread]
    if not emails:
        return "No emails found."
    lines = [
        f"id={e['id']} | from={e['from']} | subject={e['subject']!r} | urgent={e['urgent']}"
        for e in emails
    ]
    return "\n".join(lines)


@tool
def get_email(email_id: str) -> str:
    """Fetch the full body of a single email by its id (use list_emails first to get ids)."""
    for e in _MOCK_INBOX:
        if e["id"] == email_id:
            return f"From: {e['from']}\nSubject: {e['subject']}\n\n{e['body']}"
    return f"No email found with id={email_id}"


@tool
def draft_reply(email_id: str, key_point: str) -> str:
    """Draft a short reply to the email with the given id, built around key_point
    (a short instruction like 'confirm I will send it by 5pm'). Does not send anything —
    just returns draft text for the user to review."""
    for e in _MOCK_INBOX:
        if e["id"] == email_id:
            return (
                f"Draft reply to {e['from']} (Re: {e['subject']}):\n\n"
                f"Hi, thanks for the note — {key_point.strip().rstrip('.')}.\n\n"
                f"Best,\nYou"
            )
    return f"No email found with id={email_id}"


EMAIL_TOOLS = [list_emails, get_email, draft_reply]
