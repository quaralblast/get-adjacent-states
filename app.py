import streamlit as st
from google.cloud import bigquery
from google.cloud.exceptions import GoogleCloudError

# A list of US states for the dropdown selector.
# Note: "District of Columbia" is in the dataset but is not a state and has been excluded.
us_states = [
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado",
    "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii", "Idaho",
    "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana",
    "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota",
    "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada",
    "New Hampshire", "New Jersey", "New Mexico", "New York",
    "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon",
    "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota",
    "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
    "West Virginia", "Wisconsin", "Wyoming",
]

@st.cache_data(ttl=3600)
def get_neighboring_states(state_name: str) -> list[str]:
    try:

        project_id = st.secrets["project_id"] 
        client = bigquery.Client(project=project_id)

        query = """
                SELECT
                neighbor
                FROM
                `bigquery-public-data.geo_us_boundaries.adjacent_states`,
                UNNEST(neighbors_state) AS neighbor
                WHERE
                state_name = @input_state
                ORDER BY
                neighbor;
                """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("input_state", "STRING", state_name),
            ]
        )

        query_job = client.query(query, job_config=job_config)
        results = [row.neighbor for row in query_job]
        return results

    except GoogleCloudError as e:
        st.error("Access Denied: Make sure your Project ID is correct and has BigQuery enabled.")
        st.error(f"Details: {e}")
        return []

# --- Streamlit App UI ---

st.title("🗺️ US Neighboring States Finder")

st.markdown(
    "Select a US state from the dropdown below to see a list of its neighboring states. "
    "This app uses the `bigquery-public-data.geo_us_boundaries` dataset."
)

# Create a dropdown for the user to select a state.
selected_state = st.selectbox(
    "Select a state:",
    options=us_states,
    index=None,
    placeholder="Choose a state...",
)

if selected_state:
    with st.spinner(f"Finding neighbors for {selected_state}..."):
        neighboring_states = get_neighboring_states(selected_state)

    if neighboring_states:
        st.success(f"**{selected_state}** is bordered by the following states:")
        # Display the states in a formatted list.
        for state in neighboring_states:
            st.markdown(f"- {state}")
    else:
        # This handles states with no land neighbors (like Alaska and Hawaii)
        # or if an error occurred during the query.
        st.info(f"**{selected_state}** has no neighboring states.")
