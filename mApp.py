import pandas as pd
import streamlit as st


def load_data():
    df = pd.read_excel("Transactions.xlsx")
    df["CustomerStateCode"] = df["CustomerStateCode"].fillna("unknown")
    df["DeliveryDate"] = df["DeliveryDate"].fillna(pd.to_datetime('2021-02-15'))
    df["revenue"] = df["ProductPrice"] * df["Quantity"]
    df["delivery_time"] = (df["DeliveryDate"] - df["OrderDate"]).dt.days
    df["order_month"] = df["OrderDate"].dt.to_period('M').astype(str)
    df["age"] = 2025 - df["CustomerDOB"].dt.year
    df["age_group"] = pd.cut(df["age"],
                         bins = [0, 18, 25, 35, 45, 60, 100],
                         labels = ["<18","18-25","26-35","36-45","46-60","60-100"])
    return df

   

try:
    df = load_data()

    st.title("transaction sales app")

    filters = {
        "CustomerGender": df["CustomerGender"].unique(),
        "CustomerState": df["CustomerState"].unique(),
        "CustomerContinent": df["CustomerContinent"].unique(),
        "CustomerDOB": df["CustomerDOB"].unique(),
        "CustomerID": df["CustomerID"].unique(),
        "ProductName": df["ProductName"].unique(),
        "ProductBrand": df["ProductBrand"].unique(),
        "ProductColor": df["ProductColor"].unique(),
        "ProductCategory": df["ProductCategory"].unique(),
        "StoreID": df["StoreID"].unique(),
        "StoreState": df["StoreState"].unique(),
        "StoreOpenDate": df["StoreOpenDate"].unique(),
        "OrderDate": df["OrderDate"].unique(),
        "DeliveryDate": df["DeliveryDate"].unique(),
    }

    selected_filters = {}

    for key, options in filters.items():
        selected_filters[key] = st.sidebar.multiselect(key,options)

    filtered_df = df.copy()

    for key, selected_values in selected_filters.items():
        if selected_values:
            filtered_df = filtered_df[filtered_df[key].isin(selected_values)]

    #section2:
    avg_delivery = filtered_df["delivery_time"].mean()
    product_revenue = filtered_df["revenue"].sum()
    order_monthly = filtered_df["OrderNumber"].nunique()
    store_revenue = filtered_df["revenue"].sum()

    st.write("### QUICK DISPLAY OF TRANSACTIONS")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("avg delivery: ",f"{avg_delivery:,.2f}")
    with col2:
        st.metric("product revenue: ",f"{product_revenue:,.2f}")
    with col3:
        st.metric("order monthly: ",order_monthly)
    with col4:
        st.metric("store revenue: ",f"{store_revenue:,.2f}")

    st.write("### Analysis findings")
    

    st.write("")
    temp_1 = filtered_df.groupby("ProductName")["revenue"].sum().reset_index().sort_values(by="revenue",ascending=False)
    st.dataframe(temp_1)

    import altair as alt


    chart_1 = alt.Chart(temp_1).mark_bar().encode(
        x=alt.X("ProductName",sort=temp_1),
        y="revenue"
    ).properties(
        title = f"product name by revenue"
    )
    chart_1

    temp_2 = filtered_df.groupby("CustomerState",as_index=False)["delivery_time"].mean()
   
    chart_2 = alt.Chart(temp_2).mark_area().encode(
        x=alt.X("CustomerState:N",sort='-y'),
        y=alt.Y("delivery_time:Q")
    ).properties(
        title = f"average revenue by delivery time"
    )
    chart_2

    temp_3 = filtered_df.groupby("order_month",as_index=False)["OrderNumber"].nunique()
   
    chart_3 = alt.Chart(temp_3).mark_line(point=True).encode(
        x=alt.X("order_month:T"),
        y=alt.Y("OrderNumber:Q")
    ).properties(
        title = f"total orders per month"
    )
    chart_3

    temp_4 = filtered_df.groupby("StoreState")["revenue"].sum().reset_index().sort_values(by="revenue",ascending=False).head(10)
   
    chart_4 = alt.Chart(temp_4).mark_arc().encode(
        theta=alt.Theta(field="revenue",type="quantitative"),
        
        color=alt.Color(field="StoreState",type="nominal"),

        tooltip=["StoreState","revenue"]
    ).properties(
        title = f"store state with highest revenue"
    )
    chart_4

    # age group of customers based on highest revenue
    st.write("### age group per revenue")
    temp_5 = filtered_df.groupby("age_group")["revenue"].sum().reset_index()

    st.dataframe(temp_5)

    chart_5 = alt.Chart(temp_5).mark_bar().encode(
        x=alt.X("age_group:N"),
        y=alt.Y("revenue:Q")
    ).properties(
        height= 200,
        title= "age group per revenue"
    )
    st.altair_chart(chart_5,use_container_width=True)
    


    # display the data
    st.dataframe(filtered_df)


except Exception as e:
    st.error("Error: check error details")

    with st.expander("error details"):
        st.code(str(e))
