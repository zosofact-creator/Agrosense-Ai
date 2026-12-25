# Manual browser checks

These scripts drive a real Chrome window against a running server. They are kept for occasional use and don't run on GitHub.

1. Install the two extra packages: `pip install websockets requests`
2. Start the app: `python server.py`
3. Run one, for example: `python tests/manual/verify_all_features.py`

Set `CHROME_PATH` if Chrome isn't found, and `ARTIFACT_DIR` to choose where pictures are saved. By default they go to `scratch/manual-checks`, which git ignores.

Some of them compare exact wording on the screen, so a text change can make one fail while the app is fine. The automatic tests one folder up are the ones to rely on.
