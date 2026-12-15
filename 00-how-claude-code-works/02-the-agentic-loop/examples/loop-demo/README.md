# loop-demo

A tiny Python project with **one deliberate bug**, used in [0.2 The agentic loop](../../README.md) so you can watch Claude Code gather context, act and verify.

It needs only Python 3, with no packages to install.

```bash
python3 -m unittest -v     # one test fails on purpose
```

Don't fix the bug yourself and don't read the spoiler below: let Claude find it.

<details>
<summary>Spoiler</summary>

`slugify` keeps the original letter case, so `"Hello World"` becomes `"Hello-World"` instead of `"hello-world"`.

</details>
