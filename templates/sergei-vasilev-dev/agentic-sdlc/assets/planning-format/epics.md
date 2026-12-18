# Epics and stories

<!-- Written by Plan Bootstrap from the PRD, extended only by Scope Change. Ids are stable labels: never renumber a story. -->

## Epic 1: Sign-in

### 1.1 User signs in with email and password

- **Realises:** FR-1
- **Depends on:** none
- **Gated by:** none
- **Data source:** real (API)
- **Screens:** `/login`

**Acceptance criteria**
- Given a registered user, when they submit a correct email and password, then they land on the dashboard.
- Given a wrong password, when they submit, then the form shows "Email or password is incorrect" and no session is created.

### 1.2 User signs out

- **Realises:** FR-1
- **Depends on:** 1.1
- **Gated by:** none
- **Data source:** none
- **Screens:** user menu

**Acceptance criteria**
- Given a signed-in user, when they choose Sign out, then the session ends and Back does not restore a signed-in page.
