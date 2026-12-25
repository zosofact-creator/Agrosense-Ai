# Security

Please report a security problem privately, not in a public issue. On this repository's **Security** tab, choose **Report a vulnerability**. If that button isn't there, message the repository owner on GitHub and share no details in public.

## Before you run a public server

- Set up an SMS provider, then set `AGRO_HIDE_DEV_OTP=1`.
- Set your own `AGRO_ADMIN_KEY` and `AGRO_SESSION_SECRET`, 16 characters or more.
- Keep keys in the host's settings, never in the code.

## Known limits

- Login codes and rate limits are kept in memory. They are lost on a restart and are not shared between several servers.
