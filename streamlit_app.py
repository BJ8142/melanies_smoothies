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

# Display nutrition information for selected ingredients
if ingredients_list:
    ingredients_string = ''

    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen + ' '

        st.subheader(fruit_chosen + ' Nutrition Information')

        smoothiefroot_response = requests.get(
            "https://my.smoothiefroot.com/api/fruit/" + fruit_chosen,
            timeout=10
        )

        smoothiefroot_response.raise_for_status()

        sf_df = st.dataframe(
            data=smoothiefroot_response.json(),
            use_container_width=True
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

        except Exception:
            st.error("Unable to submit the order. Check the app logs.")
