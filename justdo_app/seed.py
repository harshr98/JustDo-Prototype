"""Clearly fictional demo people, projects, comments, and chat messages."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from werkzeug.security import generate_password_hash

from .db import execute, query

DEMO_PASSWORD = "demo1234"


def _ago(*, days: int = 0, hours: int = 0, minutes: int = 0) -> str:
    moment = datetime.now(timezone.utc) - timedelta(
        days=days, hours=hours, minutes=minutes
    )
    return moment.replace(microsecond=0).isoformat()


USERS = [
    {
        "email": "maya@justdo.demo",
        "first_name": "Maya",
        "last_name": "Chen",
        "background": "Product manager at a small climate nonprofit. I like turning fuzzy problems into tiny, testable products.",
        "skills": "Product discovery, User research, Prototyping, Facilitation",
        "learning_goal": "Get better at shipping with a team instead of planning everything alone.",
        "project_intention": "both",
        "linkedin_url": "https://www.linkedin.com/in/justdo-demo-maya-chen",
        "is_admin": 1,
        "created_days_ago": 30,
    },
    {
        "email": "jordan@justdo.demo",
        "first_name": "Jordan",
        "last_name": "Alvarez",
        "background": "Brand marketer moving into UX research. I have run customer interviews for campaigns, but never for a product.",
        "skills": "Interviewing, Content strategy, Survey design",
        "learning_goal": "Build a small portfolio of research work and learn how product teams make decisions.",
        "project_intention": "seeker",
        "linkedin_url": "https://www.linkedin.com/in/justdo-demo-jordan-alvarez",
        "is_admin": 0,
        "created_days_ago": 26,
    },
    {
        "email": "priya@justdo.demo",
        "first_name": "Priya",
        "last_name": "Nair",
        "background": "Healthcare operations lead and weekend product tinkerer. I spend a lot of time making complicated processes feel simpler.",
        "skills": "Operations, Service design, Research, Workshop facilitation",
        "learning_goal": "Learn enough product and design to test community ideas with real people.",
        "project_intention": "owner",
        "linkedin_url": "https://www.linkedin.com/in/justdo-demo-priya-nair",
        "is_admin": 0,
        "created_days_ago": 24,
    },
    {
        "email": "sam@justdo.demo",
        "first_name": "Sam",
        "last_name": "Okafor",
        "background": "Backend engineer who likes small, useful tools. I have built internal tools for operations teams for six years.",
        "skills": "Python, APIs, Data modeling, Mentoring",
        "learning_goal": "Work with designers and learn how to decide what is worth building.",
        "project_intention": "owner",
        "linkedin_url": "https://www.linkedin.com/in/justdo-demo-sam-okafor",
        "is_admin": 0,
        "created_days_ago": 22,
    },
    {
        "email": "elena@justdo.demo",
        "first_name": "Elena",
        "last_name": "Rossi",
        "background": "MBA candidate exploring product management after five years in corporate finance.",
        "skills": "Market research, Financial modeling, Storytelling",
        "learning_goal": "Build evidence that I can take an idea from problem to prototype with a real team.",
        "project_intention": "both",
        "linkedin_url": "https://www.linkedin.com/in/justdo-demo-elena-rossi",
        "is_admin": 0,
        "created_days_ago": 20,
    },
    {
        "email": "noah@justdo.demo",
        "first_name": "Noah",
        "last_name": "Williams",
        "background": "High-school teacher and curriculum designer. I know a lot about how people learn and very little about software.",
        "skills": "Curriculum design, Facilitation, Writing, Community building",
        "learning_goal": "Learn product thinking by helping a real project with its learning experience.",
        "project_intention": "seeker",
        "linkedin_url": None,
        "is_admin": 0,
        "created_days_ago": 18,
    },
    {
        "email": "aisha@justdo.demo",
        "first_name": "Aisha",
        "last_name": "Rahman",
        "background": "Product designer at a small agency, mostly working with early-stage founders.",
        "skills": "UX design, Figma, Prototyping, Visual storytelling",
        "learning_goal": "Practice end-to-end product work with people outside my day job.",
        "project_intention": "both",
        "linkedin_url": "https://www.linkedin.com/in/justdo-demo-aisha-rahman",
        "is_admin": 0,
        "created_days_ago": 16,
    },
    {
        "email": "lucas@justdo.demo",
        "first_name": "Lucas",
        "last_name": "Meyer",
        "background": "Data analyst moving toward product. I am comfortable with SQL and dashboards, and less comfortable with ambiguity.",
        "skills": "SQL, Python, Experiment design, Data visualization",
        "learning_goal": "Join a project where I can learn product discovery by doing it.",
        "project_intention": "seeker",
        "linkedin_url": "https://www.linkedin.com/in/justdo-demo-lucas-meyer",
        "is_admin": 0,
        "created_days_ago": 13,
    },
]


PROJECTS = [
    {
        "key": "study-circle",
        "owner": "maya@justdo.demo",
        "name": "Study Circle Finder",
        "category": "Education",
        "short_description": "A simple way for small study groups to find a time, place, and rhythm that actually works.",
        "description": (
            "I keep watching study groups fall apart in the group chat. Six people say they are interested, then scheduling takes a week and two people quietly disappear.\n\n"
            "I want to test a small tool that helps a group agree on a weekly rhythm, split up what to prepare, and keep a lightweight record of what they discussed. The first version could be as simple as a shared page and a few reminders. The bigger question is whether the ritual, not the software, is what makes a study group stick.\n\n"
            "Before building, I want to interview a handful of people who have tried to learn something in a group and see where it broke down."
        ),
        "context": "About 3 hours a week, remote-friendly. I can lead the product thinking, interviews, and testing.",
        "skills_sought": "UX research, Frontend development, Facilitation",
        "created_days_ago": 2,
    },
    {
        "key": "help-exchange",
        "owner": "priya@justdo.demo",
        "name": "Neighborhood Help Exchange",
        "category": "Community",
        "short_description": "A low-pressure board for neighbors to offer and ask for small favors without another noisy group chat.",
        "description": (
            "Most neighborhood groups are good at announcements and bad at small, specific asks: could someone lend a ladder, water plants for two days, or explain how the recycling pickup works?\n\n"
            "I want to prototype a tiny help exchange with clear asks, an easy way to say yes, and no public scoreboard of who is a good neighbor. The aim is to make asking for help feel normal and to keep the coordination out of a 300-message thread.\n\n"
            "This starts as a paper prototype and a conversation with two neighborhood groups. If it works, we can build a lightweight web version."
        ),
        "context": "A few evenings over the next month. We can meet online or in person if you are local.",
        "skills_sought": "Product design, Community research, Local outreach",
        "created_days_ago": 4,
    },
    {
        "key": "budget-coach",
        "owner": "elena@justdo.demo",
        "name": "First Job Budget Coach",
        "category": "Fintech",
        "short_description": "A friendly budgeting tool that helps graduates plan a first salary without spreadsheets or shame.",
        "description": (
            "My younger cousin started her first job this year and asked me what to do with her paycheck. The advice online was either a 12-tab spreadsheet or a product trying to sell her an investment account.\n\n"
            "I want to design a small, private tool that walks someone through their first three months: what comes in, what has to go out, what a realistic buffer looks like, and what decisions can wait. The goal is confidence, not optimization.\n\n"
            "The first step is ten conversations with people in their first two years of work. Then a clickable prototype and a whether-this-is-useful test."
        ),
        "context": "Roughly 4 hours a week for six weeks. I am especially keen to work with someone who has done user research before.",
        "skills_sought": "Product management, Frontend development, Behavioral research",
        "created_days_ago": 6,
    },
    {
        "key": "transit-guide",
        "owner": "sam@justdo.demo",
        "name": "Step-Free Transit Guide",
        "category": "Civic Tech",
        "short_description": "Crowdsourced accessibility notes for bus and train stations, written by the people who actually use them.",
        "description": (
            "Station accessibility information exists, but it is scattered, outdated, or written by people who have never tried to navigate the station with a wheelchair, a stroller, or a heavy suitcase.\n\n"
            "I want to build a small guide that answers practical questions: which entrance has a working lift, where the gap is, whether the accessible toilet is actually open, and who to call when something breaks. Contributions should be quick and reviewable.\n\n"
            "I have the data modeling and backend skills. I need a designer and people with lived experience to make this genuinely useful rather than another map with a filter."
        ),
        "context": "A 6-week prototype. We will start with three stations and one transit advocacy group.",
        "skills_sought": "UX design, Data modeling, Community partnerships",
        "created_days_ago": 9,
    },
    {
        "key": "pivot-portraits",
        "owner": "aisha@justdo.demo",
        "name": "Career Pivot Portraits",
        "category": "Media & Writing",
        "short_description": "Short, honest interviews with people who changed careers, focused on the messy middle rather than the highlight reel.",
        "description": (
            "I am tired of career-change stories that skip from unhappy job to dream role in three paragraphs. The useful part is the middle: the savings, the rejections, the first awkward project, the friends who helped.\n\n"
            "I want to publish a small series of illustrated interviews and turn them into a resource for people considering a move into product, design, or engineering. Each portrait should include one thing the person wish they had known and one small step someone else could borrow.\n\n"
            "I can design and edit. I would love a collaborator who enjoys interviewing, fact-checking, or finding people with stories we have not heard yet."
        ),
        "context": "One interview and one edited story per month. Low pressure, but I would like to publish consistently.",
        "skills_sought": "Interviewing, Editing, Illustration",
        "created_days_ago": 12,
    },
    {
        "key": "meal-planner",
        "owner": "priya@justdo.demo",
        "name": "Weeknight Meal Planner",
        "category": "Health & Wellness",
        "short_description": "Plan five easy dinners around what is already in the fridge, not an aspirational shopping list.",
        "description": (
            "Every meal-planning app I try assumes I have time to shop, chop, and follow a new recipe on a Tuesday. I usually have half a bag of spinach, some eggs, and twenty minutes.\n\n"
            "I want to test a very small planner that starts with what is in the kitchen and suggests a realistic week of dinners. Success would mean fewer takeaway orders and less food going soft in the drawer.\n\n"
            "This is a research-first project. I want to run a week-long diary study with busy households before deciding what to build."
        ),
        "context": "Remote, about 3 hours a week. You do not need to be a cook, just curious about everyday behavior.",
        "skills_sought": "UX research, Recipe testing, Mobile development",
        "created_days_ago": 5,
    },
    {
        "key": "interview-club",
        "owner": "sam@justdo.demo",
        "name": "PM Interview Practice Club",
        "category": "Education",
        "short_description": "A peer group for realistic product interview practice, useful feedback, and less lonely preparation.",
        "description": (
            "Preparing for product interviews alone is strange. You read frameworks, practice out loud to a wall, and then freeze when someone asks a follow-up question.\n\n"
            "I want to run a small practice club: groups of three, one interviewer, one candidate, one observer. Each session has a simple case, a feedback sheet, and a short reflection. The first version can be a signup page, a calendar, and a shared document.\n\n"
            "I am looking for a co-organizer who cares about learning design and someone who has interviewed product candidates before. The goal is to learn from each other, not to create a paid course."
        ),
        "context": "Two evenings a month for three months. Free to take part.",
        "skills_sought": "Product sense, Facilitation, Scheduling",
        "created_days_ago": 8,
    },
    {
        "key": "paper-trail",
        "owner": "aisha@justdo.demo",
        "name": "Freelance Paper Trail",
        "category": "Small Business",
        "short_description": "A lightweight way for freelancers to track contracts, invoices, and the follow-up they keep forgetting.",
        "description": (
            "A designer friend asked me to help her find an invoice from eight months ago. It was in an email thread, attached to a message with the subject line 'quick thing'. She is brilliant at her craft and loses an hour a month to admin.\n\n"
            "I want to explore a very small tool that keeps the paper trail in one place and nudges the next action: send the contract, follow up on the invoice, save the receipt. It should feel like a calm checklist, not accounting software.\n\n"
            "I need someone who understands small-business workflows and someone who can build a rough prototype with me."
        ),
        "context": "A weekend prototype, then a small round of interviews if it seems promising.",
        "skills_sought": "Product strategy, Frontend development, Small-business research",
        "created_days_ago": 14,
    },
]


COMMENTS = [
    ("study-circle", "jordan@justdo.demo", "This is exactly the kind of project I have been looking for. I am a brand marketer moving into UX research and would love to run a few interviews with students. I can also help make sense of the notes afterwards.", 30),
    ("study-circle", "noah@justdo.demo", "I teach high school and could connect you with two study groups who meet after school. Happy to help test the weekly rhythm idea with them.", 22),
    ("study-circle", "maya@justdo.demo", "Jordan and Noah, this is incredibly helpful. I will send a short interview guide this week. Jordan, I would love your help shaping the questions.", 18),
    ("help-exchange", "noah@justdo.demo", "The 'no scoreboard of good neighbors' rule is the part I like most. I would be glad to test this with a few families from school.", 20),
    ("help-exchange", "jordan@justdo.demo", "I have run community surveys before. If you need someone to talk to neighbors about why they do or do not ask for help, I am interested.", 14),
    ("help-exchange", "priya@justdo.demo", "Both offers are great. I am starting with a paper prototype next week and will post a short update here.", 10),
    ("budget-coach", "lucas@justdo.demo", "I am a data analyst and I remember my first salary being surprisingly confusing. I would love to help with the research and maybe the numbers behind the buffer.", 26),
    ("budget-coach", "elena@justdo.demo", "Lucas, that is exactly the perspective I need. Could we start with a conversation about what you wish you had known in month one?", 20),
    ("transit-guide", "aisha@justdo.demo", "This is a great use of crowdsourcing. I can help with the UX and a quick usability test at two stations. I have family members who use step-free routes, so I care about getting the details right.", 30),
    ("transit-guide", "noah@justdo.demo", "I know two transit advocates through a community group. I can introduce you if you want people to review the first version.", 18),
    ("pivot-portraits", "jordan@justdo.demo", "I would love to be interviewed for this, and I can also help find other people. The messy middle is the useful part.", 30),
    ("pivot-portraits", "aisha@justdo.demo", "Yes please, Jordan. I will send a few questions first so it is not a cold interview.", 24),
    ("meal-planner", "jordan@justdo.demo", "I would join the diary study. My partner and I cook most nights but still end up ordering takeaway by Thursday.", 18),
    ("meal-planner", "priya@justdo.demo", "That is the exact pattern I want to understand. I will post a simple signup form here this week.", 12),
    ("interview-club", "elena@justdo.demo", "I am preparing for PM interviews and would love to be a candidate. I can also help organize the calendar.", 24),
    ("interview-club", "sam@justdo.demo", "Elena, welcome. I will put a first session on the calendar once we have four or five people. No frameworks, just practice and feedback.", 16),
    ("paper-trail", "lucas@justdo.demo", "I have a small freelance data practice and I lose invoices constantly. I would be happy to show you my very bad system.", 22),
    ("paper-trail", "aisha@justdo.demo", "I want to see the very bad system. That is usually where the useful design constraints are.", 16),
]


CHAT_MESSAGES = [
    ("maya@justdo.demo", "Welcome to the community chat! Tell us what you are hoping to learn this month.", 420),
    ("jordan@justdo.demo", "I am hoping to get more comfortable with user interviews. If anyone needs a practice participant, I am in.", 360),
    ("priya@justdo.demo", "Small reminder: if you are interested in a specific project, leave a comment on the project itself so the owner sees it. This room moves fast.", 300),
    ("sam@justdo.demo", "I will be working on the transit guide tonight. Happy to pair with anyone who wants to learn a little frontend, even if you have never built anything.", 220),
    ("aisha@justdo.demo", "Love seeing the new projects this week. The neighborhood help exchange is such a good idea.", 150),
    ("lucas@justdo.demo", "Is anyone else learning in public? I am trying to get comfortable sharing unfinished work instead of waiting until it is perfect.", 70),
]


def seed_if_empty() -> None:
    existing = query("SELECT COUNT(*) AS n FROM users", one=True)
    if existing and existing["n"] > 0:
        return

    password_hash = generate_password_hash(DEMO_PASSWORD)
    user_ids: dict[str, int] = {}

    for person in USERS:
        timestamp = _ago(days=person["created_days_ago"])
        cursor = execute(
            """
            INSERT INTO users (
                email, password_hash, first_name, last_name, background, skills,
                learning_goal, project_intention, linkedin_url, is_admin, is_demo,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
            """,
            (
                person["email"],
                password_hash,
                person["first_name"],
                person["last_name"],
                person["background"],
                person["skills"],
                person["learning_goal"],
                person["project_intention"],
                person["linkedin_url"],
                person["is_admin"],
                timestamp,
                timestamp,
            ),
        )
        user_ids[person["email"]] = cursor.lastrowid

    project_ids: dict[str, int] = {}
    for project in PROJECTS:
        timestamp = _ago(days=project["created_days_ago"])
        cursor = execute(
            """
            INSERT INTO projects (
                name, category, short_description, description, context,
                owner_user_id, skills_sought, status, is_demo, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 'open', 1, ?, ?)
            """,
            (
                project["name"],
                project["category"],
                project["short_description"],
                project["description"],
                project["context"],
                user_ids[project["owner"]],
                project["skills_sought"],
                timestamp,
                timestamp,
            ),
        )
        project_ids[project["key"]] = cursor.lastrowid

    for project_key, email, message, hours_ago in COMMENTS:
        execute(
            """
            INSERT INTO messages (user_id, message, topic_type, project_id, created_at)
            VALUES (?, ?, 'project', ?, ?)
            """,
            (
                user_ids[email],
                message,
                project_ids[project_key],
                _ago(hours=hours_ago),
            ),
        )

    for email, message, minutes_ago in CHAT_MESSAGES:
        execute(
            """
            INSERT INTO messages (user_id, message, topic_type, project_id, created_at)
            VALUES (?, ?, 'global', NULL, ?)
            """,
            (user_ids[email], message, _ago(minutes=minutes_ago)),
        )
