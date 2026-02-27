"""Generate test fixtures that mimic real Claude Code, Codex CLI, and Cursor storage formats.

These fixtures are based on reverse-engineering the actual formats from:
- ~/.claude/history.jsonl and ~/.claude/projects/<name>/<session>.jsonl
- ~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl
- ~/Library/.../Cursor/User/workspaceStorage/<hash>/state.vscdb
"""
import json
import os
import sqlite3
import time
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent


def generate_claude_fixtures():
    """Generate Claude Code test fixtures.

    Claude Code stores data in two places:
    1. ~/.claude/history.jsonl - global prompt log (one line per user prompt)
       Fields: display, pastedContents, timestamp, project
    2. ~/.claude/projects/<project-name>/<session-id>.jsonl - full session transcripts
       Line types: queue-operation, progress, user, assistant
    """
    project_dir = FIXTURES_DIR / "claude"
    project_dir.mkdir(exist_ok=True)

    # --- history.jsonl (global prompt index) ---
    history = [
        {"display": "create a hello world app", "pastedContents": {}, "timestamp": 1700000000000, "project": "/Users/test/my-app"},
        {"display": "add a login page", "pastedContents": {}, "timestamp": 1700000100000, "project": "/Users/test/my-app"},
        {"display": "fix the CSS bug", "pastedContents": {}, "timestamp": 1700000200000, "project": "/Users/test/my-app"},
        {"display": "add unit tests", "pastedContents": {}, "timestamp": 1700000300000, "project": "/Users/test/my-app"},
        {"display": "deploy to production", "pastedContents": {}, "timestamp": 1700000400000, "project": "/Users/test/my-app"},
        # Different project
        {"display": "init the backend", "pastedContents": {}, "timestamp": 1700000500000, "project": "/Users/test/backend"},
        {"display": "add REST endpoints", "pastedContents": {}, "timestamp": 1700000600000, "project": "/Users/test/backend"},
        {"display": "add database models", "pastedContents": {}, "timestamp": 1700000700000, "project": "/Users/test/backend"},
    ]
    with open(project_dir / "history.jsonl", "w") as f:
        for entry in history:
            f.write(json.dumps(entry) + "\n")

    # --- Session files ---
    sessions_dir = project_dir / "projects" / "-Users-test-my-app"
    sessions_dir.mkdir(parents=True, exist_ok=True)

    session1 = [
        {"type": "queue-operation", "operation": "dequeue", "timestamp": "2025-01-01T10:00:00.000Z", "sessionId": "sess-001"},
        {"type": "progress", "timestamp": "2025-01-01T10:00:01.000Z"},
        {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": "create a hello world app"}]}, "timestamp": "2025-01-01T10:00:02.000Z"},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "I'll create a hello world app for you."}]}, "timestamp": "2025-01-01T10:00:03.000Z"},
        {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": "add a login page"}]}, "timestamp": "2025-01-01T10:00:04.000Z"},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Adding a login page now."}]}, "timestamp": "2025-01-01T10:00:05.000Z"},
    ]
    session2 = [
        {"type": "queue-operation", "operation": "dequeue", "timestamp": "2025-01-02T10:00:00.000Z", "sessionId": "sess-002"},
        {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": "fix the CSS bug"}]}, "timestamp": "2025-01-02T10:00:01.000Z"},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Fixed."}]}, "timestamp": "2025-01-02T10:00:02.000Z"},
        {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": "add unit tests"}]}, "timestamp": "2025-01-02T10:00:03.000Z"},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Added tests."}]}, "timestamp": "2025-01-02T10:00:04.000Z"},
        {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": "deploy to production"}]}, "timestamp": "2025-01-02T10:00:05.000Z"},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Deployed."}]}, "timestamp": "2025-01-02T10:00:06.000Z"},
    ]

    with open(sessions_dir / "sess-001.jsonl", "w") as f:
        for entry in session1:
            f.write(json.dumps(entry) + "\n")
    with open(sessions_dir / "sess-002.jsonl", "w") as f:
        for entry in session2:
            f.write(json.dumps(entry) + "\n")

    # sessions-index.json (matches real Claude Code format)
    index = {
        "version": 1,
        "entries": [
            {
                "sessionId": "sess-001",
                "fullPath": str(sessions_dir / "sess-001.jsonl"),
                "firstPrompt": "create a hello world app",
                "messageCount": 4,
                "created": "2025-01-01T10:00:00.000Z",
                "modified": "2025-01-01T10:00:05.000Z",
                "gitBranch": "main",
                "projectPath": "/Users/test/my-app",
            },
            {
                "sessionId": "sess-002",
                "fullPath": str(sessions_dir / "sess-002.jsonl"),
                "firstPrompt": "fix the CSS bug",
                "messageCount": 6,
                "created": "2025-01-02T10:00:00.000Z",
                "modified": "2025-01-02T10:00:06.000Z",
                "gitBranch": "feature/tests",
                "projectPath": "/Users/test/my-app",
            },
        ]
    }
    with open(sessions_dir / "sessions-index.json", "w") as f:
        json.dump(index, f, indent=2)

    # Backend project (for multi-project testing)
    backend_dir = project_dir / "projects" / "-Users-test-backend"
    backend_dir.mkdir(parents=True, exist_ok=True)
    session3 = [
        {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": "init the backend"}]}, "timestamp": "2025-01-03T10:00:00.000Z"},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Done."}]}, "timestamp": "2025-01-03T10:00:01.000Z"},
        {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": "add REST endpoints"}]}, "timestamp": "2025-01-03T10:00:02.000Z"},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Done."}]}, "timestamp": "2025-01-03T10:00:03.000Z"},
        {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": "add database models"}]}, "timestamp": "2025-01-03T10:00:04.000Z"},
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Done."}]}, "timestamp": "2025-01-03T10:00:05.000Z"},
    ]
    with open(backend_dir / "sess-003.jsonl", "w") as f:
        for entry in session3:
            f.write(json.dumps(entry) + "\n")


def generate_codex_fixtures():
    """Generate Codex CLI test fixtures.

    Codex stores sessions in ~/.codex/sessions/YYYY/MM/DD/rollout-<timestamp>-<session-id>.jsonl
    Each file has:
    - session_meta (type=session_meta, payload has cwd, id, etc.)
    - response_item (type=response_item, payload has role=user/assistant/developer)
    - event_msg / turn_context
    """
    codex_dir = FIXTURES_DIR / "codex" / "sessions" / "2025" / "01" / "15"
    codex_dir.mkdir(parents=True, exist_ok=True)

    session = [
        {"timestamp": "2025-01-15T10:00:00.000Z", "type": "session_meta", "payload": {
            "id": "session-codex-001", "cwd": "/Users/test/my-app",
            "originator": "codex_cli_rs", "cli_version": "0.87.0",
        }},
        {"timestamp": "2025-01-15T10:00:01.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "developer", "content": [{"type": "input_text", "text": "<permissions>sandbox stuff</permissions>"}]
        }},
        {"timestamp": "2025-01-15T10:00:02.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "user", "content": [{"type": "input_text", "text": "# AGENTS.md instructions\nsystem stuff"}]
        }},
        # Actual user prompts
        {"timestamp": "2025-01-15T10:00:03.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "user", "content": [{"type": "input_text", "text": "build me a todo app"}]
        }},
        {"timestamp": "2025-01-15T10:00:04.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "I'll build a todo app."}]
        }},
        {"timestamp": "2025-01-15T10:00:05.000Z", "type": "turn_context", "payload": {}},
        {"timestamp": "2025-01-15T10:00:06.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "user", "content": [{"type": "input_text", "text": "add dark mode"}]
        }},
        {"timestamp": "2025-01-15T10:00:07.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "Dark mode added."}]
        }},
        {"timestamp": "2025-01-15T10:00:08.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "user", "content": [{"type": "input_text", "text": "add persistence"}]
        }},
        {"timestamp": "2025-01-15T10:00:09.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "Persistence added."}]
        }},
    ]

    with open(codex_dir / "rollout-2025-01-15T10-00-00-session-codex-001.jsonl", "w") as f:
        for entry in session:
            f.write(json.dumps(entry) + "\n")

    # Second session for a different project
    codex_dir2 = FIXTURES_DIR / "codex" / "sessions" / "2025" / "01" / "16"
    codex_dir2.mkdir(parents=True, exist_ok=True)

    session2 = [
        {"timestamp": "2025-01-16T10:00:00.000Z", "type": "session_meta", "payload": {
            "id": "session-codex-002", "cwd": "/Users/test/backend",
        }},
        {"timestamp": "2025-01-16T10:00:01.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "user", "content": [{"type": "input_text", "text": "setup express server"}]
        }},
        {"timestamp": "2025-01-16T10:00:02.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "Done."}]
        }},
        {"timestamp": "2025-01-16T10:00:03.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "user", "content": [{"type": "input_text", "text": "add auth middleware"}]
        }},
        {"timestamp": "2025-01-16T10:00:04.000Z", "type": "response_item", "payload": {
            "type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "Done."}]
        }},
    ]

    with open(codex_dir2 / "rollout-2025-01-16T10-00-00-session-codex-002.jsonl", "w") as f:
        for entry in session2:
            f.write(json.dumps(entry) + "\n")


def generate_cursor_fixtures():
    """Generate Cursor test fixtures.

    Cursor stores data in SQLite databases at:
    ~/Library/.../Cursor/User/workspaceStorage/<md5-hash>/state.vscdb
    With a workspace.json mapping the hash to a folder path.

    Key tables: ItemTable with keys like 'composer.composerData', 'aiService.prompts'
    """
    cursor_dir = FIXTURES_DIR / "cursor"

    # Workspace 1 - my-app
    ws1_dir = cursor_dir / "workspaceStorage" / "abc123hash"
    ws1_dir.mkdir(parents=True, exist_ok=True)

    with open(ws1_dir / "workspace.json", "w") as f:
        json.dump({"folder": "file:///Users/test/my-app"}, f)

    db_path = ws1_dir / "state.vscdb"
    conn = sqlite3.connect(str(db_path))
    conn.execute("CREATE TABLE IF NOT EXISTS ItemTable (key TEXT PRIMARY KEY, value TEXT)")

    composer_data = {
        "allComposers": [
            {"type": "head", "composerId": "comp-001", "name": "Initial setup", "createdAt": 1700000000000, "lastUpdatedAt": 1700000100000, "unifiedMode": "agent"},
            {"type": "head", "composerId": "comp-002", "name": "Add features", "createdAt": 1700000200000, "lastUpdatedAt": 1700000300000, "unifiedMode": "agent"},
            {"type": "head", "composerId": "comp-003", "name": "Bug fixes", "createdAt": 1700000400000, "lastUpdatedAt": 1700000500000, "unifiedMode": "chat"},
            {"type": "head", "composerId": "comp-004", "name": "Styling", "createdAt": 1700000600000, "lastUpdatedAt": 1700000700000, "unifiedMode": "agent"},
        ],
        "selectedComposerId": "comp-004"
    }
    conn.execute("INSERT OR REPLACE INTO ItemTable (key, value) VALUES (?, ?)",
                 ("composer.composerData", json.dumps(composer_data)))

    # Also store some chat data
    chat_data = json.dumps([
        {"role": "user", "text": "how do I center a div?"},
        {"role": "assistant", "text": "Use flexbox..."},
        {"role": "user", "text": "thanks, now how about grid?"},
        {"role": "assistant", "text": "CSS Grid works like..."},
    ])
    conn.execute("INSERT OR REPLACE INTO ItemTable (key, value) VALUES (?, ?)",
                 ("workbench.panel.aichat.chatdata", chat_data))

    conn.commit()
    conn.close()

    # Workspace 2 - backend (empty, no AI usage)
    ws2_dir = cursor_dir / "workspaceStorage" / "def456hash"
    ws2_dir.mkdir(parents=True, exist_ok=True)
    with open(ws2_dir / "workspace.json", "w") as f:
        json.dump({"folder": "file:///Users/test/backend"}, f)
    conn2 = sqlite3.connect(str(ws2_dir / "state.vscdb"))
    conn2.execute("CREATE TABLE IF NOT EXISTS ItemTable (key TEXT PRIMARY KEY, value TEXT)")
    conn2.commit()
    conn2.close()


if __name__ == "__main__":
    generate_claude_fixtures()
    generate_codex_fixtures()
    generate_cursor_fixtures()
    print("Fixtures generated successfully!")
