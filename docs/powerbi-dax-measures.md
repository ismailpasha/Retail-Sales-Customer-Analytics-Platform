# Power BI notes

The dashboard images in the images folder are the design I followed.
Measures I used in Power BI:

```DAX
Revenue = CALCULATE ( SUM ( order_items[price] ), orders[order_status] = "delivered" )
Delivered Orders = CALCULATE ( COUNTROWS ( orders ), orders[order_status] = "delivered" )
Customers = DISTINCTCOUNT ( customers[customer_unique_id] )
Avg Order Value = DIVIDE ( [Revenue], [Delivered Orders] )
Avg Review = AVERAGE ( reviews[review_score] )
Late Orders = CALCULATE ( COUNTROWS ( orders ),
    orders[order_status] = "delivered",
    orders[order_delivered_customer_date] > orders[order_estimated_delivery_date] )
Late % = DIVIDE ( [Late Orders], [Delivered Orders] )
Avg Delivery Days = AVERAGEX ( FILTER ( orders, orders[order_status] = "delivered" ),
    DATEDIFF ( orders[order_purchase_timestamp], orders[order_delivered_customer_date], DAY ) )
Revenue MoM % =
VAR prev = CALCULATE ( [Revenue], DATEADD ( dim_date[date], -1, MONTH ) )
RETURN DIVIDE ( [Revenue] - prev, prev )
```

Pages: 1 Executive Overview, 2 Delivery and Reviews, 3 Customers,
4 Sellers and Categories, 5 Payments and Forecast.
Slicers: month, customer state, category, payment type.
Currency is BRL (R$), not dollars. I fixed that from my first version.
