# Dataset: Kaggle Olist Brazilian E-Commerce

**Required dataset source:** https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

This project uses the Brazilian E-Commerce Public Dataset by Olist. The dataset is distributed on Kaggle as nine related CSV files. The Kaggle dataset page currently identifies the licence as CC BY-NC-SA 4.0; review the current terms on Kaggle before redistributing any data.

## Download from Kaggle
Install and authenticate the Kaggle CLI using your own Kaggle account:
\`\`\`bash
python -m pip install kaggle
kaggle datasets download -d olistbr/brazilian-ecommerce -p data/raw --unzip
\`\`\`
Keep Kaggle credentials outside this repository. Never commit API tokens, cookies, or \`kaggle.json\`.

Expected CSV files:
- \`olist_orders_dataset.csv\`
- \`olist_order_items_dataset.csv\`
- \`olist_order_payments_dataset.csv\`
- \`olist_order_reviews_dataset.csv\`
- \`olist_customers_dataset.csv\`
- \`olist_products_dataset.csv\`
- \`olist_sellers_dataset.csv\`
- \`olist_geolocation_dataset.csv\`
- \`product_category_name_translation.csv\`

Raw data is excluded from Git by default. Put the original Kaggle files in \`data/raw/\`. Alternatively set \`OLIST_DATA_DIR\` to another local folder containing the CSV files.

## Source citation
Olist. *Brazilian E-Commerce Public Dataset by Olist*. Kaggle. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce. Accessed 6 December 2026.


## Optional: run the analysis in GitHub Actions
The repository includes a manual workflow at Actions → Kaggle analysis and report. To run it without downloading the data onto your Mac, add two repository Actions secrets under Settings → Secrets and variables → Actions:
- KAGGLE_USERNAME
- KAGGLE_KEY

Create these values from your own Kaggle account API settings. Do not paste them into issues, source files, README files or chat. Then open the Actions tab, select “Kaggle analysis and report”, and choose “Run workflow”. The workflow downloads from the official Kaggle dataset endpoint, runs the pipeline, generates the DOCX report and publishes the outputs as a 30-day workflow artifact. The raw source files are not committed into Git.
