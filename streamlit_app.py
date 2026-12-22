import streamlit as st
import requests
from snowflake.snowpark import Session
from snowflake.snowpark.functions import col

# Connect to Snowflake
@st.cache_resource
def get_session():
    return Session.builder.configs(
        st.secrets["snowflake"]
    ).create()

session = get_session()

# App title
st.title("🥤 Customize Your Smoothie! 🥤")

st.write("Choose the fruits you want in your custom Smoothie!")

# Customer name
name_on_order = st.text_input("Name On Smoothie:")

st.write("The Name on the smoothie will be:", name_on_order)

# Get fruit options
my_dataframe = session.table(
    "SMOOTHIES.PUBLIC.FRUIT_OPTIONS"
).select(col("FRUIT_NAME"))

fruit_options = [
    row["FRUIT_NAME"]
    for row in my_dataframe.collect()
]

# Select ingredients
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_options,
    max_selections=5
)

# Submit order
if st.button("Submit Order"):

    if not name_on_order.strip():
        st.warning("Please enter your name.")

    elif not ingredients_list:
        st.warning("Please select at least one ingredient.")

    else:
        ingredients_string = " ".join(ingredients_list)

        try:
            session.sql(
                """
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS
                (INGREDIENTS, NAME_ON_ORDER)
                SELECT ?, ?
                """,
                params=[
                    ingredients_string,
                    name_on_order
                ]
            ).collect()

            st.success(
                "Your Smoothie is ordered!",
                icon="✅"
            )

        except Exception as e:
            st.error("Unable to submit the order. Check the app logs.")
# SmoothieFroot API
st.subheader("🍉 Watermelon Nutrition Information")

try:
    smoothiefroot_response = requests.get(
        "https://my.smoothiefroot.com/api/fruit/watermelon",
        timeout=10
    )

    smoothiefroot_response.raise_for_status()

    nutrition_data = smoothiefroot_response.json()

    # Display API data as a dataframe
    sf_df = st.dataframe(
        data=nutrition_data,
        use_container_width=True
    )

except requests.exceptions.RequestException:
    st.warning("Watermelon nutrition information is currently unavailable.")

except (ValueError, TypeError):
    st.warning("Unable to display the nutrition information.")
