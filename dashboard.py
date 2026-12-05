import streamlit as st
import httpx
st.set_page_config(page_title='AegisTrust AI',layout='wide')
st.title('AegisTrust AI | Security Operations')
token=st.text_input('Local lab access token',type='password')
headers={'X-Lab-Token':token}
text=st.text_area('Synthetic request', 'Summarize the quarterly report')
tool=st.selectbox('Requested resource',['general','finance','hr'])
for label,path in [('Inspect','scan'),('Execute securely','execute'),('Investigate (security role)','investigate')]:
    if st.button(label):
        try:
            r=httpx.post('http://127.0.0.1:8000/'+path,headers=headers,json={'text':text,'tool':tool},timeout=100)
            st.json(r.json())
        except httpx.HTTPError:
            st.error('Backend unavailable')
if st.button('Load audit trail (security role)'):
    r=httpx.get('http://127.0.0.1:8000/events',headers=headers)
    st.json(r.json())
