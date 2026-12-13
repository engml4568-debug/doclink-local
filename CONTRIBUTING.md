# Contributing

Thank you for trying this early project. Bug reports, clearer Korean/English
messages, and small fixes are useful contributions.

## Report a bug

Open an issue in this repository with your Python version, operating system,
command, a minimal Markdown example, expected result, and actual output.
Remove private paths, keys, and personal data from examples.

## Make a change

1. Fork and clone the repository, then create a branch.
2. Keep the change focused. For bug fixes, add a test showing the problem.
3. Run `python3 -m unittest discover -s tests -v` locally.
4. Run `python3 -m doclink_local .` to check documentation paths.
5. Open a pull request explaining the user-visible change and checks you ran.

There are no third-party runtime or test dependencies. Start with
[core.py](doclink_local/core.py) for parsing and path checks, or
[cli.py](doclink_local/cli.py) for output and arguments.

AI-assisted contributions are welcome when reviewed by the contributor. State
relevant assistance in the pull request and verify claims with reproducible tests.
Please communicate respectfully; constructive reports do not need a code fix.
