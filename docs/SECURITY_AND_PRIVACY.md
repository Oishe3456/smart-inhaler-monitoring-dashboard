# Security and Privacy

This is a monitoring software prototype, not a clinically validated medical device. It currently uses synthetic patient records only.

## From the start

- Secrets in environment variables; `.env` ignored by git, `.env.example` committed without values.
- CORS limited to known front-end origins.
- Input validation on every endpoint; database constraints as a second line.
- Errors return no stack traces or queries.
- Logs contain IDs, not personal or health details.
- Dependencies pinned and checked for known vulnerabilities.
- The demo deployment is not exposed to the public internet without authentication.

How this is done after M3:

- `scripts/setup_env.py` generates a random database password on each computer. The API refuses a `*` in its allowed origins.
- All ports listen on this computer only. There is no login, so do not publish them.
- Validation errors name the field but never repeat the submitted value.
- The log holds IDs, codes and field names. Values are left out, and so are the messages of unexpected faults, because they can repeat what was submitted or stored. PostgreSQL's own log is set to `terse` for the same reason.
- Images contain no `.env` files and run without root rights.
- Last check for known vulnerabilities: 2026-12-25, `npm audit` and `pip-audit`, none found. Repeat it with every dependency change ([README](../README.md#dependencies)).

## Before any real patient data

All of these are blocking:

- [ ] Authentication and role-based authorisation
- [ ] HTTPS everywhere
- [ ] Audit trail of access and changes (who, what, when)
- [ ] Per-source credentials with rotation and revocation
- [ ] Encryption of backups and stored frames
- [ ] Data minimisation review
- [ ] Informed consent, including camera images
- [ ] Retention and deletion policy
- [ ] Review of the privacy and regulatory requirements that apply where the system is used (OQ-17)

## Camera data

Frames can identify a person. Store only what is needed, restrict access, and do not collect real images before consent and storage rules are agreed.

## Integrity and safety

- Server-assigned data mode (BR-02) prevents a client from presenting demo data as real.
- Threshold changes are versioned and each alert records the version used.
- The dashboard is not an emergency alerting system. Simulated notifications reach nobody, and the UI says so.
