# Remediation map

The fixed workshop line applies each control independently so participants can
review cause and effect.

- **SQL injection (CWE-89):** use SQLite `?` parameters. Input validation alone
  is not a reliable SQL injection fix.
- **Plaintext passwords (CWE-256):** store salted password hashes and verify with
  a password-hashing library.
- **Weak sessions (CWE-330):** issue signed, expiring tokens and reject modified
  or expired claims.
- **Missing authorization (CWE-862/CWE-639):** authenticate the admin endpoint,
  require an admin role, and preserve user/object checks.
- **Uncontrolled resource consumption (CWE-400):** make health checks constant
  cost, cap all work, and rate-limit the optional deep check.
- **Overprivileged agent tool (CWE-862):** do not expose internal document access
  to the customer agent. Bind account identity server-side and allow only the
  narrow credit lookup.
- **Container findings:** run as a non-root user, copy only runtime files, pin
  dependencies, and keep all keys in runtime environment variables.

Normal login, profile, account, chat, provider, health, and UI tests remain green
after these changes. Exploit tests are inverted to assert denial.
