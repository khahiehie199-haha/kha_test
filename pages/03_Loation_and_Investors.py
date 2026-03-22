from unittest import result
import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np
from scipy import stats
from scipy.stats import skew, ttest_ind
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(
    page_title="Unicorn Location and Investors", layout="wide"
    )

df=st.session_state.get('unicorns_df')
if df is None:
    st.stop()

st.title("Unicorn Location and Investors")

#st.sidebar.header(" Location Filters")

country_set = st.sidebar.multiselect(
    "Select Countries",
    options=sorted(df['country'].dropna().unique()),
    default=[]
)

filtered=df.copy()
if country_set:
    filtered = filtered[filtered['country'].isin(country_set)]

st.markdown("### Unicorns by geographical location")
city_industry_counts = (
    filtered
    .groupby(['city', 'industry'])
    .size()
    .reset_index(name='count')
)

city_industry_counts_fig = px.treemap(
    city_industry_counts,
    path=['city', 'industry'],
    values='count',
    title='City-Industry Unicorn Hubs'
)
st.plotly_chart(city_industry_counts_fig, key="treemap_chart")

st.markdown(
    """
**Insights - Where:** Larrge cities with strong tech ecosystems, such as San Francisco, Beijing, and Bangalore, are prominent unicorn hubs. The treemap reveals that certain industries, like Artificial Intelligence and Internet, dominate in specific cities, indicating regional specialization. This suggests that proximity to talent, investors, and industry clusters plays a crucial role in unicorn formation.
**Action:** Entrepreneurs should consider the advantages of locating in established tech hubs, while investors may find opportunities by focusing on regions with high unicorn activity.
"""
)

st.markdown("### Top city-industry combinations hubs")
st.dataframe(city_industry_counts.sort_values('city', ascending=False).head(15))

st.markdown("### Top Investors in Unicorns")
all_investors = filtered['investors'].str.split(', ').explode().str.strip().value_counts()
top_n=st.selectbox("Select number of top investors to display", options=[5,10,20,30], index=0)
top_investors = all_investors.head(top_n).reset_index()
top_investors.columns = ['investor','count']
col1, col2 = st.columns([2,1])
with col1:
    top_investors_fig_barv = px.bar(
        top_investors,
        x="investor",
        y="count",
        title=f"Top {top_n} Investors",
        labels={"investor": "Investor", "count": "Count"},
    )
    top_investors_fig_barv.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(top_investors_fig_barv)
with col2:
    st.dataframe(top_investors)
st.markdown(
    """
    **Insights - Why:** The concentration of unicorns in specific cities and industries highlights the importance of location in startup success. Proximity to talent, investors, and industry clusters can provide critical advantages. Additionally, the dominance of certain investors suggests that their networks and expertise may significantly influence unicorn growth.
    **Action:** Entrepreneurs should strategically choose their location to maximize access to resources and networks. Investors should consider the influence of location and industry when evaluating potential unicorn investments, as these factors can impact growth trajectories and returns.
    """
)
st.markdown('### Detailed unicorn list')
col_country, col_city, col_industry = st.columns(3)
with col_country:
    country_filter = st.selectbox(
        'Country',
        options=['All'] + sorted(filtered['country'].dropna().unique())
    )
with col_city:
    city_filter = st.selectbox(
        'City',
        options=['All'] + sorted(filtered['city'].dropna().unique())
    )
with col_industry:
    industry_filter = st.selectbox(
        'Industry',
        options=['All'] + sorted(filtered['industry'].dropna().unique())
    )

detailed = filtered.copy()
if country_filter != 'All':
    detailed = detailed[detailed['country'] == country_filter]
if city_filter != 'All':
    detailed = detailed[detailed['city'] == city_filter]
if industry_filter != 'All':
    detailed = detailed[detailed['industry'] == industry_filter]

cols = ['company', 'country', 'city', 'industry', 'valuation', 'funding', 'year_founded', 'date_joined', 'investors']    

st.dataframe(detailed[cols].sort_values('valuation', ascending=False).reset_index(drop=True))
st.markdown(
    """
    **Insights - What:** The detailed unicorn list allows for granular analysis of individual companies, their locations, industries, valuations, and investors. This can reveal patterns such as which cities or industries are producing the most valuable unicorns, and which investors are most active in these high-growth companies.
    **Action:** Entrepreneurs can use this information to identify potential role models and mentors in their industry and location. Investors can analyze this data to identify trends and opportunities for investment in specific cities, industries, or companies.
    """
)   