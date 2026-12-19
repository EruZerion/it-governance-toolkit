# Security Policy

## Supported versions

| Version | Supported |
| --- | --- |
| 0.1.x | Yes |

## Reporting a vulnerability

Please do **not** open a public issue for a security problem.

Use GitHub's private vulnerability reporting for this repository
("Security" tab, then "Report a vulnerability"), or contact the maintainer
through the GitHub profile [EruZerion](https://github.com/EruZerion).

Include:

- a short description and the potential impact,
- the affected version or commit,
- a minimal reproduction (input JSON, Python snippet, traceback),
- any suggested fix.

You can expect an acknowledgement as soon as practical and an update after
the report has been reviewed.

## Scope

This project is an offline, standard-library-only assessment helper. Relevant
reports include:

- crashes or unbounded resource use caused by malformed questionnaire or
  response JSON,
- validation bypasses that produce silently wrong scores,
- unsafe file handling in report or questionnaire writers,
- injection issues in generated Markdown or CSV output.

The toolkit is not a certified audit tool. Governance methodology questions
and feature requests belong in normal GitHub issues.

## Handling data

Use dummy data in bug reports. Never attach real organisational assessment
data, credentials or personal information.
