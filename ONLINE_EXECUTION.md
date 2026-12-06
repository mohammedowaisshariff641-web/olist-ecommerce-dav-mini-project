# Online execution guide

## A. Run the main project in Kaggle Notebooks

The Jupyter notebook is the primary academic deliverable. The notebook is stored at:

`notebooks/01_olist_dav_analysis.ipynb`

1. Sign in to [Kaggle](https://www.kaggle.com/).
2. Open the [Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
3. Select **New Notebook** (or open an existing Kaggle notebook).
4. In the notebook, use **Add Input** and attach **Brazilian E-Commerce Public Dataset by Olist**.
5. Import or copy the repository notebook `notebooks/01_olist_dav_analysis.ipynb` into Kaggle Notebook.
6. In Notebook Settings, enable Internet if Kaggle asks for permission. This is needed for the notebook to clone the supporting project code from GitHub.
7. Run the notebook cells from top to bottom. The setup cell locates the attached Kaggle CSV files and copies them into the project data folder.
8. If Kaggle shows a different dataset folder name, the setup cell searches under `/kaggle/input` for `olist_orders_dataset.csv` automatically.

**Important:** Attach the dataset as a Kaggle input. Do not upload Kaggle API keys or credentials into the notebook. The raw CSVs are intentionally excluded from the public GitHub repository.

## B. Online interactive dashboard

The dashboard is built with Streamlit and is maintained in `dashboard/app.py`. It is designed to be deployed from this GitHub repository using [Streamlit Community Cloud](https://share.streamlit.io/).

The dashboard deployment must have access to the original Kaggle CSV files. Do not place private Kaggle credentials in source code or commit raw data files. Configure the deployment's secrets securely and use the project's documented Kaggle data acquisition process before publishing the dashboard. The dashboard deployment should be completed and tested after the Kaggle dataset access is configured.

## C. What to submit/demo

- The Kaggle Notebook URL (online execution of the main analysis).
- The GitHub repository URL (source code, notebook, tests and documentation).
- The deployed Streamlit dashboard URL, once deployment and dataset access have been verified.
- The generated report based only on actual notebook/pipeline outputs.

Never claim that the dashboard is live until it has been deployed and opened successfully.
