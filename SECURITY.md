# Security policy

This repository is a position paper with a reference model, generators and a small teaching
sample (`sample/minifactory`). The sample's sandbox is explicitly **not** a security boundary.

## Reporting a vulnerability

Use GitHub's private vulnerability reporting: **Security → Report a vulnerability** on this
repository. Please do not open a public issue for a security problem.

In scope: the generator and checker scripts, the site's Markdown viewer (`site-src/`, which renders
repository Markdown through DOMPurify), the GitHub Actions workflows, and anything in this
repository that leaks private names, hosts or paths (see the privacy note in `README.md`).

You can expect an acknowledgement within five business days.
