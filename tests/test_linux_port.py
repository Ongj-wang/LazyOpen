from main import ACTION_ALIASES, build_open_command, complete_projects


def test_action_aliases_include_short_forms():
    assert ACTION_ALIASES["-o"] == "-open"
    assert ACTION_ALIASES["-f"] == "-folder"


def test_build_open_command_accepts_linux_vscode_aliases(monkeypatch):
    def fake_which(command):
        linux_commands = {
            "code-insiders": "/usr/bin/code-insiders",
            "cursor": "/usr/bin/cursor",
        }
        return linux_commands.get(command)

    monkeypatch.setattr("main.shutil.which", fake_which)

    command = build_open_command("vscode", "/tmp/demo-project", new_window=True)

    assert command is not None
    assert command[0] in {"/usr/bin/code-insiders", "/usr/bin/cursor"}
    assert command[1] == "-n"
    assert command[2] == "/tmp/demo-project"


def test_complete_projects_puts_exact_match_after_prefix_matches(monkeypatch, capsys):
    monkeypatch.setattr(
        "main.load_projects",
        lambda: [
            {"name": "welding", "dir": "/tmp/welding", "method": "vscode"},
            {"name": "welding2", "dir": "/tmp/welding2", "method": "qoder"},
        ],
    )

    complete_projects("welding")

    assert capsys.readouterr().out.splitlines() == ["welding2", "welding"]
