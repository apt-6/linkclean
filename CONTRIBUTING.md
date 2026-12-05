# Contributing to linkclean

Thanks for helping make links safer to share.

## Ground rules

- Use **fake** tokens and URLs in issues, tests and pull requests.
- Keep changes focused and add a test.
- Be respectful. Harassment and doxxing are not welcome.

## Development setup

```bash
git clone https://github.com/apt-6/linkclean.git
cd linkclean
python3 -m pip install -e .
python3 -m unittest discover -s tests -v
```

## Adding a tracking parameter

1. Add the lower-case name to `DEFAULT_TRACKING` in `src/linkclean/cleaner.py`.
2. Add a positive test to `tests/test_cleaner.py`.
3. Update the README list if it is a common one.

## Pull requests

- One logical change per pull request.
- Explain **what** changed and **why**.
- Make sure `python -m unittest discover -s tests -v` passes.

## Security issues

See [SECURITY.md](SECURITY.md). Report privately.
