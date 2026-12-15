# JustDo

A responsive prototype of **JustDo**, the community app from the course
*Master Product Management by Actually Building a Product*.

JustDo is a small community for people who want to build practical product
skills by starting or joining an educational side project. People can publish a
project and look for collaborators, or browse projects and find one to join.

This is a learning prototype, not a finished product. All demo people,
projects, comments, and chat messages are clearly marked as fictional.

---

## Run it

JustDo runs in your browser. It needs Python 3.10 or newer; no Node.js,
database server, or separate frontend build is required.

**On Windows, double-click `Run JustDo.cmd`.** It installs Flask if needed,
starts the local server, and opens JustDo in your default browser.

Or run it manually:

```powershell
cd justdo
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>.

The SQLite database and demo data are created automatically on first run in
`justdo/instance/justdo.sqlite`.

### Demo account

The demo community is seeded with fictional people and projects.

```
Email:    maya@justdo.demo
Password: demo1234
```

Maya Chen is a fictional community admin in the demo data. The first **real**
account created in a fresh database also receives admin rights, so the app
creator can remove chat messages and view stored feedback responses.

To start over, delete `instance/justdo.sqlite` and restart.

### Environment options

| Variable | Default | Purpose |
| --- | --- | --- |
| `JUSTDO_SECRET_KEY` | dev-only value | Set a real secret outside local development |
| `JUSTDO_DB` | `instance/justdo.sqlite` | Alternate SQLite file |
| `JUSTDO_SEED_DEMO` | `1` | Set to `0` to skip fictional demo content |
| `JUSTDO_HOST` | `127.0.0.1` | Bind address |
| `JUSTDO_PORT` | `5000` | Port |
| `JUSTDO_OPEN_BROWSER` | `0` | Set to `1` to open the browser on startup (used by `Run JustDo.cmd`) |
| `JUSTDO_DEBUG` | `0` | Set to `1` for Flask debug mode |

---

## Stack choice

The workspace contained an unrelated Python/vanilla-JS desktop app and no
Node.js runtime. JustDo was added as a separate app using:

- **Flask 3** — small server-rendered web app with straightforward routes
- **SQLite** — zero-setup relational data, including foreign keys and indexes
- **Jinja templates** — accessible server-rendered pages and forms
- **Vanilla CSS and JavaScript** — responsive layout, menus, and interaction
  polish without a build step

This keeps the prototype easy to run, inspect, and change. There is no separate
frontend build, database server, or API layer to maintain.

---

## Screens and workflows

### Signup and onboarding

- The signup screen explains JustDo's purpose before registration.
- Account creation collects name, email, and password.
- Onboarding collects background, skills, learning goal, intention
  (start/join/both), and an optional LinkedIn URL.
- Users can edit their profile later at `/profile/edit`.

### Discovery and projects

- `/` is a clear starting point with links to projects, people, and project
  creation, plus a short list of open projects.
- `/projects` supports search, category filtering, and status filtering.
- Each project card shows name, category, short description, owner, and skills
  sought.
- Project detail shows the full description, context, owner profile, skills,
  comments, and contact options.
- A prominent **Show interest** button jumps to the project comment form,
  highlights it, and focuses the textarea. This addresses the usability issue
  found in the course's first round.
- Signed-in users create projects; the signed-in user is recorded as owner.
  Project names are unique and checked case-insensitively.
- Owners can edit or remove their own projects. Non-owners receive a 403.
- Owners can mark a project closed while keeping it and its comments visible.

### People

- `/people` supports search and intention filtering.
- Profile cards show name, background, skills, learning goal, intention, and an
  optional LinkedIn link.
- Public profile and directory queries never select or display email addresses.
- Profile pages list the person's projects.

### Comments vs. chat

- Project comments are stored with `topic_type = 'project'` and a `project_id`.
- Community chat is a single shared room stored with `topic_type = 'global'`
  and no `project_id`.
- The database enforces the distinction with a check constraint.
- Comments never appear in chat, and chat messages never appear on project
  pages.
- The community admin can remove global chat messages. The UI only shows the
  control to admins.

### About and feedback

- `/about` explains the product, audience, workflows, and the difference
  between comments and chat.
- `/feedback` stores the course's four feedback questions:
  1. How would you feel if you could no longer use JustDo?
  2. What type of person would benefit most from JustDo?
  3. What is the main benefit you get from JustDo?
  4. How could JustDo be improved?
- Responses are saved with author and timestamp. Admins can review stored
  responses at `/feedback/responses`.

---

## Data model

See [`justdo_app/schema.sql`](justdo_app/schema.sql).

- `users` — account email and password hash, public profile fields,
  intention, optional LinkedIn URL, admin/demo flags, timestamps
- `projects` — name, category, short and full descriptions, optional context,
  owner foreign key, skills sought, status, timestamps
- `messages` — author foreign key, message, `topic_type`
  (`global`/`project`), nullable project foreign key, timestamp; a check
  constraint ensures project comments always have a project and global chat
  never does
- `feedback` — four answers, author foreign key, timestamp

Indexes cover project names (unique, case-insensitive), project owners and
status, message topics, and feedback dates.

## Access rules

- Public visitors can read the landing page, project list, project details,
  people directory, public profiles, and About page.
- Signed-in users can post project comments, use community chat, create
  projects, and submit feedback.
- Users can edit only their own profile.
- Only a project's owner can edit or remove that project.
- Account emails are never exposed publicly.
- LinkedIn links appear only when supplied.
- CSRF tokens protect every POST form, and passwords are hashed with
  Werkzeug's password helpers.

---

## Testing

```powershell
cd justdo
python -m unittest discover -s tests -v
```

The tests cover:

- signup → onboarding → home
- project creation with the correct owner
- case-insensitive duplicate project names
- owner-only editing and deletion
- project comments versus global chat separation
- private emails on public profiles
- feedback storage with author and date
- admin chat moderation and non-admin rejection

### Manual journeys worth trying

1. Sign up with a new email, complete onboarding, and edit the profile.
2. Browse Projects, open a card, press **Show interest**, and post a comment.
3. Create a project, then try creating another with the same name in different
   capitalisation.
4. Log in as another demo person and confirm you cannot edit someone else's
   project.
5. Post in project comments and in Chat, then check both places.
6. Submit the feedback form and view the saved response as an admin.
7. Resize to phone width and check the bottom navigation, forms, and detail
   pages.

---

## Project structure

```
justdo/
  app.py                     browser app entry point
  Run JustDo.cmd             Windows one-click browser launcher
  requirements.txt
  justdo_app/
    __init__.py              app factory, CSRF, onboarding gate, filters
    db.py                    SQLite connection helpers
    helpers.py               validation, access decorators, formatting
    queries.py               shared project query shape
    auth.py                  signup, signin, logout, onboarding
    main.py                  landing, home, About
    projects.py              projects list/detail/create/edit/delete/comments
    people.py                directory, public profiles, profile editing
    chat.py                  shared community chat + admin deletion
    feedback.py              feedback form, storage, admin responses
    seed.py                  fictional demo data
    schema.sql               relational schema and indexes
    templates/               Jinja screens and macros
    static/css/              base, components, pages, screens
    static/js/app.js         menus, interest jump, character counts, confirms
  tests/test_app.py          acceptance tests
```

---

## Scope notes

Deliberately **not** included, matching the course prototype scope:

- AI matching
- payments
- paid tutorials
- recommendation algorithms
- LinkedIn API integration
- a separate project-application/approval system

Interest is expressed through project comments, with LinkedIn as an optional
outbound contact link. The course's experiment suggesting at least 10 of 20
users would express interest is a hypothesis to test with real users, not an
achieved result.
