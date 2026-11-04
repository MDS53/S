import pandas as pd
import streamlit as st


def main():
    st.header('This is Header')
    st.sidebar.write('Here you can upload a file')
    upload_file=st.sidebar.file_uploader('Drag and Drop the file')

    if upload_file is not None:
        try:
            if upload_file.name.endswith('.csv'):
                df=pd.read_csv(upload_file)
            else:
                df=pd.read_excel(upload_file)
            
            st.sidebar.success('File Uploaded Sucessfully')
            st.subheader("Do you like df in St")
            st.dataframe(df.head())
        except Exception as e:
            print(e)

if __name__=="__main__":
    main()