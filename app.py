from __future__ import annotations

import base64
import json
import logging
import mimetypes
import os
import re
import socket
from html import escape
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from uuid import uuid4

from dotenv import load_dotenv
import streamlit as st

from problem_hub_ui import render_problem_hub
from lab_design import BRAND_MARK, HOME_HERO, MISSION_HERO, navigation_label, project_illustration

logger = logging.getLogger(__name__)
load_dotenv(Path(__file__).parent / ".env")

st.set_page_config(
    page_title="CARE IDEA LAB | CARE College of Engineering",
    page_icon=":material/precision_manufacturing:",
    layout="wide",
)

NAV_ITEMS = (
    "Home",
    "Mission & Vision",
    "Programs",
    "Projects",
    "Problem Hub",
    "Machinery",
    "Inventory",
    "Contact",
)
MENTOR_PHOTO_DIR = Path(__file__).parent / "assets" / "mentors"
TECH_GURUS = (
    (
        "Mr. R Saravanan",
        "Assistant Professor",
        "Electronics and Communication Engineering",
        "rsaravanan@care.ac.in",
        "9489202756",
    ),
    (
        "Mr. R. Selvamanikandan",
        "Assistant Professor",
        "Electronics and Communication Engineering",
        "r.selvamanikandan@care.ac.in",
        "8778368248",
    ),
    (
        "Mr. S. Arun Prakash",
        "Assistant Professor",
        "Mechanical Engineering",
        "s.arunprakash@care.ac.in",
        "7639561103",
    ),
    (
        "Mr. A. P. Ragunath",
        "Assistant Professor",
        "Mechanical Engineering",
        "apragunath@care.ac.in",
        "9025815277",
    ),
    (
        "Mr. A. Karthick Kumar",
        "Assistant Professor",
        "Computer Science and Engineering",
        "karthickkumar@care.ac.in",
        "9965040068",
    ),
    (
        "Ms. F. Shakila Banu",
        "Assistant Professor",
        "Computer Science and Engineering",
        "fshakilabanu@care.ac.in",
        "9797111089",
    ),
)
ACTIVITIES = (
    (
        "1",
        "Faculty Development Program (FDP)",
        "Faculty Members",
        "To equip faculties with hands-on expertise in CARE IDEA LAB tools and technologies to effectively mentor students in innovation and entrepreneurship.",
        "Twice a year",
    ),
    (
        "2",
        "Skilling Programs",
        "Students",
        "To provide students with practical training in emerging technologies and fabrication skills aligned with industry and societal needs.",
        "Once per quarter",
    ),
    (
        "3",
        "Bootcamps",
        "Faculty",
        "To strengthen faculty competencies in advanced technologies and innovation practices for guiding student projects and research.",
        "Twice a year",
    ),
    (
        "4",
        "Ideation Workshops",
        "Students",
        "To train students in creative thinking and design approaches for developing innovative and problem-driven solutions.",
        "Once in three months",
    ),
    (
        "5",
        "Industry Awareness Workshops",
        "Industry Participants",
        "To promote collaboration between CARE College of Engineering and industry through awareness of CARE IDEA LAB facilities.",
        "Once in three months",
    ),
    (
        "6",
        "Internships",
        "Students",
        "To enable students to gain industry-based practical exposure and solve real-world problems.",
        "As per curriculum",
    ),
    (
        "7",
        "Professional Skilling Programs",
        "ITI / School Pass-out Students",
        "To enhance hands-on technical skills in fabrication and manufacturing using CARE IDEA LAB facilities.",
        "Once per quarter",
    ),
    (
        "8",
        "School Teachers Awareness Program",
        "School Teachers",
        "To familiarize school teachers with CARE IDEA LAB facilities and experiential learning opportunities.",
        "Twice a year",
    ),
    (
        "9",
        "Projects by School Students",
        "School Students",
        "To encourage school students to develop innovative projects using CARE IDEA LAB resources.",
        "Once a year",
    ),
    (
        "10",
        "Open Day for School Students",
        "School Students (XI–XII)",
        "To inspire young learners by providing exposure to CARE IDEA LAB facilities and innovations.",
        "Once a year",
    ),
    (
        "11",
        "Participation in Technical Exhibitions",
        "Students & Faculty",
        "To showcase innovations, student projects, and research outcomes developed at CARE IDEA LAB.",
        "Once a year",
    ),
    (
        "12",
        "Newsletter",
        "All Stakeholders",
        "To disseminate updates and achievements of CARE IDEA LAB to stakeholders.",
        "Monthly / Bi-monthly",
    ),
    (
        "13",
        "Webpage",
        "All Stakeholders",
        "To maintain an active online presence showcasing CARE IDEA LAB activities and outcomes.",
        "Weekly / Bi-weekly",
    ),
    (
        "14",
        "Annual Conference / Symposium",
        "IDEA Labs & Partner Institutions",
        "To promote knowledge sharing, collaboration, and innovation among IDEA Labs and partner institutions.",
        "Once a year",
    ),
)
PROJECT_CATEGORIES = (
    (
        "Industry Projects",
        (
            "RANE Brake Lining Pvt. Ltd. – Project 1",
            "RANE Brake Lining Pvt. Ltd. – Project 2",
            "Kumar Industries",
            "Veers",
        ),
    ),
    (
        "Home & Domestic Projects",
        (
            "Mopper",
            "Paste Dispensing Toothbrush",
            "Grass Cutter Attachment",
            "Mechanical Grass Cutter",
            "Chennai Home Cleaning Service Project",
        ),
    ),
    (
        "Smart Technology Projects",
        ("Smart Human Detection System",),
    ),
    (
        "Environmental & Cleaning Projects",
        ("Kerb Cleaner", "Lake Cleaner"),
    ),
)
EQUIPMENT = (
    (
        "PCB Milling Machine",
        "A PCB milling machine is a standalone system capable of carrying out all "
        "the necessary steps to fabricate a test circuit board, except for "
        "via insertion and through-hole plating. It operates using a standard AC "
        "mains power supply and requires only a shop-type vacuum cleaner for dust "
        "extraction.",
    ),
    (
        "Laser Cutter",
        "A laser cutter is a versatile machine that uses a focused laser beam to "
        "precisely cut, engrave, or etch a wide range of materials. It operates "
        "with high accuracy and speed, making it suitable for prototyping, "
        "manufacturing, and design applications.",
    ),
    (
        "3D PRINTER",
        "A 3D printer is a machine that requires proper care and maintenance to "
        "ensure accurate printing and long service life. Regular cleaning of the "
        "print bed and nozzle, correct calibration, proper material handling, "
        "and timely inspection of mechanical and electrical components help "
        "maintain print quality, prevent failures, and ensure safe operation.",
    ),
    (
        "CNC ROUTER",
        "A CNC router at the College of Engineering is a precision machine that "
        "requires proper care and responsible use to ensure safe operation, "
        "accuracy, and long-term reliability. Regular maintenance, correct tool "
        "handling, proper calibration, and adherence to lab safety guidelines "
        "help protect the equipment, support effective learning, and ensure "
        "continuous availability for students and research activities.",
    ),
    (
        "MINI DESKTOP LATHE CUM MILLING",
        "A mini desktop lathe cum milling machine at the College of Engineering "
        "is a compact, multifunctional tool used for precision turning and "
        "milling operations.",
    ),
    (
        "Portable Welding Machine",
        "A portable arc welding machine supports supervised metal fabrication "
        "and student project work.",
    ),
    (
        "Digital Microscope",
        "A digital microscope helps students view and document fine details on "
        "electronic components, fabricated parts, and material samples.",
    ),
    (
        "Drilling Machine, 1 HP Motor",
        "A 1 HP drilling machine supports supervised hole-making and workshop "
        "project fabrication.",
    ),
    (
        "Motorized Coil Winding Machine",
        "A motorized coil winding machine helps prepare coils for supervised "
        "electrical and electronics projects.",
    ),
    (
        "3D Scanner",
        "A 3D scanner captures the shape of objects as digital models for design "
        "and modeling workflows.",
    ),
    (
        "Benchtop Grinder Machine",
        "A benchtop grinder supports supervised surface finishing and preparation "
        "of workshop components.",
    ),
    (
        "Vinyl Cutter",
        "A vinyl cutter uses a controlled cutting blade to create lettering and "
        "shapes for graphics and signage.",
    ),
    (
        "Wood Lathe",
        "A wood lathe shapes suitable wood stock into rounded components and "
        "decorative forms for supervised projects.",
    ),
    (
        "Plotter Printer HP",
        "An HP printer produces project diagrams, layouts, and documentation; "
        "supported sizes and media depend on the exact model.",
    ),
    (
        "Advanced Motorized Sewing Machine",
        "A motorized sewing machine supports supervised garment, textile, and "
        "fabric project work.",
    ),
)

def go_to_page(page: str) -> None:
    st.session_state["main_navigation"] = page


def render_home() -> None:
    st.title("Ideas take shape here.")
    st.caption("INNOVATION · DESIGN · ENGINEERING · APPLICATION")
    feature, overview = st.columns([1.8, 1], gap="large")
    with feature:
        st.image(HOME_HERO, width="stretch", alt="Innovation workspace. Build the next useful thing. Explore ideas and design prototypes.")
        st.button("Explore projects", icon=":material/arrow_forward:", type="primary",
                  on_click=go_to_page, args=("Projects",))
    with overview:
        with st.container(border=True, height="stretch"):
            st.badge("Lab overview", color="blue")
            st.subheader("CARE IDEA LAB")
            st.caption("CARE College of Engineering")
            st.write("A collaborative space for practical engineering and innovation.")
            metrics = st.columns(2)
            metrics[0].metric("Machines", len(EQUIPMENT))
            metrics[1].metric("Projects", sum(len(items) for _, items in PROJECT_CATEGORIES))
            st.button("Visit Problem Hub", icon=":material/lightbulb:", width="stretch",
                      on_click=go_to_page, args=("Problem Hub",))
    st.space("large")
    st.header("From curiosity to creation")
    st.write(
        "A collaborative space for students to explore ideas, learn by doing, "
        "and develop practical solutions through hands-on engineering."
    )
    st.write(
        "CARE IDEA LAB supports a practical, interdisciplinary approach to learning. "
        "Students can explore concepts, work together, and turn project ideas into "
        "practical solutions as verified lab resources and programs become available."
    )
    pillars = st.columns(3)
    for column, icon, heading, description in zip(
        pillars,
        (":material/explore:", ":material/handyman:", ":material/science:"),
        ("Explore", "Build", "Learn"),
        (
            "Start with a question and investigate possible solutions.",
            "Apply engineering concepts through practical project work.",
            "Develop skills through experimentation and reflection.",
        ),
    ):
        with column.container(border=True, height="stretch"):
            st.subheader(heading, icon=icon)
            st.write(description)

    st.space("large")
    st.header("Our mentors")
    mentors = (
        (
            "chief-mentor-dr-s-shanthi.jpg",
            "Dr. S. Shanthi",
            "Chief mentor",
            "Principal",
        ),
        (
            "coordinator-dr-d-r-rajkumar.jpg",
            "Dr. D. R. Rajkumar",
            "Coordinator",
            "Professor & Head, Mechanical Engineering",
        ),
        (
            "co-coordinator-ms-r-vanitha.jpg",
            "Ms. R. Vanitha",
            "Co-coordinator",
            "Assistant Professor, ECE",
        ),
    )
    for column, (photo, name, role, designation) in zip(st.columns(3), mentors):
        with column.container(border=True, height="stretch"):
            st.image(
                str(MENTOR_PHOTO_DIR / photo),
                alt=f"{role}: {name}",
                width="stretch",
            )
            st.subheader(name)
            st.caption(role)
            st.write(designation)

    st.space("large")
    st.header("Tech Guru")
    st.write(
        "Meet the faculty supporting innovation and engineering across our "
        "academic departments."
    )
    for row_start in range(0, len(TECH_GURUS), 3):
        for column, (name, designation, department, email, phone) in zip(
            st.columns(3),
            TECH_GURUS[row_start : row_start + 3],
        ):
            with column.container(border=True, height="stretch"):
                st.subheader(name, icon=":material/person:")
                st.caption(designation)
                st.badge(department, icon=":material/school:")
                st.space("small")
                st.markdown(f":material/mail: [{email}](mailto:{email})")
                st.markdown(f":material/call: [{phone}](tel:{phone})")

def render_mission_vision() -> None:
    st.title("Mission & Vision")
    st.write("A shared purpose for hands-on learning and meaningful innovation.")
    feature, details = st.columns([1.25, 1], gap="large")
    with feature:
        st.image(MISSION_HERO, width="stretch", alt="Our north star. Make ideas matter.")
    with details.container(border=True, height="stretch"):
        st.subheader("Our mission", icon=":material/track_changes:")
        st.write(
            "To encourage innovation through practical learning, accessible "
            "hands-on making, collaborative research, and the development of student "
            "projects that connect engineering knowledge with real-world needs."
        )
        st.subheader("Our vision", icon=":material/visibility:")
        st.write(
            "To nurture a learning community where students confidently transform "
            "ideas into thoughtful, testable solutions and grow into resourceful "
            "engineers and innovators."
        )

    st.header("What we aim to enable")
    goals = st.columns(3)
    for column, icon, heading, description in zip(
        goals,
        (":material/emoji_objects:", ":material/build:", ":material/groups:"),
        ("Innovation", "Design & making", "Student projects"),
        (
            "Make space for curiosity, experimentation, and new approaches.",
            "Build practical capability by turning concepts into useful solutions.",
            "Support collaborative projects, research, and applied learning.",
        ),
    ):
        with column.container(border=True, height="stretch"):
            st.subheader(heading, icon=icon)
            st.write(description)

def render_programs() -> None:
    st.title("Programs")
    feature, overview = st.columns([1.3, 1], gap="large")
    with feature.container(border=True, height="stretch"):
        st.badge("Featured proposed activity", color="blue")
        st.subheader("Ideation Workshops", icon=":material/lightbulb:")
        st.write(ACTIVITIES[3][3])
        st.caption(f"{ACTIVITIES[3][2]} · {ACTIVITIES[3][4]}")
    with overview.container(border=True, height="stretch"):
        st.badge("Program overview", color="green")
        st.metric("Proposed activities", len(ACTIVITIES))
        st.write("Explore training, workshops, mentorship and industry collaboration below.")
    st.space("medium")
    st.header("Proposed Activities for CARE IDEA LAB")
    st.write(
        "Proposed Activities for CARE IDEA LAB at CARE College of Engineering include "
        "hands-on innovation workshops, design thinking and problem-solving sessions, "
        "interdisciplinary project development, prototyping and product realization "
        "activities, student innovation challenges and hackathons, faculty- and "
        "student-led technical training programs, industry and startup mentorship "
        "interactions, community-oriented technology solutions, IPR and "
        "entrepreneurship awareness programs, and continuous incubation support to "
        "transform ideas into scalable and socially relevant engineering solutions."
    )
    headers = (
        "Sl. No.",
        "Activity / Program",
        "Target Participants",
        "Purpose (CARE College of Engineering)",
        "Frequency",
    )
    header_html = "".join(f"<th scope='col'>{escape(header)}</th>" for header in headers)
    rows_html = "".join(
        "<tr>"
        + "".join(f"<td>{escape(value)}</td>" for value in activity)
        + "</tr>"
        for activity in ACTIVITIES
    )
    st.markdown(
        """
        <style>
        :root {
            --idea-navy: #102B42;
            --idea-green: #1A8F9A;
            --idea-blue: #287CB3;
            --idea-light-blue: #DDF6F4;
            --idea-white: #FFFFFF;
            --idea-light-grey: #F3F7F8;
            --idea-dark-text: #14252F;
            --idea-border: #D5E4E8;
            --idea-muted: #526873;
        }
        .stApp,
        [data-testid="stAppViewContainer"] {
            background: var(--idea-light-grey);
            color: var(--idea-dark-text);
        }
        [data-testid="stHeader"] {
            background: rgba(244, 246, 248, 0.88);
        }
        [data-testid="stMainBlockContainer"] {
            max-width: 1280px;
            padding-top: 1.6rem;
            padding-bottom: 2.5rem;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, var(--idea-navy), #0D2E4D);
            color: var(--idea-white);
        }
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span {
            color: inherit;
        }
        main [data-testid="stHeading"] h1,
        main [data-testid="stHeading"] h2 {
            color: var(--idea-navy);
            letter-spacing: -0.025em;
        }
        main [data-testid="stHeading"] h1::after,
        main [data-testid="stHeading"] h2::after {
            display: block;
            width: 4.4rem;
            height: 0.22rem;
            margin-top: 0.48rem;
            border-radius: 1rem;
            background: linear-gradient(90deg, var(--idea-green), var(--idea-blue));
            content: "";
            transform: scaleX(0.45);
            transform-origin: left;
            animation: idea-underline-in 460ms ease-out forwards;
        }
        @keyframes idea-underline-in {
            to { transform: scaleX(1); }
        }
        main [data-testid="stVerticalBlock"]:not(:has(> [data-testid="stVerticalBlock"]))
        :has(> [data-testid="stElementContainer"] [data-testid="stHeading"]) {
            border-color: var(--idea-border) !important;
            border-radius: 1rem !important;
            background: var(--idea-white);
            box-shadow: 0 5px 18px rgba(18, 59, 99, 0.055);
            animation: idea-section-in 420ms ease-out both;
            transition: transform 180ms ease, box-shadow 180ms ease,
                border-color 180ms ease;
        }
        main [data-testid="stVerticalBlock"]:not(:has(> [data-testid="stVerticalBlock"]))
        :has(> [data-testid="stElementContainer"] [data-testid="stHeading"]):hover {
            border-color: rgba(39, 137, 201, 0.38) !important;
            box-shadow: 0 10px 26px rgba(18, 59, 99, 0.1);
            transform: translateY(-2px);
        }
        @keyframes idea-section-in {
            from { opacity: 0.82; transform: translateY(7px); }
            to { opacity: 1; transform: translateY(0); }
        }
        main [data-testid="stImage"] img {
            transition: transform 220ms ease, filter 220ms ease;
        }
        main [data-testid="stImage"]:hover img {
            transform: scale(1.018);
        }
        main [data-testid="stTextInput"] input,
        main [data-testid="stNumberInput"] input,
        main [data-testid="stTextArea"] textarea,
        main [data-testid="stDateInput"] input,
        main [data-testid="stSelectbox"] [data-baseweb="select"] > div {
            border-color: var(--idea-border);
            background-color: var(--idea-white);
            color: var(--idea-dark-text);
            transition: border-color 160ms ease, box-shadow 160ms ease;
        }
        main [data-testid="stTextInputRootElement"]:focus-within,
        main [data-testid="stNumberInputContainer"]:focus-within,
        main [data-testid="stTextAreaRootElement"]:focus-within {
            border-color: var(--idea-blue);
            box-shadow: 0 0 0 0.15rem rgba(39, 137, 201, 0.16);
        }
        main [data-testid="stTextInput"] input:focus,
        main [data-testid="stNumberInput"] input:focus,
        main [data-testid="stTextArea"] textarea:focus,
        main [data-testid="stDateInput"] input:focus,
        main [data-testid="stSelectbox"] [data-baseweb="select"]:focus-within > div {
            border-color: var(--idea-blue);
            box-shadow: 0 0 0 0.15rem rgba(39, 137, 201, 0.16);
        }
        main button[kind="primary"],
        main [data-testid="stBaseButton-primary"] {
            border: 0;
            background: linear-gradient(110deg, var(--idea-navy), var(--idea-blue));
            color: var(--idea-white);
            transition: transform 160ms ease, box-shadow 160ms ease, filter 160ms ease;
        }
        main button[kind="primary"]:hover,
        main [data-testid="stBaseButton-primary"]:hover {
            box-shadow: 0 6px 16px rgba(18, 59, 99, 0.2);
            filter: saturate(1.12);
            transform: translateY(-1px);
        }
        main button[kind="secondary"],
        main [data-testid="stBaseButton-secondary"] {
            border-color: var(--idea-blue);
            background: linear-gradient(110deg, var(--idea-light-blue), var(--idea-white));
            color: var(--idea-navy);
            transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease;
        }
        main button[kind="secondary"]:hover,
        main [data-testid="stBaseButton-secondary"]:hover {
            border-color: var(--idea-green);
            box-shadow: 0 5px 14px rgba(18, 59, 99, 0.12);
            transform: translateY(-1px);
        }
        .activities-table-scroll {
            max-width: 100%;
            overflow-x: auto;
            border: 1px solid var(--idea-border);
            border-radius: 0.65rem;
            background: var(--idea-white);
            scrollbar-color: var(--idea-blue) var(--idea-light-blue);
        }
        .activities-table {
            width: 100%;
            min-width: 980px;
            table-layout: fixed;
            border-collapse: collapse;
            color: var(--idea-dark-text);
            font-size: 0.94rem;
        }
        .activities-table th,
        .activities-table td {
            padding: 0.85rem 0.9rem;
            text-align: left;
            vertical-align: top;
            overflow-wrap: anywhere;
            line-height: 1.5;
            border-bottom: 1px solid var(--idea-border);
        }
        .activities-table th {
            background: var(--idea-navy);
            color: var(--idea-white);
            font-weight: 650;
        }
        .activities-table tbody tr:nth-child(odd) {
            background: var(--idea-light-grey);
        }
        .activities-table tbody tr:nth-child(even) {
            background: var(--idea-white);
        }
        .activities-table tbody tr:last-child td {
            border-bottom: 0;
        }
        .activities-table th:nth-child(1),
        .activities-table td:nth-child(1) { width: 6%; }
        .activities-table th:nth-child(2),
        .activities-table td:nth-child(2) { width: 19%; }
        .activities-table th:nth-child(3),
        .activities-table td:nth-child(3) { width: 17%; }
        .activities-table th:nth-child(4),
        .activities-table td:nth-child(4) { width: 42%; }
        .activities-table th:nth-child(5),
        .activities-table td:nth-child(5) { width: 16%; }
        @media (max-width: 640px) {
            .activities-table { font-size: 0.88rem; }
            .activities-table th,
            .activities-table td { padding: 0.7rem; }
            [data-testid="stMainBlockContainer"] {
                padding-left: 1rem;
                padding-right: 1rem;
            }
        }
        @media (prefers-reduced-motion: reduce) {
            *,
            *::before,
            *::after {
                scroll-behavior: auto !important;
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='activities-table-scroll' role='region' "
        "aria-label='Proposed Activities table' tabindex='0'>"
        f"<table class='activities-table'><thead><tr>{header_html}</tr></thead>"
        f"<tbody>{rows_html}</tbody></table></div>",
        unsafe_allow_html=True,
    )

def render_projects() -> None:
    st.title("Projects")
    st.write("Browse projects by name or category.")
    search_col, category_col = st.columns([1.4, 1], vertical_alignment="bottom")
    with search_col:
        search = st.text_input(
            "Search projects",
            placeholder="Search by project name",
            type="search",
            key="project_search",
        ).strip().casefold()
    categories = [category for category, _ in PROJECT_CATEGORIES]
    with category_col:
        selected_category = st.selectbox(
            "Filter by category",
            ["All Projects", *categories],
            key="project_category",
        )

    matching_projects = {
        category: [
            name for name in projects if not search or search in name.casefold()
        ]
        for category, projects in PROJECT_CATEGORIES
        if selected_category == "All Projects" or category == selected_category
    }
    if not any(matching_projects.values()):
        st.info("No projects match your search.")
        return

    for category, projects in matching_projects.items():
        if not projects:
            continue
        st.header(category)
        for row_start in range(0, len(projects), 3):
            columns = st.columns(3)
            for column, name in zip(columns, projects[row_start : row_start + 3]):
                card_key = re.sub(r"[^a-z0-9]+", "-", name.casefold()).strip("-")
                with column.container(
                    border=True,
                    height="stretch",
                    key=f"project-card-{card_key}",
                ):
                    st.image(project_illustration(category), width="stretch",
                             alt=f"Illustrated preview for {category}")
                    st.subheader(name)
                    with st.expander("View Details"):
                        st.caption("Details Coming Soon")

def _log_backend_failure(
    api_base_url: str,
    method: str,
    category: str,
    status: int | None = None,
    detail: str | None = None,
) -> None:
    hostname = urlparse(api_base_url).hostname or "invalid"
    safe_detail = ""
    if detail and not (
        os.environ.get("RENDER", "").strip().lower() == "true"
        or bool(os.environ.get("RENDER_EXTERNAL_URL", "").strip())
        or os.environ.get("NODE_ENV", "").strip().lower() == "production"
        or os.environ.get("APP_ENV", "").strip().lower()
        in {"prod", "production"}
    ):
        safe_detail = re.sub(
            r"(private[_ -]?key|client[_ -]?secret|api[_ -]?key|access[_ -]?token|refresh[_ -]?token)\s*[:=]\s*[\"']?[^,\s\"']+",
            r"\1=[REDACTED]",
            detail,
            flags=re.IGNORECASE,
        )
        safe_detail = re.sub(
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----",
            "[REDACTED PRIVATE KEY]",
            safe_detail,
            flags=re.IGNORECASE,
        )[:300]
    logger.warning(
        "CARE IDEA LAB backend request failed "
        "(host=%s method=%s category=%s status=%s detail=%s).",
        hostname,
        method,
        category,
        status if status is not None else "-",
        safe_detail or "-",
    )

def render_machinery() -> None:
    st.title("List of Equipments")
    search = st.text_input(
        "Search machinery",
        placeholder="Search by equipment name or description",
        type="search",
        key="machinery_search",
    ).strip().casefold()
    visible_equipment = [
        (name, description)
        for name, description in EQUIPMENT
        if not search or search in name.casefold() or search in description.casefold()
    ]
    if not visible_equipment:
        st.info("No equipment matches your search. Try a different search term.")
        return

    showcases = {
        "PCB Milling Machine": (
            "pcb-milling-machine.webp",
            "PCB milling machine",
            "IDEAS YOU CAN MILL",
            "From circuit design to first board",
            "Explore circuit-board designs this machine can help bring to life:",
            (
                ("Microcontroller boards", "Custom breakout and controller boards for learning projects."),
                ("Sensor circuits", "Small boards for connecting sensors to an electronics project."),
                ("LED circuits", "Circuit boards for LED indicators and simple lighting designs."),
                ("Robotics electronics", "Boards for testing control and interface circuits in robotics."),
                ("Power and control", "Early layouts for low-voltage power and control experiments."),
                ("Custom circuit ideas", "Single- or double-sided boards for testing a new circuit layout."),
            ),
            "Examples for learning and design. Components are fitted separately; "
            "via insertion and through-hole plating are not performed by this machine.",
        ),
        "Laser Cutter": (
            "laser-cutting-machine.webp",
            "Laser cutter with its lid open",
            "IDEAS YOU CAN CUT",
            "From flat sheet to finished design",
            "Explore parts and designs this laser cutter can help create:",
            (
                ("Signs and nameplates", "Cut or engraved lettering for labels and displays."),
                ("Model components", "Precisely cut pieces for scale models and project mockups."),
                ("Enclosure panels", "Flat panels and outlines for custom project enclosures."),
                ("Stencils and templates", "Reusable shapes and guides for repeatable project work."),
                ("Decorative panels", "Custom patterns and cutouts for creative designs."),
                ("Packaging mockups", "Early-stage shapes for testing packaging concepts."),
            ),
            "Examples for learning and design. Use only material types and "
            "thicknesses approved for this machine; assemble cut parts separately.",
        ),
        "3D PRINTER": (
            "3d-printer-bambu-lab-p1s.webp",
            "Bambu Lab P1S 3D printer",
            "IDEAS YOU CAN PRINT",
            "From digital model to physical object",
            "Explore objects this 3D printer can help bring into the real world:",
            (
                ("Brackets and mounts", "Custom supports and fittings for project assemblies."),
                ("Enclosures and cases", "Purpose-shaped housings for electronics and project models."),
                ("Scale models", "Detailed forms for design reviews and classroom demonstrations."),
                ("Jigs and fixtures", "Helpful guides for holding or aligning parts during project work."),
                ("Custom knobs and handles", "Ergonomic shapes tailored to a specific project."),
                ("Product form studies", "Early physical models to review shape, fit, and proportions."),
            ),
            "Examples for learning and design. Use approved filament and printer "
            "settings; test printed parts before using them in functional assemblies.",
        ),
        "CNC ROUTER": (
            "cnc-router.png",
            "CNC router with its cutting bed",
            "IDEAS YOU CAN ROUTE",
            "From digital design to routed part",
            "Explore parts and forms this CNC router can help create:",
            (
                ("Sign panels and lettering", "Cut shapes and lettering for signs and displays."),
                ("Enclosure panels", "Flat parts for custom project housings and assemblies."),
                ("Furniture components", "Sample panels, joints, and design details."),
                ("Relief carvings", "Decorative or instructional raised and recessed patterns."),
                ("Jigs and templates", "Guides to help position or repeat project operations."),
                ("Mould patterns", "Shaped patterns for design and fabrication experiments."),
            ),
            "Examples for learning and design. Use only approved workpiece materials, "
            "tooling, and settings; secure stock and check parts before use.",
        ),
        "MINI DESKTOP LATHE CUM MILLING": (
            "mini-desktop-lathe-cum-milling.png",
            "Mini desktop lathe with milling attachment",
            "IDEAS YOU CAN TURN AND MILL",
            "From raw stock to a precise small part",
            "Explore small components this combined machine can help create:",
            (
                ("Shafts and spacers", "Turned cylindrical parts for student assemblies."),
                ("Bushings and sleeves", "Simple turned forms for fit and clearance experiments."),
                ("Knobs and standoffs", "Custom-shaped controls and supports for project builds."),
                ("Flats and slots", "Milled features added to small workpieces."),
                ("Small fixtures", "Components that help position or align a project assembly."),
                ("Practice part samples", "Basic shapes for learning turning and milling operations."),
            ),
            "Examples for learning and design. Use approved stock and tooling, "
            "secure each workpiece, and follow lab operating procedures.",
        ),
        "Portable Welding Machine": (
            "portable-welding-machine.png",
            "Portable ARC-200 Nano welding machine with leads",
            "IDEAS YOU CAN WELD",
            "From separate pieces to a joined assembly",
            "Explore metalwork projects that can be developed with trained supervision:",
            (
                ("Metal brackets", "Simple support pieces for student project assemblies."),
                ("Small frames", "Frame sections for early fabrication projects."),
                ("Equipment stands", "Basic stands and supports for workshop projects."),
                ("Tool holders", "Metal holders and organizers for shared workspaces."),
                ("Joint practice samples", "Sample joints for supervised welding practice."),
                ("Fabrication test pieces", "Small coupons to evaluate a design before building."),
            ),
            "Examples for supervised learning only. Follow lab safety procedures and use "
            "the required PPE and ventilation; welding should be done by trained users.",
        ),
        "Digital Microscope": (
            "digital-microscope.png",
            "USB digital microscope with stand",
            "DETAILS WORTH A CLOSER LOOK",
            "Zoom in, inspect, and document",
            "Use the digital microscope to examine project details such as:",
            (
                ("PCB solder joints", "View soldered connections and component placement."),
                ("Circuit traces and pads", "Inspect board features during electronics projects."),
                ("3D-printed surfaces", "Compare print layers, edges, and small surface details."),
                ("Machined edges", "Examine finish and features on small fabricated parts."),
                ("Material samples", "Observe surface texture and compare sample details."),
                ("Project documentation", "Capture close-up views for notes, reports, and reviews."),
            ),
            "Example inspection uses. Image detail depends on focus, lighting, and the "
            "microscope setup; follow the device instructions when capturing samples.",
        ),
        "Drilling Machine, 1 HP Motor": (
            "drilling-machine-1hp.png",
            "Green 1 HP bench drilling machine",
            "IDEAS YOU CAN DRILL",
            "From layout marks to accurate holes",
            "Explore parts this drilling machine can help prepare for a project:",
            (
                ("Mounting-hole patterns", "Hole layouts for panels and equipment mounts."),
                ("Drilled brackets", "Brackets for joining project components."),
                ("Fixture plates", "Plates with holes for holding or positioning parts."),
                ("Assembly plates", "Flat parts prepared for bolted project assemblies."),
                ("Spacer blocks", "Drilled blocks for fit and alignment studies."),
                ("Practice samples", "Sample workpieces for supervised drilling practice."),
            ),
            "Examples for supervised learning. Secure each workpiece, use approved bits "
            "and materials, and follow lab procedures with appropriate PPE.",
        ),
        "Motorized Coil Winding Machine": (
            "motorized-coil-winding-machine.png",
            "Motorized coil winding machine with wire guide and turn counter",
            "IDEAS YOU CAN WIND",
            "From wire turns to working coil",
            "Explore coil designs for supervised electrical projects:",
            (
                ("Transformer coils", "Sample windings for learning about magnetic coupling."),
                ("Inductors", "Coils for basic circuit experiments and demonstrations."),
                ("Electromagnet coils", "Windings for supervised magnetism and actuation projects."),
                ("Solenoid coils", "Coils for exploring simple linear actuation concepts."),
                ("Relay winding samples", "Example coils for studying electromagnetic switching."),
                ("Winding practice samples", "Repeatable coil samples for learning and comparison."),
            ),
            "Examples for learning only. Coil suitability depends on wire, former, and design; "
            "follow machine instructions and lab procedures under supervision.",
        ),
        "3D Scanner": (
            "3d-scanner.png",
            "Handheld 3D scanner",
            "IDEAS YOU CAN SCAN",
            "From physical object to digital model",
            "Capture object shapes to support design and modeling tasks:",
            (
                ("Scan-to-model references", "Use a scanned mesh as a starting point for CAD work."),
                ("Replacement part studies", "Capture an existing part's shape as a modeling reference."),
                ("3D print preparation", "Bring scanned geometry into a workflow for editing and printing."),
                ("Shape comparisons", "View and compare object forms during a design review."),
                ("Product form capture", "Record the outer form of an object for concept development."),
                ("Learning demonstrations", "Explore how physical objects become digital geometry."),
            ),
            "Scans are reference geometry, not certified measurements. Results depend on "
            "the object, setup, and supported software; follow the scanner instructions.",
        ),
        "Benchtop Grinder Machine": (
            "benchtop-grinder-machine.png",
            "Green benchtop grinder with two guarded grinding wheels",
            "IDEAS YOU CAN FINISH",
            "Refine edges and prepare parts",
            "Explore finishing tasks this benchtop grinder can support:",
            (
                ("Deburring edges", "Remove rough edges from suitable fabricated parts."),
                ("Surface smoothing", "Refine surfaces on approved workshop components."),
                ("Tool upkeep", "Support supervised maintenance of compatible tools."),
                ("Assembly preparation", "Prepare suitable parts for fit and assembly checks."),
                ("Part finishing", "Improve the finish of non-critical project pieces."),
                ("Grinding samples", "Create sample pieces for supervised finishing practice."),
            ),
            "Examples for trained, supervised users. Keep guards in place, use approved "
            "wheels, follow lab procedures, and wear the required eye protection.",
        ),
        "Vinyl Cutter": (
            "vinyl-cutter.png",
            "Wide-format vinyl cutter on a wheeled stand",
            "IDEAS YOU CAN CUT",
            "From digital artwork to cut graphics",
            "Create graphics and templates for student projects and displays:",
            (
                ("Sign lettering", "Cut lettering for lab displays and project signs."),
                ("Equipment labels", "Make clear labels for project parts and organizers."),
                ("Decorative graphics", "Create shapes and graphic elements for displays."),
                ("Stencils", "Cut reusable templates for repeatable artwork."),
                ("Window graphics", "Prepare graphic designs for approved smooth surfaces."),
                ("Project decals", "Add custom graphic details to suitable project surfaces."),
            ),
            "Examples depend on the cutter and approved media. Use compatible materials "
            "and follow the device and lab procedures when handling the cutting blade.",
        ),
        "Wood Lathe": (
            "wood-lathe.png",
            "Bench wood lathe with headstock, tool rest, and tailstock",
            "IDEAS YOU CAN TURN",
            "From wood stock to shaped form",
            "Explore wood components and designs this lathe can help create:",
            (
                ("Knobs and handles", "Turned shapes for project controls and grips."),
                ("Decorative spindles", "Rounded profiles for design and craft projects."),
                ("Furniture components", "Small turned parts for model or furniture studies."),
                ("Cylindrical forms", "Basic shapes for fit, proportion, and design testing."),
                ("Model components", "Scaled turned elements for projects and demonstrations."),
                ("Practice profiles", "Sample forms for supervised wood-turning exercises."),
            ),
            "Examples for trained, supervised users. Use approved stock, keep guards in "
            "place, and follow lab procedures with appropriate protective equipment.",
        ),
        "Plotter Printer HP": (
            "plotter-printer-hp.png",
            "HP printer with paper tray and control display",
            "IDEAS YOU CAN PRINT",
            "From design file to printed project",
            "Prepare visual materials to support project work and communication:",
            (
                ("CAD drawings", "Print design views and technical drawings for review."),
                ("Circuit layouts", "Share board layouts and schematics during project work."),
                ("Project posters", "Present concepts, diagrams, and student work."),
                ("Charts and diagrams", "Print visual aids for demonstrations and reports."),
                ("Documentation", "Create clear pages for project records and reviews."),
                ("Design proofs", "Check composition and layout before finalizing a design."),
            ),
            "Examples depend on the printer model. Confirm supported paper sizes, media, "
            "and print settings before preparing large-format output.",
        ),
        "Advanced Motorized Sewing Machine": (
            "advanced-motorized-sewing-machine.png",
            "White motorized sewing machine with stitch-selection controls",
            "IDEAS YOU CAN SEW",
            "From fabric pieces to finished project",
            "Explore sewing and textile work this machine can support:",
            (
                ("Garment seams and hems", "Join fabric pieces and finish garment edges."),
                ("Reusable fabric bags", "Sew practical bags for everyday or project use."),
                ("Cushion covers", "Create fitted covers for home or display projects."),
                ("Fabric pouches", "Make compact pouches for carrying small items."),
                ("Decorative stitch samples", "Compare stitch patterns on suitable fabric."),
                ("Textile organizers", "Sew simple pockets and organizers from fabric."),
            ),
            "Examples depend on the machine model and accessories. Use suitable fabric "
            "and thread, keep fingers clear of the needle, and follow the machine manual.",
        ),
    }

    for name, description in visible_equipment:
        with st.container(border=True):
            st.subheader(name)
            showcase = showcases.get(name)
            if showcase:
                (
                    image_filename,
                    image_alt,
                    eyebrow,
                    headline,
                    intro,
                    examples,
                    note,
                ) = showcase
                image_path = Path(__file__).parent / "assets" / image_filename
                image_data = base64.b64encode(image_path.read_bytes()).decode("ascii")
                image_media_type = mimetypes.guess_type(image_path.name)[0]
                if image_media_type is None:
                    raise ValueError(
                        f"Unable to determine media type for equipment image: {image_filename}"
                    )
                example_cards = "".join(
                    "<article class='machine-example-card'>"
                    f"<h4>{escape(title)}</h4><p>{escape(detail)}</p></article>"
                    for title, detail in examples
                )
                st.markdown(
                    "<section class='machine-showcase' "
                    f"aria-label='{escape(name, quote=True)} and project ideas'>"
                    "<div class='pcb-machine-visual'>"
                    "<span class='pcb-machine-label'>MACHINE IDEAS</span>"
                    f"<img src='data:{image_media_type};base64,{image_data}' "
                    f"alt='{escape(image_alt, quote=True)}'>"
                    "</div>"
                    "<div class='pcb-showcase-content'>"
                    f"<p class='pcb-showcase-eyebrow'>{escape(eyebrow)}</p>"
                    f"<h3>{escape(headline)}</h3>"
                    f"<p class='pcb-showcase-intro'>{escape(intro)}</p>"
                    f"<div class='machine-example-grid'>{example_cards}</div>"
                    f"<p class='pcb-showcase-note'>{escape(note)}</p>"
                    "</div></section>",
                    unsafe_allow_html=True,
                )
            else:
                st.write(description)

def render_contact() -> None:
    st.title("Contact")
    st.write("Get in touch with CARE IDEA LAB at CARE College of Engineering.")
    st.caption(
        "Official contact details, the college location, and working hours were "
        "not present in the supplied project."
    )

    details = st.columns(4)
    for column, icon, label in zip(
        details,
        (
            ":material/location_on:",
            ":material/mail:",
            ":material/call:",
            ":material/schedule:",
        ),
        ("Address", "Official email", "Phone", "Working hours"),
    ):
        with column.container(border=True, height="stretch"):
            st.subheader(label, icon=icon)
            st.write("Not configured")

    form_column = st.container()
    with form_column:
        st.subheader("Send a message")
        st.caption("Your message is sent securely to the configured CARE IDEA LAB contact.")
        if "contact_flash_success" in st.session_state:
            st.success(st.session_state.pop("contact_flash_success"))
        st.session_state.setdefault("contact_form_version", 0)
        form_version = st.session_state["contact_form_version"]
        form_key = f"contact_message_{form_version}"
        id_key = f"contact_submission_id_{form_version}"
        st.session_state.setdefault(id_key, uuid4().hex)

        with st.form(form_key, border=True):
            name = st.text_input("Full name", key=f"contact_name_{form_version}")
            email = st.text_input("Email address", key=f"contact_email_{form_version}")
            phone = st.text_input("Phone number", key=f"contact_phone_{form_version}")
            organization = st.text_input(
                "Organization / college name", key=f"contact_organization_{form_version}"
            )
            subject = st.text_input("Subject", key=f"contact_subject_{form_version}")
            message = st.text_area("Message", key=f"contact_body_{form_version}")
            submitted = st.form_submit_button(
                "Send message",
                type="primary",
                icon=":material/send:",
            )

        if submitted:
            missing = [
                field
                for field, value in (
                    ("name", name),
                    ("email", email),
                    ("subject", subject),
                    ("message", message),
                )
                if not value.strip()
            ]
            if missing:
                st.error("Please complete the required fields: " + ", ".join(missing) + ".")
            elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()):
                st.error("Enter a valid email address.")
            elif st.session_state.get("contact_submission_in_progress", False):
                st.warning("Your message is already being sent. Please wait.")
            else:
                st.session_state["contact_submission_in_progress"] = True
                with st.spinner("Sending your message..."):
                    try:
                        accepted, result_message = submit_email_request(
                            {
                                "submissionId": st.session_state[id_key],
                                "name": name,
                                "email": email,
                                "phone": phone,
                                "organization": organization,
                                "subject": subject,
                                "message": message,
                            },
                            "/api/contact",
                            "Message",
                        )
                    finally:
                        st.session_state["contact_submission_in_progress"] = False

                if accepted:
                    st.session_state["contact_flash_success"] = result_message
                    st.session_state["contact_form_version"] = form_version + 1
                    st.rerun()
                else:
                    st.error(result_message)

def render_inventory() -> None:
    st.title("Inventory")
    st.write("Open the CARE IDEA LAB inventory website.")
    st.link_button(
        "Open Inventory",
        "https://idea-lab-care-pie.onrender.com/",
        icon=":material/inventory_2:",
        type="primary",
    )

def resolve_api_base_url() -> str:
    raw_url = os.environ.get("IDEA_LAB_CONTACT_API_URL", "").strip()
    if not raw_url:
        is_production = (
            os.environ.get("RENDER", "").strip().lower() == "true"
            or bool(os.environ.get("RENDER_EXTERNAL_URL", "").strip())
            or os.environ.get("NODE_ENV", "").strip().lower() == "production"
            or os.environ.get("APP_ENV", "").strip().lower()
            in {"prod", "production"}
        )
        if is_production:
            return "https://idealab-1-a4hj.onrender.com"
        return "http://127.0.0.1:10000"

    normalized = raw_url.rstrip("/")
    for suffix in (
        "/api/contact",
        "/api",
        "/health",
    ):
        if normalized.lower().endswith(suffix.lower()):
            normalized = normalized[: -len(suffix)]
            break
    return normalized

def submit_email_request(
    payload: dict[str, object], endpoint: str, request_label: str
) -> tuple[bool, str]:
    api_base_url = resolve_api_base_url()

    full_url = f"{api_base_url}{endpoint}"
    parsed_base_url = urlparse(api_base_url)
    if (
        parsed_base_url.scheme not in {"http", "https"}
        or not parsed_base_url.netloc
        or parsed_base_url.username is not None
        or parsed_base_url.password is not None
    ):
        return (
            False,
            f"{request_label} not sent: IDEA_LAB_CONTACT_API_URL must be a full HTTP(S) base URL, "
            "not a relative path. Example: https://your-render-service.onrender.com",
        )

    request = Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=20) as response:
            response_body = response.read().decode("utf-8")
    except HTTPError as error:
        try:
            response_body = error.read().decode("utf-8", errors="replace")
        except (TimeoutError, socket.timeout):
            return (
                False,
                f"{request_label} received HTTP {error.code}, but the backend "
                "response timed out while reading it. Check backend logs before "
                "retrying; the submission identifier is reused to avoid duplicates.",
            )
        except HTTPException:
            return (
                False,
                f"{request_label} received HTTP {error.code}, but the backend "
                "returned an incomplete response.",
            )
        except OSError:
            return (
                False,
                f"{request_label} received HTTP {error.code}, but the backend "
                "connection failed while reading the response.",
            )
        try:
            body = json.loads(response_body)
        except json.JSONDecodeError:
            _log_backend_failure(api_base_url, "POST", "http_error", error.code)
            if error.code == 405:
                return (
                    False,
                    "The configured email backend returned HTTP 405 to POST. "
                    "Confirm IDEA_LAB_CONTACT_API_URL is the public base URL of "
                    "the Node.js backend service, not the Streamlit frontend, and "
                    "does not include an API path. The request must reach "
                    "POST /api/contact.",
                )
            if error.code == 504:
                return (
                    False,
                    f"{request_label} was not confirmed because the email "
                    "provider timed out. Delivery may be uncertain. Check the "
                    "Resend dashboard and backend Render logs before deciding "
                    "whether to submit again; do not retry "
                    "until you have checked.",
                )
            if error.code == 502:
                return (
                    False,
                    "The email gateway returned HTTP 502. The backend or mail "
                    "provider is currently unavailable; check the backend logs.",
                )
            if error.code == 500:
                return (
                    False,
                    "The email backend returned HTTP 500. No message was confirmed; "
                    "check the backend logs.",
                )
            if error.code == 403:
                return (
                    False,
                    "The backend rejected the request. Check that the website origin "
                    "is allowed by the backend.",
                )
            if error.code == 404:
                return (
                    False,
                    "The backend is reachable, but the requested API route was not "
                    "found. Confirm the backend URL and deploy the updated Node service.",
                )
            if error.code == 503:
                return (
                    False,
                    "The backend returned HTTP 503. Check its configuration and service logs.",
                )
            return (
                False,
                f"The email backend returned HTTP {error.code} with an invalid response.",
            )
        cors_rejected = (
            error.code == 403
            and isinstance(body, dict)
            and isinstance(body.get("message"), str)
            and "origin" in body["message"].casefold()
        )
        _log_backend_failure(
            api_base_url,
            "POST",
            "cors_rejected" if cors_rejected else "http_error",
            error.code,
        )
        if cors_rejected:
            return (
                False,
                "The backend rejected this frontend origin. Add the exact website "
                "origin to the backend FRONTEND_ORIGIN setting and redeploy.",
            )
        if isinstance(body, dict) and isinstance(body.get("message"), str):
            if error.code == 504:
                return False, f"{body['message']} (HTTP 504)."
            if error.code == 404:
                return (
                    False,
                    "The backend is reachable, but the requested API route was not "
                    "found. Confirm the backend URL and deploy the updated Node service.",
                )
            if error.code == 502:
                return (
                    False,
                    "The backend gateway returned HTTP 502. Check whether the "
                    "backend is starting, unavailable, or reporting a crash.",
                )
            if error.code == 503:
                return (
                    False,
                    f"{body['message']} (HTTP 503). Check backend configuration and logs.",
                )
            return False, f"{body['message']} (HTTP {error.code})."
        return False, f"The email backend returned HTTP {error.code}."
    except (TimeoutError, socket.timeout):
        _log_backend_failure(api_base_url, "POST", "timeout")
        return (
            False,
            f"{request_label} timed out while waiting for the email backend. "
            "The submission identifier is retained to prevent duplicate emails; "
            "check the backend health endpoint and Render logs before trying again.",
        )
    except URLError as error:
        if isinstance(error.reason, ConnectionRefusedError):
            _log_backend_failure(api_base_url, "POST", "connection_refused")
            return (
                False,
                "No backend is listening at the configured local address. Start "
                "the Node.js backend with `cd backend; npm.cmd start`.",
            )
        if isinstance(error.reason, (TimeoutError, socket.timeout)):
            _log_backend_failure(api_base_url, "POST", "timeout")
            return (
                False,
                "The email backend could not be reached before the connection "
                "timed out. Check that the backend is running and that "
                "IDEA_LAB_CONTACT_API_URL is reachable from the Streamlit server.",
            )
        if isinstance(error.reason, OSError):
            _log_backend_failure(api_base_url, "POST", "network")
            return (
                False,
                "A network error prevented a connection to the email backend. "
                "Check its address and confirm it is reachable from the Streamlit server.",
            )
        _log_backend_failure(api_base_url, "POST", "network")
        return (
            False,
            "The email backend could not be reached. Check that it is running and "
            "that IDEA_LAB_CONTACT_API_URL is reachable from the Streamlit server.",
        )
    except HTTPException:
        _log_backend_failure(api_base_url, "POST", "incomplete_response")
        return (
            False,
            f"{request_label} not confirmed: the email backend returned an incomplete response.",
        )
    except OSError:
        _log_backend_failure(api_base_url, "POST", "network")
        return (
            False,
            f"{request_label} not confirmed because the email backend connection failed. "
            "Check the backend URL and Render logs.",
        )
    except UnicodeDecodeError:
        _log_backend_failure(api_base_url, "POST", "invalid_response")
        return (
            False,
            f"{request_label} not sent: the email service returned an invalid response.",
        )

    try:
        body = json.loads(response_body)
    except json.JSONDecodeError:
        _log_backend_failure(api_base_url, "POST", "invalid_json")
        return (
            False,
            f"{request_label} not sent: the email service returned an invalid response.",
        )
    if isinstance(body, dict) and body.get("ok") is True:
        message = body.get("message")
        if isinstance(message, str) and message.strip():
            return True, message
    if isinstance(body, dict) and isinstance(body.get("message"), str):
        return False, body["message"]
    return False, f"{request_label} not sent: the email service returned an error."

st.markdown(
    """
    <style>
    :root {
        --idea-navy: #102B42;
        --idea-green: #1A8F9A;
        --idea-blue: #287CB3;
        --idea-light-blue: #DDF6F4;
        --idea-white: #FFFFFF;
        --idea-light-grey: #F3F7F8;
        --idea-dark-text: #14252F;
        --idea-border: #D5E4E8;
        --idea-muted: #526873;
    }
    .stApp,
    [data-testid="stAppViewContainer"] {
        background: var(--idea-light-grey);
        color: var(--idea-dark-text);
    }
    [data-testid="stHeader"] {
        background: rgba(243, 247, 248, 0.94);
    }
    [data-testid="stMainBlockContainer"] {
        max-width: 1280px;
        padding-top: 1.6rem;
        padding-bottom: 2.5rem;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0D151B, #142630);
        color: var(--idea-white);
    }
    [data-testid="stMainMenuPopover"] > div > div:last-child {
        display: none;
    }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {
        color: inherit;
    }
    main [data-testid="stHeading"] h1,
    main [data-testid="stHeading"] h2 {
        color: var(--idea-navy);
        letter-spacing: -0.025em;
    }
    main [data-testid="stHeading"] h1::after,
    main [data-testid="stHeading"] h2::after {
        display: block;
        width: 4.4rem;
        height: 0.22rem;
        margin-top: 0.48rem;
        border-radius: 1rem;
        background: linear-gradient(90deg, var(--idea-green), var(--idea-blue));
        content: "";
        transform: scaleX(0.45);
        transform-origin: left;
        animation: idea-underline-in 460ms ease-out forwards;
    }
    @keyframes idea-underline-in {
        to { transform: scaleX(1); }
    }
    main [data-testid="stVerticalBlock"]:not(:has(> [data-testid="stVerticalBlock"]))
    :has(> [data-testid="stElementContainer"] [data-testid="stHeading"]) {
        border-color: var(--idea-border) !important;
        border-radius: 1rem !important;
        background: var(--idea-white);
        box-shadow: 0 5px 18px rgba(18, 59, 99, 0.055);
        animation: idea-section-in 420ms ease-out both;
        transition: transform 180ms ease, box-shadow 180ms ease,
            border-color 180ms ease;
    }
    main [data-testid="stVerticalBlock"]:not(:has(> [data-testid="stVerticalBlock"]))
    :has(> [data-testid="stElementContainer"] [data-testid="stHeading"]):hover {
        border-color: rgba(39, 137, 201, 0.38) !important;
        box-shadow: 0 10px 26px rgba(18, 59, 99, 0.1);
        transform: translateY(-2px);
    }
    @keyframes idea-section-in {
        from { opacity: 0.82; transform: translateY(7px); }
        to { opacity: 1; transform: translateY(0); }
    }
    main [data-testid="stImage"] img {
        transition: transform 220ms ease, filter 220ms ease;
    }
    main [data-testid="stImage"]:hover img {
        transform: scale(1.018);
    }
    main [data-testid="stTextInput"] input,
    main [data-testid="stNumberInput"] input,
    main [data-testid="stTextArea"] textarea,
    main [data-testid="stDateInput"] input,
    main [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        border-color: var(--idea-border);
        background-color: var(--idea-white);
        color: var(--idea-dark-text);
        transition: border-color 160ms ease, box-shadow 160ms ease;
    }
    main [data-testid="stTextInputRootElement"]:focus-within,
    main [data-testid="stNumberInputContainer"]:focus-within,
    main [data-testid="stTextAreaRootElement"]:focus-within {
        border-color: var(--idea-blue);
        box-shadow: 0 0 0 0.15rem rgba(39, 137, 201, 0.16);
    }
    main [data-testid="stTextInput"] input:focus,
    main [data-testid="stNumberInput"] input:focus,
    main [data-testid="stTextArea"] textarea:focus,
    main [data-testid="stDateInput"] input:focus,
    main [data-testid="stSelectbox"] [data-baseweb="select"]:focus-within > div {
        border-color: var(--idea-blue);
        box-shadow: 0 0 0 0.15rem rgba(39, 137, 201, 0.16);
    }
    main button[kind="primary"],
    main [data-testid="stBaseButton-primary"] {
        border: 0;
        background: linear-gradient(110deg, var(--idea-navy), var(--idea-blue));
        color: var(--idea-white);
        transition: transform 160ms ease, box-shadow 160ms ease, filter 160ms ease;
    }
    main button[kind="primary"]:hover,
    main [data-testid="stBaseButton-primary"]:hover {
        box-shadow: 0 6px 16px rgba(18, 59, 99, 0.2);
        filter: saturate(1.12);
        transform: translateY(-1px);
    }
    main button[kind="secondary"],
    main [data-testid="stBaseButton-secondary"] {
        border-color: var(--idea-blue);
        background: linear-gradient(110deg, var(--idea-light-blue), var(--idea-white));
        color: var(--idea-navy);
        transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease;
    }
    main button[kind="secondary"]:hover,
    main [data-testid="stBaseButton-secondary"]:hover {
        border-color: var(--idea-green);
        box-shadow: 0 5px 14px rgba(18, 59, 99, 0.12);
        transform: translateY(-1px);
    }
    .activities-table-scroll {
        max-width: 100%;
        overflow-x: auto;
        border: 1px solid var(--idea-border);
        border-radius: 0.65rem;
        background: var(--idea-white);
        scrollbar-color: var(--idea-blue) var(--idea-light-blue);
    }
    .activities-table {
        width: 100%;
        min-width: 980px;
        table-layout: fixed;
        border-collapse: collapse;
        color: var(--idea-dark-text);
        font-size: 0.94rem;
    }
    .activities-table th,
    .activities-table td {
        padding: 0.85rem 0.9rem;
        text-align: left;
        vertical-align: top;
        overflow-wrap: anywhere;
        line-height: 1.5;
        border-bottom: 1px solid var(--idea-border);
    }
    .activities-table th {
        background: var(--idea-navy);
        color: var(--idea-white);
        font-weight: 650;
    }
    .activities-table tbody tr:nth-child(odd) {
        background: var(--idea-light-grey);
    }
    .activities-table tbody tr:nth-child(even) {
        background: var(--idea-white);
    }
    .activities-table tbody tr:last-child td {
        border-bottom: 0;
    }
    .activities-table th:nth-child(1),
    .activities-table td:nth-child(1) { width: 6%; }
    .activities-table th:nth-child(2),
    .activities-table td:nth-child(2) { width: 19%; }
    .activities-table th:nth-child(3),
    .activities-table td:nth-child(3) { width: 17%; }
    .activities-table th:nth-child(4),
    .activities-table td:nth-child(4) { width: 42%; }
    .activities-table th:nth-child(5),
    .activities-table td:nth-child(5) { width: 16%; }
    @media (max-width: 640px) {
        .activities-table { font-size: 0.88rem; }
        .activities-table th,
        .activities-table td { padding: 0.7rem; }
        [data-testid="stMainBlockContainer"] {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
    @media (prefers-reduced-motion: reduce) {
        *,
        *::before,
        *::after {
            scroll-behavior: auto !important;
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }
    }
    .st-key-main_navigation [role="radiogroup"] {
        gap: 0.35rem;
        display: flex;
        flex-direction: column;
        align-items: stretch;
        width: 100%;
        max-width: 100%;
        min-width: 0;
        box-sizing: border-box;
    }
    .st-key-main_navigation [role="radio"] {
        border: 1px solid transparent;
        border-radius: 0.8rem;
        padding: 0.55rem 0.7rem;
        background: transparent;
        color: #EAF5F6;
        transition: transform 160ms ease, box-shadow 160ms ease,
            border-color 160ms ease, background 160ms ease;
    }
    .st-key-main_navigation [role="radio"]:hover {
        border-color: var(--idea-green);
        box-shadow: 0 4px 14px rgba(18, 59, 99, 0.12);
        transform: translateY(-1px);
    }
    .st-key-main_navigation [role="radio"][aria-checked="true"] {
        border-color: #63C9CA;
        background: linear-gradient(110deg, #205565, #193443);
        color: var(--idea-white);
    }
    @media (max-width: 768px) {
        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
        }
        [data-testid="stHorizontalBlock"] > [data-testid="column"] {
            box-sizing: border-box;
            flex: 1 1 100% !important;
            width: 100% !important;
            min-width: 100% !important;
        }
        .st-key-main_navigation [role="radio"] {
            flex: 0 1 auto;
            min-width: 0;
            white-space: normal;
        }
    }
    div[class*="st-key-project-card-"] {
        transition: transform 160ms ease, box-shadow 160ms ease;
    }
    .project-image-placeholder {
        display: flex;
        align-items: center;
        justify-content: center;
        aspect-ratio: 16 / 9;
        margin-bottom: 0.75rem;
        border-radius: 0.75rem;
        background: linear-gradient(135deg, var(--idea-light-blue), var(--idea-border));
        color: var(--idea-muted);
        font-weight: 600;
        text-align: center;
    }
    .machine-showcase {
        position: relative;
        display: grid;
        grid-template-columns: minmax(150px, 0.72fr) minmax(0, 2fr);
        gap: clamp(1.25rem, 3vw, 2.5rem);
        align-items: center;
        overflow: hidden;
        margin-top: 0.6rem;
        padding: clamp(1.1rem, 3vw, 2.2rem);
        border: 1px solid rgba(115, 185, 218, 0.48);
        border-radius: 1.25rem;
        background:
            radial-gradient(ellipse at 12% 50%, rgba(74, 183, 199, 0.2), transparent 38%),
            linear-gradient(125deg, #10243b, #183d5b 58%, #14586b);
        color: #f5fbff;
        isolation: isolate;
    }
    .machine-showcase::before {
        position: absolute;
        z-index: -1;
        inset: -50%;
        background: repeating-linear-gradient(
            115deg,
            transparent 0 42px,
            rgba(116, 218, 218, 0.075) 43px 44px,
            transparent 45px 86px
        );
        content: "";
        animation: pcb-circuit-sweep 16s linear infinite;
    }
    .pcb-machine-visual {
        position: relative;
        display: grid;
        min-height: 17rem;
        place-items: center;
        animation: pcb-machine-arrive 850ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
    }
    .pcb-machine-visual::before {
        position: absolute;
        width: min(15rem, 100%);
        aspect-ratio: 1;
        border: 1px solid rgba(112, 224, 225, 0.35);
        border-radius: 50%;
        box-shadow: 0 0 38px rgba(49, 206, 211, 0.18), inset 0 0 38px rgba(49, 206, 211, 0.12);
        content: "";
        animation: pcb-orbit-pulse 4s ease-in-out infinite;
    }
    .pcb-machine-visual img {
        position: relative;
        z-index: 1;
        display: block;
        width: auto;
        max-width: 90%;
        height: 16rem;
        border: 4px solid rgba(239, 249, 253, 0.9);
        border-radius: 0.8rem;
        object-fit: contain;
        box-shadow: 0 18px 42px rgba(0, 0, 0, 0.36);
        transition: transform 280ms ease, box-shadow 280ms ease;
    }
    .pcb-machine-visual:hover img {
        transform: translateY(-5px) scale(1.035);
        box-shadow: 0 24px 48px rgba(0, 0, 0, 0.42);
    }
    .pcb-machine-label {
        position: absolute;
        z-index: 2;
        top: 0.15rem;
        left: 50%;
        padding: 0.35rem 0.75rem;
        border: 1px solid rgba(142, 235, 231, 0.4);
        border-radius: 999px;
        background: rgba(8, 25, 42, 0.72);
        color: #a7f0e2;
        font-size: 0.68rem;
        font-weight: 750;
        letter-spacing: 0.14em;
        transform: translateX(-50%);
    }
    .pcb-showcase-content {
        min-width: 0;
    }
    .pcb-showcase-eyebrow {
        margin: 0 0 0.45rem;
        color: #8de5d9;
        font-size: 0.74rem;
        font-weight: 750;
        letter-spacing: 0.16em;
    }
    .pcb-showcase-content h3 {
        margin: 0 0 0.45rem;
        color: #fff;
        font-size: clamp(1.45rem, 2.6vw, 2.15rem);
        line-height: 1.15;
    }
    .pcb-showcase-intro {
        margin: 0 0 1rem;
        color: rgba(240, 249, 255, 0.82);
    }
    .machine-example-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.65rem;
    }
    .machine-example-card {
        min-width: 0;
        padding: 0.8rem 0.9rem;
        border: 1px solid rgba(175, 226, 236, 0.2);
        border-radius: 0.8rem;
        background: rgba(234, 248, 255, 0.08);
        animation: pcb-card-arrive 650ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
        transition: transform 200ms ease, background 200ms ease, border-color 200ms ease;
    }
    .machine-example-card:nth-child(2) { animation-delay: 90ms; }
    .machine-example-card:nth-child(3) { animation-delay: 180ms; }
    .machine-example-card:nth-child(4) { animation-delay: 270ms; }
    .machine-example-card:nth-child(5) { animation-delay: 360ms; }
    .machine-example-card:nth-child(6) { animation-delay: 450ms; }
    .machine-example-card:hover {
        transform: translateY(-4px);
        border-color: rgba(141, 229, 217, 0.7);
        background: rgba(234, 248, 255, 0.15);
    }
    .machine-example-card h4 {
        margin: 0 0 0.25rem;
        color: #fff;
        font-size: 0.97rem;
        line-height: 1.3;
    }
    .machine-example-card p {
        margin: 0;
        color: rgba(240, 249, 255, 0.76);
        font-size: 0.83rem;
        line-height: 1.45;
    }
    .pcb-showcase-note {
        margin: 0.85rem 0 0;
        color: rgba(240, 249, 255, 0.65);
        font-size: 0.76rem;
    }
    @keyframes pcb-circuit-sweep {
        from { transform: translate3d(-3%, -2%, 0); }
        to { transform: translate3d(3%, 2%, 0); }
    }
    @keyframes pcb-orbit-pulse {
        0%, 100% { transform: scale(0.94); opacity: 0.5; }
        50% { transform: scale(1.04); opacity: 1; }
    }
    @keyframes pcb-machine-arrive {
        from { opacity: 0; transform: translateY(28px) scale(0.96); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @keyframes pcb-card-arrive {
        from { opacity: 0; transform: translateY(16px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @media (max-width: 700px) {
        .machine-showcase {
            grid-template-columns: minmax(0, 1fr);
        }
        .pcb-machine-visual {
            min-height: 15rem;
        }
        .pcb-machine-visual img {
            height: 13.5rem;
        }
    }
    @media (max-width: 420px) {
        .machine-example-grid {
            grid-template-columns: minmax(0, 1fr);
        }
    }
    @media (hover: hover) {
        div[class*="st-key-project-card-"]:hover {
            box-shadow: 0 8px 24px rgba(18, 59, 99, 0.14);
            transform: translateY(-3px);
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.image(BRAND_MARK, width="stretch", alt="CARE IDEA LAB")
    st.space("medium")
    st.caption("WORKSPACE")
    selected_page = st.radio("Main navigation", NAV_ITEMS, key="main_navigation",
                             format_func=navigation_label, label_visibility="collapsed")
    st.space("large")
    st.caption("CARE COLLEGE OF ENGINEERING")

st.caption(f"CARE IDEA LAB  /  {selected_page.upper()}")

if selected_page == "Home":
    render_home()
elif selected_page == "Mission & Vision":
    render_mission_vision()
elif selected_page == "Programs":
    render_programs()
elif selected_page == "Projects":
    render_projects()
elif selected_page == "Problem Hub":
    render_problem_hub(submit_email_request)
elif selected_page == "Machinery":
    render_machinery()
elif selected_page == "Inventory":
    render_inventory()
elif selected_page == "Contact":
    render_contact()
else:
    render_home()
