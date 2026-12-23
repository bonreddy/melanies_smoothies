# Import python packages
import streamlit as st
from snowflake.snowpark.context import get_active_session
from snowflake.snowpark.functions import col, when_matched

# Write directly to the app
st.title(f":cup_with_straw: Pending Smoothie Orders :cup_with_straw:")
st.write(
  """Orders need to be filled."""
)

###option = st.selectbox('What is your favourite fruit?',
                     #### ('Banana','Strawberries','Peaches'))

###st.write('Your favourite fruit is', option)

#name_on_order = st.text_input('Name on Smoothie')
#st.write('The name on Smoothie will be', name_on_order)


session = get_active_session()
#my_dataframe = session.table("smoothies.public.orders").select(col('INGREDIENTS'),col('NAME_ON_ORDER'),col('ORDER_FILLED'))
#st.dataframe(data=my_dataframe, use_container_width=True)


my_dataframe = session.table("smoothies.public.orders") \
    .filter(col("ORDER_FILLED") == 0) \
    .collect()

if my_dataframe:
    editable_df = st.data_editor(my_dataframe)
    submitted = st.button('Submit')
    
    if submitted:
        
        og_dataset = session.table("smoothies.public.orders")
        edited_dataset = session.create_dataframe(editable_df)

        try:
            og_dataset.merge(edited_dataset
                     , (og_dataset['ORDER_UID'] == edited_dataset['ORDER_UID'])
                     , [when_matched().update({'ORDER_FILLED': edited_dataset['ORDER_FILLED']})]
                    )
            st.success("Order(s) Updates!",icon="👍")
        except:
            st.write('Something went wrong.')
else:
    st.success('There are no pending orders right now',icon="👍" )
