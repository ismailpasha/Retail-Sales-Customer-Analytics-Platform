# Retail Sales and Customer Analytics Platform

This project uses the Olist dataset from Kaggle. Olist is a Brazilian
marketplace, so the money values are in reais (R$), not dollars. My
first dashboard had a $ sign by mistake, I fixed that.

The data has 99,441 orders from 2016 to 2018. I loaded the tables into
PostgreSQL, wrote SQL queries for the analysis, cleaned the data in
Python notebooks, and built the dashboard below. There is also a Power
BI file in the powerbi folder.

## Numbers from the data

- Revenue from delivered orders: R$13.22M (item price, freight not included)
- Freight on delivered orders: R$2.20M
- Delivered orders: 96,478 out of 99,441 total
- Customers: 96,096 unique customers
- Average order value: R$137
- Average review score: 4.16 out of 5
- Average delivery time: 12.6 days, median 10 days
- Late deliveries: 8.1%
- Repeat customers: only 3.0% ordered more than once

## Dashboard pages

![Executive Overview](images/01-executive-overview.png)

![Delivery and Reviews](images/02-delivery-and-reviews.png)

![Customers](images/03-customers.png)

![Sellers and Categories](images/04-sellers-and-categories.png)

![Payments and Forecast](images/05-payments-and-forecast.png)

## Things I found

1. Sao Paulo state (SP) is 38% of revenue. RJ is second with 13% and
   MG third with 12%. So sales are concentrated in the south east.

2. Delivery speed matters for reviews. Orders delivered in 5 days or
   less have a 4.45 average review. Orders taking more than 30 days
   drop to 2.25. Late delivery is worst in MA state at 19.7%.

3. Repeat buying is very low. Only 3.0% of customers ordered again,
   and cohort retention after the first month is under 1% in most
   months. Growth in this data comes from new customers. This was
   very different from my UK e-commerce project where repeat rate
   was 65.6%.

4. Health and beauty is the top category with R$1.23M (9.4%).
   The top 17 categories make about 80% of revenue.

5. Credit card is 78% of payment value and many customers pay in
   installments. Boleto is 18%.

6. November 2017 is the biggest month at R$988K, which is the Black
   Friday period.

## How I defined things

- Revenue is item price for delivered orders only. I did not include
  freight, and I did not count cancelled or unavailable orders.
  That is why revenue here is R$13.22M and not the R$13.59M from my
  first version.
- customer_id changes for every order in this dataset.
  customer_unique_id is the actual person, so I used that for repeat
  customers and cohorts.
- Months with less than 1000 orders at the start and end of the data
  are marked partial and left out of growth and forecast numbers.
- Seller and product ids are hashed, so I ranked sellers by revenue
  and review score instead of printing ids on the dashboard.
- The forecast is a simple baseline using median monthly growth.

## Running the code

```
pip install -r requirements.txt
python scripts/build_dashboard.py
python -m unittest discover -s tests -v
```

Raw csv files should be in data/raw. The geolocation file is not
needed for the dashboard.

## Folder structure

```
data/raw/        original Olist csv files
data/cleaned/    cleaned tables and summary outputs
data/processed/  master dataset
images/          dashboard pages
notebooks/       EDA and data integration notebooks
powerbi/         pbix file
scripts/         build_dashboard.py
sql/             table creation, keys, views, business queries
src/             data loading, metrics, dashboard code
tests/           checks for the metric calculations
```

SQL files 01 to 10 are the database setup and business queries.
File 11 has the delivery and review queries I added later.
Power BI measures are in docs/powerbi-dax-measures.md.

## Tools used

Python (pandas, matplotlib), PostgreSQL, Power BI

Mohammed Ismail Pasha
GitHub: https://github.com/ISMAILPASHA
LinkedIn: https://www.linkedin.com/in/ismail-pasha-368722378
