import pandas as pd
import json
import base64
import streamlit as st
from openai import OpenAI


client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

st.title("AI Invoice Assistant")
st.write("Upload an invoice file")

uploaded_file = st.file_uploader("Invoice file", type=["pdf"])

if uploaded_file is not None:
    st.write(uploaded_file.name)
    st.pdf(uploaded_file)

if st.button("Extract Data", key="extract"):
    if uploaded_file is not None:
        file_data=uploaded_file.getvalue()
        encoded_file = base64.b64encode(file_data).decode("utf-8")


        response = client.responses.create(
            model="gpt-6-luna", 
            input=[
                {
                    "role": "user",
                    "content":[
                        {
                            "type":"input_file",
                            "filename":uploaded_file.name,
                            "file_data":f"data:application/pdf;base64,{encoded_file}"
                        },
                        {
                            "type": "input_text",
                            "text": """Extract the invoice information.
                            Return only valid JSON with keys: vendor, invoice_number, date, subtotal, tax, total. Use null for missing values. Do not include Markdown or explanations."""
                        }
                    ]
                }
            ]
        )
        invoice_data = json.loads(response.output_text)
        df = pd.DataFrame([invoice_data])
        st.dataframe(df)
        
        csv = df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="invoice.csv",
            mime="text/csv"
        )
    
    else:
        st.warning("Please upload an invoice first.")