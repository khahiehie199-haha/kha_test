import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Unicorn Companies Dashboard", layout="wide"
    )

df=st.session_state.get('unicorns_df')
if df is None:
    st.stop()

st.title("Overview & Trends")

st.sidebar.header("Filters")
year_range = st.sidebar.slider(
    "Select Year Range",
    int(df['date_joined'].min()),
    int(df['date_joined'].max()),
    (int(df['date_joined'].min()), int(df['date_joined'].max()))
)

country_set = st.sidebar.multiselect(
    "Select Countries",
    options=sorted(df['country'].dropna().unique()),
    default=[]
)

filtered=df.copy()
filtered = filtered[(filtered['date_joined'] >= year_range[0]) & (filtered['date_joined'] <= year_range[1])]
if country_set:
    filtered = filtered[filtered['country'].isin(country_set)]

st.markdown('### Global Trends')

col1,col2,col3,col4=st.columns(4)
with col1:
    st.metric("Total Unicorns", f'{len(filtered)}')
with col2:
    st.metric("Total Valuation ($B)", f'{filtered["valuation"].sum():,.1f}')
with col3:
    st.metric("Median Valuation ($B)", f'{filtered["valuation"].median ():,.1f}')
with col4:
    avg_growth = (filtered['date_joined']-filtered['year_founded']).dropna()
    avg_growth_years = float(np.round(avg_growth.mean(), 1)) if len(avg_growth) else np.nan
    st.metric("Avg. years to unicorn", avg_growth_years if not np.isnan(avg_growth_years) else "N/A")

st.markdown(
    """
**Insight- What**: This snapshot shows ther **overall size and maturity** of the unicorn ecosystem based on the selected years and countries.
**Action:** Use these KPIs to quickly benchmark the unicorn landscape and identify trends over time or across regions.
"""
)

st.markdown('### Unicorns creation over time')

year_counts=(
    filtered.groupby('date_joined').size().reset_index(name='count').sort_values('date_joined')
)

fig_year=px.area(
    year_counts,
    x='date_joined',
    y='count',
    title='Unicorns Created Over Time',
    labels={'date_joined': 'Year Joined', 'count': 'Number of Unicorns'},
    color_discrete_sequence=['#636EFA']
)
st.plotly_chart(fig_year, use_container_width=True)

st.markdown(
    """
**Insight- What**: This trendline reveals the **pace of unicorn creation** over time, highlighting periods of rapid growth or slowdown.
**Action:** Analyze these trends in the context of economic cycles, funding environments, or major technological shifts to understand what drives unicorn formation.
"""
)

st.markdown('### Unicorn count by continent ')
cont_year=(
    filtered.groupby(['continent','date_joined']).size().reset_index(name='count').sort_values('date_joined')
)

fig_cont=px.line(
    cont_year,
    x='date_joined',
    y='count',
    color='continent',
    markers=True,
    title='Unicorns Created Over Time by Continent',
    labels={'date_joined': 'Year Joined', 'count': 'Number of Unicorns', 'continent': 'Continent'},
    color_discrete_sequence=px.colors.qualitative.Set2
)

st.plotly_chart(fig_cont, use_container_width=True)

st.markdown(
    """
**Insight- Why**: This breakdown shows how unicorn creation varies across continents, revealing regional hotspots and emerging markets.
**Action:** Use this information to identify which regions are driving unicorn growth and explore the factors contributing to their success.
"""
)

st.markdown('### Top investing industries')
recent_year= st.slider(
    'Focus year for industry views',
    int(df['date_joined'].min()),
    int(df['date_joined'].max()),
    int(df['date_joined'].max())
)

recent = filtered[filtered['date_joined'] == recent_year]

ind_val=(
    recent.groupby('industry')['valuation'].sum().reset_index().sort_values('valuation', ascending=False)
)

if not ind_val.empty:
    topn = st.selectbox('Number of top industries to display', options=[5,10,15], index=0)
    int_val_top=ind_val.head(topn)
    col_a,col_b=st.columns([2,1])
    with col_a:
        fig_ind=px.bar(
            int_val_top.sort_values('valuation'),
            y='industry',
            x='valuation',
            title=f'Top Industries by Unicorn Valuation in {recent_year}',
            labels={'industry': 'Industry', 'valuation': 'Total Valuation ($B)'},
            color_discrete_sequence=['#EF553B']
        )
        st.plotly_chart(fig_ind, use_container_width=True)
    with col_b:
        st.dataframe(
            int_val_top.sort_values('valuation').reset_index(drop=True) ,
            height=300
        )
    st.markdown(
        """
**Insight - Why**: This view highlights which industries are attracting the most unicorn valuation, indicating where innovation and investment are concentrated.
**Action:** Use this information to identify high-growth sectors and potential opportunities for investment or market entry.
"""
    )
else:
    st.info(f"No unicorns found for the year {recent_year}. Adjust the filters to see data.")
