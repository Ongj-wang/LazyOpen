from main import (
    ACTION_ALIASES,
    build_open_command,
    complete,
    complete_projects,
    open_project,
    resolve_project_target,
    split_project_spec,
)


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

    command = build_open_command(
        "vscode", "/tmp/demo-project", new_window=True)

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


def test_split_project_spec_handles_subdir(monkeypatch):
    monkeypatch.setattr(
        "main.load_projects",
        lambda: [
            {"name": "welding", "dir": "/tmp/welding", "method": "vscode"},
            {"name": "welding.v2", "dir": "/tmp/welding-v2", "method": "vscode"},
        ],
    )

    assert split_project_spec("welding") == ("welding", None)
    assert split_project_spec("welding.src") == ("welding", "src")
    assert split_project_spec("welding.src.app") == ("welding", "src.app")
    # 完整名称本身是项目时保留原样
    assert split_project_spec("welding.v2") == ("welding.v2", None)
    assert split_project_spec("welding.v2.src") == ("welding.v2", "src")


def test_resolve_project_target_returns_subdir(monkeypatch, tmp_path, capsys):
    subdir = tmp_path / "src" / "utils"
    subdir.mkdir(parents=True)
    monkeypatch.setattr(
        "main.load_projects",
        lambda: [{"name": "welding", "dir": str(
            tmp_path), "method": "vscode"}],
    )

    target, target_dir = resolve_project_target("welding.src/utils")
    assert target["name"] == "welding"
    assert target_dir == subdir.resolve()

    # 子目录不存在时不返回目录
    target, target_dir = resolve_project_target("welding.missing")
    assert target["name"] == "welding"
    assert target_dir is None
    assert "子目录不存在" in capsys.readouterr().out

    # 不允许跳出项目目录
    target, target_dir = resolve_project_target("welding.../outside")
    assert target_dir is None


def test_open_project_opens_subdir(monkeypatch, tmp_path):
    subdir = tmp_path / "src"
    subdir.mkdir()
    monkeypatch.setattr(
        "main.load_projects",
        lambda: [{"name": "welding", "dir": str(
            tmp_path), "method": "vscode"}],
    )
    opened = []
    monkeypatch.setattr(
        "main.build_open_command",
        lambda method, path: opened.append((method, path)) or ["code", path],
    )
    monkeypatch.setattr("main.subprocess.Popen",
                        lambda command, **kwargs: None)

    open_project("welding.src")

    assert opened == [("vscode", str(subdir.resolve()))]


def test_complete_lists_subdirs(monkeypatch, tmp_path, capsys):
    (tmp_path / "src" / "utils").mkdir(parents=True)
    (tmp_path / "src_old").mkdir()
    (tmp_path / "scripts").mkdir()
    (tmp_path / ".hidden").mkdir()
    (tmp_path / "src.txt").write_text("file", encoding="utf-8")
    monkeypatch.setattr(
        "main.load_projects",
        lambda: [{"name": "welding", "dir": str(
            tmp_path), "method": "vscode"}],
    )

    # 只返回目录，过滤文件与隐藏目录，完全匹配项后置
    complete("welding.src")
    assert capsys.readouterr().out.splitlines() == [
        "welding.src_old",
        "welding.src",
    ]

    # 点号后直接列子目录
    complete("welding.")
    assert capsys.readouterr().out.splitlines() == [
        "welding.scripts",
        "welding.src",
        "welding.src_old",
    ]

    # 支持嵌套子目录
    complete("welding.src/ut")
    assert capsys.readouterr().out.splitlines() == ["welding.src/utils"]

    # 越界路径不返回候选
    complete("welding.../")
    assert capsys.readouterr().out == ""


def test_complete_falls_back_to_project_names(monkeypatch, tmp_path, capsys):
    (tmp_path / "src").mkdir()
    monkeypatch.setattr(
        "main.load_projects",
        lambda: [
            {"name": "my.proj", "dir": str(tmp_path), "method": "vscode"},
            {"name": "welding", "dir": str(tmp_path), "method": "vscode"},
        ],
    )

    # 项目名本身含点号时仍能补全项目名
    complete("my.")
    assert capsys.readouterr().out.splitlines() == ["my.proj"]

    # 普通输入补全项目名
    complete("we")
    assert capsys.readouterr().out.splitlines() == ["welding"]
