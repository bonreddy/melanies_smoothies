import streamlit as st
import requests
from snowflake.snowpark.functions import col

# Page title
st.title("🥤 Customize Your Smoothie 🥤")

st.write("Choose the fruits you want in your custom smoothie!")

# Customer name
name_on_order = st.text_input("Name on Smoothie")

if name_on_order:
    st.write("The name on Smoothie will be", name_on_order)

# Connect to Snowflake
try:
    cnx = st.connection("snowflake")
    session = cnx.session()

    # Retrieve available fruits
    my_dataframe = (
        session.table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS")
        .select(col("FRUIT_NAME"))
    )

    # Convert Snowflake data to a Python list
    fruit_options = [
        row["FRUIT_NAME"]
        for row in my_dataframe.collect()
    ]

    # Ingredient selection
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

            # Insert order using parameterized SQL
            insert_query = """
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS
                (INGREDIENTS, NAME_ON_ORDER)
                VALUES (?, ?)
            """

            session.sql(
                insert_query,
                params=[ingredients_string, name_on_order]
            ).collect()

            st.success(
                f"Your Smoothie is ordered, {name_on_order}!",
                icon="✅"
            )

except Exception as e:
    st.error("Unable to connect to Snowflake or process the order.")
    st.exception(e)


# SmoothieFroot API
st.subheader("Fruit Nutrition Information")

try:
    smoothiefroot_response = requests.get(
        "https://my.smoothiefroot.com/api/fruit/watermelon",
        timeout=10
    )

    smoothiefroot_response.raise_for_status()

    #st.json(smoothiefroot_response.json())
    sf_df = st.dataframe(data=smoothiefroot_response.json(),use_container_width=True)

except requests.exceptions.RequestException:
    st.warning("Unable to retrieve fruit information.")
