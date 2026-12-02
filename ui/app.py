"""Streamlit interface for the HR Policy and Leave Assistant."""

from datetime import date

import requests
import streamlit as st

API_BASE_URL = "http://127.0.0.1:8000"
REQUEST_TIMEOUT = 20

st.set_page_config(
    page_title="HR Policy and Leave Assistant",
    page_icon="🏢",
    layout="wide",
)


# ---------------------------------------------------------
# API COMMUNICATION
# ---------------------------------------------------------

def api_request(method: str, path: str, payload: dict | None = None,
                params: dict | None = None):
    """Send an authenticated request to the FastAPI backend."""

    headers = {
        "Authorization": f"Bearer {st.session_state['access_token']}"
    }

    try:
        response = requests.request(
            method=method,
            url=f"{API_BASE_URL}{path}",
            headers=headers,
            json=payload,
            params=params,
            timeout=REQUEST_TIMEOUT,
        )

    except requests.RequestException:
        st.error(
            "Cannot connect to the HR Assistant API. "
            "Check that the FastAPI server is running."
        )
        return None

    if response.ok:
        if response.content:
            return response.json()
        return {}

    try:
        error_data = response.json()
        detail = error_data.get("detail", "Request failed.")
    except ValueError:
        detail = "The server returned an unexpected response."

    st.error(f"API error ({response.status_code}): {detail}")
    return None


# ---------------------------------------------------------
# LOGIN AND LOGOUT
# ---------------------------------------------------------

def login(employee_id: str, password: str) -> None:
    """Authenticate the user through FastAPI."""

    try:
        response = requests.post(
            f"{API_BASE_URL}/auth/login",
            json={
                "employee_id": employee_id,
                "password": password,
            },
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code == 200:
            user = response.json()

            st.session_state["access_token"] = user["access_token"]
            st.session_state["employee_id"] = user["employee_id"]
            st.session_state["full_name"] = user["full_name"]
            st.session_state["role"] = user["role"]

            st.rerun()

        elif response.status_code == 401:
            st.error("Invalid employee ID or password.")

        else:
            st.error(f"Login failed. HTTP {response.status_code}.")

    except requests.RequestException:
        st.error("Cannot connect to the HR Assistant API.")


def logout() -> None:
    """Clear the user's session."""

    for key in (
        "access_token",
        "employee_id",
        "full_name",
        "role",
    ):
        st.session_state.pop(key, None)

    st.rerun()


def show_login() -> None:
    """Display the login page."""

    st.title("🏢 HR Policy and Leave Assistant")
    st.caption("Your workplace policies and leave services in one place.")

    with st.form("login_form"):
        employee_id = st.text_input("Employee ID")
        password = st.text_input("Password", type="password")

        submitted = st.form_submit_button(
            "Sign in",
            use_container_width=True,
        )

        if submitted:
            if not employee_id.strip() or not password:
                st.warning("Enter both your employee ID and password.")
            else:
                login(employee_id.strip(), password)


# ---------------------------------------------------------
# POLICY ASSISTANT
# ---------------------------------------------------------

def show_policy_assistant() -> None:
    """Ask questions about HR policies and display citations."""

    st.subheader("📚 HR Policy Assistant")
    st.write(
        "Ask questions about company policies. "
        "Answers are based on the policy documents you are permitted to access."
    )

    with st.form("policy_form"):
        question = st.text_area(
            "Your policy question",
            placeholder="Example: What is the work from home policy?",
        )
        submitted = st.form_submit_button("Ask policy assistant")

    if submitted:
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            with st.spinner("Searching permitted policy documents..."):
                result = api_request(
                    "POST",
                    "/policies/ask",
                    payload={"question": question.strip()},
                )

            if result is not None:
                if result.get("found"):
                    st.success("Relevant policy information found.")
                else:
                    st.warning(
                        "The available policy documents do not contain "
                        "enough information to answer this question. "
                        "Please contact HR."
                    )

                st.write(result.get("answer", "No answer was returned."))

                citations = result.get("citations", [])
                if citations:
                    st.markdown("**Sources**")
                    for citation in citations:
                        st.caption(
                            f"{citation.get('document_id', 'Document')} "
                            f"— {citation.get('section', 'Section')}"
                        )


# ---------------------------------------------------------
# EMPLOYEE LEAVE SERVICES
# ---------------------------------------------------------

def show_leave_balance() -> None:
    """Display the authenticated employee's leave balances."""

    st.subheader("🌴 My Leave Balance")

    if st.button("Refresh leave balance"):
        st.rerun()

    balances = api_request("GET", "/leave/balance")

    if balances is not None:
        if balances:
            st.dataframe(
                balances,
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No leave balance records were returned.")


def show_leave_application() -> None:
    """Submit a leave request for the authenticated employee."""

    st.subheader("📝 Apply for Leave")
    st.info(
        "Submitting this form creates a real leave request "
        "for manager review."
    )

    with st.form("leave_application_form"):
        leave_type = st.selectbox(
            "Leave type",
            ["earned", "sick", "casual"],
        )

        start_date = st.date_input(
            "Start date",
            value=date.today(),
        )

        end_date = st.date_input(
            "End date",
            value=date.today(),
        )

        reason = st.text_area(
            "Reason",
            placeholder="Enter the reason for your leave (at least 10 characters).",
        )

        submitted = st.form_submit_button("Submit leave request")

    if submitted:
        if end_date < start_date:
            st.error("End date cannot be before the start date.")
        elif len(reason.strip()) < 10:
            st.error("Please enter a reason with at least 10 characters.")
        else:
            payload = {
                "leave_type": leave_type,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "reason": reason.strip(),
            }

            with st.spinner("Submitting your leave request..."):
                result = api_request(
                    "POST",
                    "/leave/requests",
                    payload=payload,
                )

            if result is not None:
                st.success("Your leave request was submitted.")
                st.json(result)


def show_employee_requests() -> None:
    """Display the employee's leave request history."""

    st.subheader("📋 My Leave Requests")

    requests_data = api_request("GET", "/leave/requests")

    if requests_data is not None:
        if requests_data:
            st.dataframe(
                requests_data,
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("You have no leave requests yet.")


# ---------------------------------------------------------
# AGENT CHAT
# ---------------------------------------------------------

def show_agent_chat() -> None:
    """Interact with the HR assistant agent."""

    st.subheader("🤖 HR Assistant Chat")
    st.write(
        "Ask about HR policies or your leave balance. "
        "The assistant can also help prepare a leave request."
    )

    st.warning(
        "The assistant may submit a leave request when you explicitly "
        "ask it to. Submitted requests go to manager review."
    )

    with st.form("agent_chat_form"):
        message = st.text_area(
            "Message",
            placeholder="Example: What is my leave balance?",
        )
        submitted = st.form_submit_button("Send message")

    if submitted:
        if not message.strip():
            st.warning("Please enter a message.")
        else:
            with st.spinner("The HR assistant is working..."):
                result = api_request(
                    "POST",
                    "/agent/chat",
                    payload={"message": message.strip()},
                )

            if result is not None:
                st.markdown("**Assistant response**")
                st.write(result.get("message", "No response was returned."))

                citations = result.get("citations", [])
                if citations:
                    st.markdown("**Policy sources**")
                    for citation in citations:
                        st.caption(
                            f"{citation.get('document_id', 'Document')} "
                            f"— {citation.get('section', 'Section')}"
                        )


# ---------------------------------------------------------
# MANAGER SERVICES
# ---------------------------------------------------------

def show_manager_requests() -> None:
    """Display and process leave requests assigned to this manager."""

    st.subheader("👥 Pending Leave Requests")

    pending = api_request("GET", "/leave/manager/pending")

    if pending is None:
        return

    if not pending:
        st.info("There are no pending leave requests.")
        return

    for request_item in pending:
        request_id = request_item["request_id"]

        with st.expander(
            f"Request #{request_id} — "
            f"{request_item['employee_id']} — "
            f"{request_item['status']}"
        ):
            st.write(f"**Employee:** {request_item['employee_id']}")
            st.write(f"**Leave type:** {request_item['leave_type']}")
            st.write(
                f"**Dates:** {request_item['start_date']} "
                f"to {request_item['end_date']}"
            )
            st.write(f"**Days:** {request_item['number_of_days']}")
            st.write(f"**Reason:** {request_item['reason']}")

            with st.form(f"decision_form_{request_id}"):
                decision = st.selectbox(
                    "Decision",
                    ["approve", "reject"],
                    key=f"decision_{request_id}",
                )

                decision_reason = st.text_area(
                    "Decision reason",
                    key=f"reason_{request_id}",
                    placeholder="Explain your decision.",
                )

                submitted = st.form_submit_button("Submit decision")

            if submitted:
                if not decision_reason.strip():
                    st.error("Enter a decision reason.")
                else:
                    result = api_request(
                        "POST",
                        f"/leave/requests/{request_id}/decision",
                        payload={
                            "decision_reason": decision_reason.strip()
                        },
                        params={"decision": decision},
                    )

                    if result is not None:
                        status_text = "approved" if decision == "approve" else "rejected"
                        st.success(f"Request #{request_id} was {status_text}.")
                        st.rerun()


# ---------------------------------------------------------
# MAIN DASHBOARD
# ---------------------------------------------------------

def show_dashboard() -> None:
    """Display features according to the authenticated user's role."""

    full_name = st.session_state["full_name"]
    employee_id = st.session_state["employee_id"]
    role = st.session_state["role"]

    st.title("🏢 HR Policy and Leave Assistant")
    st.caption("A secure workspace for HR policies and leave management.")

    st.sidebar.success(f"Signed in as {full_name}")
    st.sidebar.write(f"Employee ID: {employee_id}")
    st.sidebar.write(f"Role: {role.replace('_', ' ').title()}")

    if st.sidebar.button("Logout", use_container_width=True):
        logout()

    if role == "employee":
        policy_tab, leave_tab, history_tab, agent_tab = st.tabs(
            [
                "📚 Policies",
                "🌴 Leave Services",
                "📋 My Requests",
                "🤖 HR Assistant",
            ]
        )

        with policy_tab:
            show_policy_assistant()

        with leave_tab:
            show_leave_balance()
            st.divider()
            show_leave_application()

        with history_tab:
            show_employee_requests()

        with agent_tab:
            show_agent_chat()

    elif role == "manager":
        policy_tab, requests_tab, agent_tab = st.tabs(
            [
                "📚 Policies",
                "👥 Leave Approvals",
                "🤖 HR Assistant",
            ]
        )

        with policy_tab:
            show_policy_assistant()

        with requests_tab:
            show_manager_requests()

        with agent_tab:
            show_agent_chat()

    else:
        st.info(
            "You are signed in, but this dashboard currently has no "
            "additional HR administrator screens configured."
        )
        show_policy_assistant()


# ---------------------------------------------------------
# APPLICATION ENTRY POINT
# ---------------------------------------------------------

if "access_token" not in st.session_state:
    show_login()
else:
    show_dashboard()