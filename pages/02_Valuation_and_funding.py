from unittest import result
import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np
from scipy import stats
from scipy.stats import skew, ttest_ind
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(
    page_title="Valuation Funding", layout="wide"
    )

df=st.session_state.get('unicorns_df')
if df is None:
    st.stop()

st.title("Valuation Funding")

st.sidebar.header(" Valuation Filters")
country_set = st.sidebar.multiselect(
    "Select Countries",
    options=sorted(df['country'].dropna().unique()),
    default=[]
)

industry_set = st.sidebar.multiselect(
    "Select Industries",
    options=sorted(df['industry'].dropna().unique()),
    default=[]
)

filtered=df.copy()
if country_set:
    filtered = filtered[filtered['country'].isin(country_set)]
if industry_set:
    filtered = filtered[filtered['industry'].isin(industry_set)]

st.markdown('### Valuation Distribution')
bins = [0,1,2,5,10,20,50,100,500]
labels = ['1-2B','2-5B','5-10B','10-20B','20-50B','50-100B','100-500B','500+']
filtered['valuation_bands'] = pd.cut(filtered['valuation'], bins = bins, labels = labels)
band_counts = filtered['valuation_bands'].value_counts().sort_index()
band_df = band_counts.reset_index()
band_df.columns = ['valuation_band','count']

col1,col2 = st.columns(2)
with col1:
    fig_bar = px.bar(
        band_df,
        x='count',
        y='valuation_band',
        orientation='h',
        title='Unicorn Count by Valuation Band',
        labels = {'count':'Number of Unicorns','valuation_band':'Valuation Band'},
        color_discrete_sequence=['#0F766E']
    ) 
    st.plotly_chart(fig_bar,key='bar_chart')
with col2:
    fig_pie = px.pie(
        band_df,
        values='count',
        names='valuation_band',
        title='Unicorn Count by Valuation Band (Pie Chart)',
        labels = {'count':'Number of Unicorns','valuation_band':'Valuation Band'},
        color_discrete_sequence=['#0F766E']
)
    st.plotly_chart(fig_pie,key='pie_chart')

skew_value = stats.skew(filtered['valuation'].values)
st.caption(f'Valuation skewness (positive=right-skewed): {skew_value}')


st.markdown(
    """
    **Insight - What:** Most unicorns cluster in the lower valuation bands (1-10B), with a long tail of mega-unicorns. This skewed distribution highlights the rarity of extremely high valuations and suggests a potential focus area for investors seeking outsized returns.
    **Action - Investors:** Consider targeting promising startups in the 1-10B range, which may have more growth potential and less competition than mega-unicorns.
    """
)

st.markdown('### Top Unicorns by Valuation') 
top_valuation = filtered.nlargest(5, 'valuation')[['company','country','industry','valuation']]
filtered['roi'] = filtered['valuation']/filtered['funding']
top_roi = filtered.nlargest(5, 'roi')[['company', 'roi','country','industry','valuation','funding']]

tab1, tab2 = st.tabs(['Top Valuations','Top ROI'])
with tab1:
    col_a, col_b = st.columns([2,1])
    with col_a:
        fig_top_val=px.bar(
            top_valuation.sort_values('valuation'),
            x='valuation',
            y='company',
            orientation='h',
            title='Top 10 Unicorns by Valuation',
            labels={'valuation':'Valuation (Billion USD)','company':'Company'}, 
            color_discrete_sequence=['#0F766E']
        )
        st.plotly_chart(fig_top_val,use_container_width=True)
    with col_b:
        st.dataframe(top_valuation.reset_index(drop=True))
        height = 300
        

with tab2:
    col_a, col_b = st.columns([2,1])
    with col_a:
        fig_top_roi=px.bar(
            top_roi.sort_values('roi'),
            x='roi',
            y='company',
            orientation='h',
            title='Top 10 Unicorns by ROI',
            labels={'roi':'ROI','company':'Company'}, 
            color_discrete_sequence=['#0F766E']
        )
        st.plotly_chart(fig_top_roi,use_container_width=True)
    with col_b:
        st.dataframe(top_roi.reset_index(drop=True))
        height = 300
        
st.markdown(
    """
**HOW:** Some unicorns achieve high valuations through rapid growth, market dominance, or disruptive innovation. However, a high valuation does not always correlate with high ROI, as it may reflect market hype or overvaluation. Investors should look beyond headline valuations and assess the underlying business fundamentals and growth potential to identify true value.
Use the **ROI tab to identify unicorns that have delivered strong returns relative to their funding, which may indicate more sustainable growth and better investment opportunities.**
    """
)

st.markdown('### Valuation over Time by industry')
year_range = st.slider(
    'Select Year Range', 
    int(filtered['date_joined'].min()),
    int(filtered['date_joined'].max()),
    (int(filtered['date_joined'].min()), int(filtered['date_joined'].max()))
)
#filtered = filtered[(filtered['date_joined'] >= year_range[0]) & (filtered['date_joined'] <= year_range[1])]
val_by_ind_year = filtered.groupby(['date_joined','industry'])['valuation'].sum().reset_index()
tab1, tab2 = st.tabs(['Heatmap','Trend Line'])
with tab1:
    fig_val_by_ind_year_heatnmap = px.density_heatmap(
        val_by_ind_year,
        x='date_joined',
        y='industry',
        z='valuation',
        color_continuous_scale='Blues',
    title='Total unicorn valuation by industry over the years'
    )
    st.plotly_chart(fig_val_by_ind_year_heatnmap)

with tab2:
    fig_val_by_ind_year_line = px.line(
        val_by_ind_year,
        x='date_joined',
        y='valuation',
    color='industry',
    title='Total unicorn valuation by industry over the years',
    markers=True
    )
    st.plotly_chart(fig_val_by_ind_year_line)
st.markdown(
    """
    **Insight - What:** The heatmap and trend line reveal that certain industries, such as Artificial Intelligence and Internet, have experienced significant growth in total unicorn valuation over the years. This suggests that these sectors are attracting more investment and may offer greater opportunities for high returns.
    **Action - Investors:** Consider focusing on high-growth industries like AI and Internet when evaluating potential unicorn investments, as they may provide better prospects for future valuation increases and ROI.
    """
)   

st.markdown('### Hypothesis Testing: Valuation Differences between Industries')
col_i1, col_i2 = st.columns(2)
industries = sorted(filtered['industry'].dropna().unique())
with col_i1:
   ind1= st.selectbox(
        'Industry 1',
        industries,
        index=industries.index('Artificial intelligence') if 'Artificial intelligence' in industries else 0
    )

with col_i2:
    ind2= st.selectbox(
        'Industry 2',
        industries,
        index= 0 if industries[0] != ind1 else 1
    )

if ind1==ind2:
    st.warning('Please select two different industries for comparison.')
else:
    tmp= df.copy()
    tmp['roi'] = tmp['valuation']/tmp['funding']
    tmp['year_to_unicorn']= tmp['date_joined'] - tmp['year_founded']
    metrics = {
        'Mean Valuation': 'valuation',
        'ROI': 'roi',
        'Year to Unicorn': 'year_to_unicorn'
    }
    result = []
    for label, col in metrics.items():
        industry1=tmp.loc[tmp['industry']!=ind1,col].dropna()
        industry2=tmp.loc[tmp['industry']!=ind2,col].dropna()
        result.append(
            {
                "Metric": label,
                f"{industry1} mean": round(float(industry1.mean()),2),
                f"{industry2} mean": round(float(industry2.mean()),2)
            }
        )
    t_stat, p_value = ttest_ind(industry1, industry2, equal_var=False)
    alpha = 0.05
    sig= 'yes' if p_value < alpha else 'no'
    if sig=='yes':
        st.success(
            "At least one industry has a significantly different valuation distribution between {ind1} and {ind2}"
        )
        st.markdown(
            """
**Action** When chooosing between these two industries, investors should consider the underlying factors driving valuation differences, such as market size, growth potential, and competitive landscape. A significant difference may indicate that one industry is more attractive for investment based on current market conditions and future prospects.
"""
        )

    else:
        st.info(
            "There is no statistically significant difference in valuation distributions between {ind1} and {ind2}} at the 0.05 significance level."
        )
        st.markdown(
            """
**Action** Investors should evaluate other factors beyond industry classification, such as individual company performance, management team, and market trends, when making investment decisions, as the lack of significant valuation differences suggests that industry alone may not be a strong predictor of investment success.
"""
        )

st.markdown('### Similar unicorns by industry profile')
industry_encoded= pd.get_dummies(df['industry'])
similarity_matrix= cosine_similarity(industry_encoded)

def recommendation_similarity(company_name,df,similarity_matrix,n=5):
  idx = df[df['company']==company_name].index[0]
  similarity_indices = np.argsort(similarity_matrix[idx])[::-1][:n+1]
  return df.loc[similarity_indices,['company','industry','valuation']]

company_options = sorted(df['company'].dropna().unique())
selected_company = st.selectbox(
    'Select a company to find similar unicorns based on industry profile:',
    options=company_options,
    index=company_options.index('Stripe') if 'Stripe' in company_options else 0
)

n_recs = st.slider('Number of default companies:',3,10)
recs = recommendation_similarity(selected_company,df,similarity_matrix,n_recs)
col_r1, col_r2 = st.columns([1,2])
with col_r1:
    st.metric('Selected Unicorn',selected_company)
    st.metric('Industry',df.loc[df['company']==selected_company,'industry'].iloc[0])
    st.metric('Valuation (B)',float(df.loc[df['company']==selected_company,'valuation'].iloc[0]))
with col_r2:
    st.dataframe(recs.reset_index(drop=True))

st.markdown(
    """
    **Insight - What:** The similarity analysis based on industry profiles can help identify unicorns that share similar market dynamics and growth potential. This can provide investors with insights into which companies may have comparable trajectories and risks.
    **Action - Investors:** Use the similarity recommendations to explore additional investment opportunities within the same industry cluster, as these companies may benefit from similar market trends and investor interest, potentially leading to better diversification and risk management in your portfolio.
    """
)
