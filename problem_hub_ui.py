"""Streamlit views for the CARE IDEA LAB Problem Hub."""

import re
import sqlite3

import streamlit as st

import problem_hub as hub


def notify(send_email, kind, record_id, name, email, organization, title, visibility):
    payload = {
        "submissionId": record_id,
        "name": name,
        "email": email,
        "phone": "",
        "organization": organization,
        "subject": f"Problem Hub {kind} submission",
        "message": (f"A {kind} was submitted to the Problem Hub.\n"
                    f"Record ID: {record_id}\nTitle: {title}\nVisibility: {visibility}\n"
                    "Review the record in the Problem Hub database."),
    }
    accepted, message = send_email(payload, "/api/contact", "Team notification")
    if accepted:
        hub.mark_notified(kind, record_id)
    return accepted, message


def valid_email(email):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()))


def finish_submission(send_email, kind, record_id, name, email, organization, title, visibility):
    with st.spinner("Notifying the CARE IDEA LAB team..."):
        accepted, message = notify(send_email, kind, record_id, name, email, organization, title, visibility)
    if accepted:
        st.success(f"Submission saved and team notification sent. Reference {record_id}.")
    else:
        st.warning(f"Submission saved. Team notification was not confirmed. Reference {record_id}.")
        st.caption(message)


def submit_problem(send_email):
    st.subheader("Submit a problem")
    st.write("Share a problem with the CARE IDEA LAB team for review.")
    with st.form("hub_problem", clear_on_submit=False):
        title = st.text_input("Problem title", max_chars=160)
        category = st.selectbox("Category", ["Engineering", "Manufacturing", "Electronics", "Environment", "Healthcare", "Community", "Other"])
        description = st.text_area("Problem statement", max_chars=12000, height=180)
        expected = st.text_area("Expected outcome", max_chars=4000)
        attachment = st.file_uploader("Supporting file (optional, up to 5 MB)", type=["pdf", "png", "jpg", "jpeg", "txt"])
        st.markdown("#### Submitted by")
        name = st.text_input("Full name", max_chars=120)
        email = st.text_input("Contact email", max_chars=254)
        affiliation = st.selectbox("Affiliation type", ["Individual", "School", "College", "Company", "Other organization"])
        organization = st.text_input("Organization name (if applicable)", max_chars=160)
        visibility = st.radio("Visibility", ["Private", "Public"], horizontal=True,
                              help="Private submissions stay with the team. Public statements can be published after review.")
        consent = st.checkbox("I understand the team will receive these details and may publish the statement and organization name if I selected Public.")
        submitted = st.form_submit_button("Submit problem", type="primary")
    if submitted:
        if not title.strip() or not description.strip() or not name.strip() or not valid_email(email) or not consent:
            st.error("Enter a title, statement, name and valid email, and confirm the submission terms.")
            return
        if affiliation != "Individual" and not organization.strip():
            st.error("Enter the organization name for this affiliation.")
            return
        if attachment is not None and attachment.size > 5 * 1024 * 1024:
            st.error("The attachment must be 5 MB or smaller.")
            return
        try:
            record_id = hub.add_problem(title=title.strip(), description=description.strip(), expected=expected.strip(),
                category=category, name=name.strip(), email=email.strip(), affiliation=affiliation,
                organization=organization.strip(), visibility=visibility,
                attachment_name=attachment.name if attachment else None,
                attachment=attachment.getvalue() if attachment else None)
            finish_submission(send_email, "problem", record_id, name.strip(), email.strip(), organization.strip(), title.strip(), visibility)
        except (OSError, sqlite3.Error) as error:
            st.error(f"Could not save or notify the team. Please contact the lab. {error}")


def browse_problems(send_email, solved=False):
    st.subheader("Solved problems" if solved else "Problem statements")
    try:
        problems = hub.public_problems(solved)
    except (OSError, sqlite3.Error):
        st.error("The problem board is temporarily unavailable.")
        return
    query = st.text_input("Search problems", key=f"hub_search_{solved}", type="search").strip().casefold()
    problems = [p for p in problems if query in " ".join(str(p[k]) for k in ("title", "description", "category")).casefold()]
    if not problems:
        st.info("No matching published problems yet.")
        return
    for problem in problems:
        with st.container(border=True):
            st.badge(problem["status"], color="green" if solved else "blue")
            st.markdown("#### " + problem["title"])
            st.caption(f'{problem["category"]} · {problem["affiliation"]}' + (f' · {problem["organization"]}' if problem["organization"] else ""))
            st.text(problem["description"])
            if problem["expected"]:
                st.markdown("**Expected outcome**")
                st.text(problem["expected"])
            if solved:
                for solution in hub.accepted_solutions(problem["id"]):
                    st.markdown("**Accepted solution**")
                    st.text(solution["description"])
                    if solution["organization"]:
                        st.caption(solution["organization"])
    if solved:
        return
    lookup = {p["id"]: p for p in problems}
    st.subheader("Submit a solution")
    selected = st.selectbox("Choose a problem", list(lookup), format_func=lambda key: lookup[key]["title"])
    with st.form("hub_solution"):
        description = st.text_area("Your proposed solution", max_chars=12000, height=180)
        name = st.text_input("Full name", max_chars=120)
        email = st.text_input("Contact email", max_chars=254)
        organization = st.text_input("Organization name (optional, shown if accepted)", max_chars=160)
        consent = st.checkbox("I agree to team review and publication of my solution and organization name if accepted.")
        submitted = st.form_submit_button("Submit solution", type="primary")
    if submitted:
        if not description.strip() or not name.strip() or not valid_email(email) or not consent:
            st.error("Enter a solution, name and valid email, and confirm the submission terms.")
            return
        try:
            record_id = hub.add_solution(selected, description=description.strip(), name=name.strip(), email=email.strip(), organization=organization.strip())
            finish_submission(send_email, "solution", record_id, name.strip(), email.strip(), organization.strip(), lookup[selected]["title"], "Public after acceptance")
        except (ValueError, OSError, sqlite3.Error) as error:
            st.error(f"Could not save the solution. {error}")


def render_problem_hub(send_email):
    st.title("Problem Hub")
    st.write("Discover real-world problems, share a challenge, or propose a solution.")
    st.caption("Names and affiliations are self-reported. Private submissions are visible to the review team through its review process.")
    view = st.segmented_control("Problem Hub sections", ["Problem statements", "Submit a problem", "Solved problems"],
                                default="Problem statements", width="stretch")
    if view == "Submit a problem":
        submit_problem(send_email)
    else:
        browse_problems(send_email, solved=view == "Solved problems")
