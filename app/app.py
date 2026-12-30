if not st.session_state.signed_in:
    st.markdown("### WELCOME BACK")
    st.title("Sign in")
    st.caption("Use your workshop account to open the dashboard.")

    if "demo_email" not in st.session_state:
        st.session_state.demo_email = ""
    if "demo_pass" not in st.session_state:
        st.session_state.demo_pass = ""

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Use technician"):
            st.session_state.demo_email = "technician@ml10.local"
            st.session_state.demo_pass = "ml10demo"
            st.rerun()
    with c2:
        if st.button("Use mentor"):
            st.session_state.demo_email = "mentor@ml10.local"
            st.session_state.demo_pass = "ml10demo"
            st.rerun()

    show_pw = st.checkbox("Show password")
    with st.form("login_form"):
        email = st.text_input("Email", value=st.session_state.demo_email, placeholder="you@workshop.local")
        password = st.text_input(
            "Password",
            value=st.session_state.demo_pass,
            type="default" if show_pw else "password",
            placeholder="Enter password",
        )
        submitted = st.form_submit_button("Sign in ›", type="primary")

    if submitted:
        if email.strip() and password:
            st.session_state.signed_in = True
            st.rerun()
        else:
            st.error("Email and password enter pannunga (demo: technician@ml10.local / ml10demo).")
    st.stop()