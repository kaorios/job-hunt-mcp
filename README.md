# Job hunting with Obsidian MCP

An MCP server that reads job application notes stored as Markdown in an Obsidian vault.

It validates each note against a fixed format and fails loudly when an AI agent　(or a human) breaks it, so mistakes are noticed instead of silently ignored.

## Vault layout

Point `JOB_HUNT_VAULT` at a folder with the following structure.
Only `companies/` is read; everything else in the vault is ignored.

```
<JOB_HUNT_VAULT>/
└── companies/
    ├── acme/
    │   └── application.md
    └── example-inc/
        └── application.md
```

- Each company has its own folder. The folder name is free-form.
- Each folder must contain an `application.md`. A folder without one is reported as an error.
- Folders starting with `.` (e.g. `.git`) are ignored.
- The company name is taken from the `company` field in the frontmatter, not from the folder name.
  It must be unique across all notes.

## Setup

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/<your-account>/job-hunt-mcp.git
cd job-hunt-mcp
uv sync
```

### Claude Desktop

Add the server to `claude_desktop_config.json`
(macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`).

```json
{
	"mcpServers": {
		"job-hunt": {
			"command": "/absolute/path/to/uv",
			"args": ["--directory", "/path/to/job-hunt-mcp", "run", "job-hunt-mcp"],
			"env": {
				"JOB_HUNT_VAULT": "/path/to/your/vault"
			}
		}
	}
}
```

- Use the absolute path to `uv` (run `which uv` to find it).
  Claude Desktop does not use your shell's `PATH`.
- `--directory` makes uv use this project's environment, so all dependencies are available.
- Fully quit and restart Claude Desktop after editing the file.

### Claude Code

```bash
claude mcp add job-hunt -e JOB_HUNT_VAULT=/path/to/your/vault -- uv --directory /path/to/job-hunt-mcp run job-hunt-mcp
```

## Company Markdown format

```
---

company: Acme
company_url: https://acme.example
job_url: https://acme.example/jobs/123
status: 書類選考
applied_on: 2026-11-20
next_action: 一次面談の日程を返信する
next_action_on: 2026-12-03
updated_on: 2026-11-28
---

## 概要

（会社の概要）

## メモ

（思いついたこと）

## 選考の記録

- 2026-11-20 応募
- 2026-11-28 書類通過の連絡
```

## Commands for development

```
mise run inspect
mise run test
mise run lint
mise run fmt
```
