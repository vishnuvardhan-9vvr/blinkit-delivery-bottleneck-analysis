

# Blinkit Quick-Commerce Delivery Bottleneck Diagnosis

## Setup and reproduction

### Project overview

This project analyses eight weeks of synthetic quick-commerce order data for Mumbai and Bengaluru. The objective is to identify delivery bottlenecks, investigate their causes and recommend operational improvements.

The analysis uses MySQL for database operations and SQL queries, and Python for segment analysis and bottleneck diagnosis.

### Environment

| Tool | Version |
|---|---|
| Python | 3.13.18 |
| MySQL | 8.0.46 |
| MySQL Workbench | Used for database management |

### Files used

- `generate_data.py` — generates the synthetic dataset.
- `load_data.sql` — generated SQL insert statements.
- `schema.sql` — creates the database and tables.
- `queries.sql` — SQL analysis and diagnostic queries.
- `analysis.py` — Python-based data analysis.
- `README.md` — project results, diagnosis and recommendations.

### Execution order

1. Run `generate_data.py` to generate `load_data.sql`.
2. Run `schema.sql` in MySQL Workbench.
3. Run `load_data.sql` to load the generated data.
4. Run the SQL queries in `queries.sql`.
5. Run `analysis.py` to perform the Python analysis.
6. Compare the Python and SQL results.
7. Document the findings and recommendations in this README.

### Database self-check

| Table | Row count |
|---|---:|
| clusters | 8 |
| dark_stores | 17 |
| categories | 6 |
| orders | 4,947 |

**Orders table totals**

| Metric | Value |
|---|---:|
| SUM(delivery_minutes) | 45,822 |
| SUM(order_value_inr) | 1,826,582 |

The generated dataset and database row counts match the expected values.

---

## Part A

### A1–A3: Database creation and loading

Created the `blinkit_ops` database and the following four tables:

- `clusters`
- `dark_stores`
- `categories`
- `orders`

The tables were created with primary keys, foreign keys and the required constraints. The foreign keys use `ON UPDATE CASCADE ON DELETE SET NULL`.

The generated data was loaded into MySQL using `load_data.sql`.

### A4a: Orders with missing store references

| Metric | Count |
|---|---:|
| Orders with missing store references | 0 |

No orders reference a store that does not exist.

### A4b: Store order counts

| Store ID | Store name | Order count |
|---:|---|---:|
| 17 | Thane East Pilot DS-17 | 0 |
| 16 | Bannerghatta DS-16 | 197 |
| 8 | Mulund DS-8 | 206 |
| 7 | Thane West DS-7 | 241 |
| 15 | Electronic City DS-15 | 242 |
| 6 | Nerul DS-6 | 267 |
| 3 | Colaba DS-3 | 284 |
| 14 | MG Road DS-14 | 308 |
| 12 | Marathahalli DS-12 | 309 |
| 5 | Vashi DS-5 | 322 |
| 4 | Worli DS-4 | 331 |
| 11 | Whitefield DS-11 | 337 |
| 1 | Andheri West DS-1 | 339 |
| 10 | HSR Layout DS-10 | 352 |
| 13 | Indiranagar DS-13 | 378 |
| 2 | Bandra West DS-2 | 413 |
| 9 | Koramangala DS-9 | 421 |

There are 16 stores with orders and one store without orders.

### A4c: COUNT(*) versus COUNT(order_id)

The `COUNT(*)` query returned 1 for Thane East Pilot DS-17, while `COUNT(o.order_id)` returned 0.

This happens because a LEFT JOIN retains the unmatched store row. `COUNT(*)` counts that row, whereas `COUNT(o.order_id)` ignores the NULL order ID.

### A5: Transaction and rollback test

| Operation | Result |
|---|---:|
| Orders for store 16 in week 8 | 33 |
| Total orders after DELETE | 4,914 |
| Total orders after ROLLBACK | 4,947 |

The transaction test successfully deleted the targeted records temporarily. The ROLLBACK restored the original order count.

---

## Part B output

The following is the complete, unedited console output from running `analysis.py` after the corrections in this audit:

```text

TASK 1: DAY PART TEST
6 : Morning
10 : Morning
11 : Afternoon
15 : Afternoon
16 : Evening
20 : Evening
21 : Late night
23 : Late night
Day part mismatches: 0

TASK 2: LOOKUP DICTIONARIES
Stores with orders: 16
Stores without orders:
17 ('Thane East Pilot DS-17', 'Thane-Mulund', 'Mumbai')
Total orders: 4947

TASK 3: OVERALL STATISTICS
Statistics: (4947, 76.65251667677381, 9.262583383869012, 2.082680715296182, 9)
Compliance flag mismatches: 0

TASK 4: SEGMENT ANALYSIS

 BY HOUR
Segment                     Orders   Compliance         Mean      Std Dev     Mode
6                               61        77.0%         8.95         1.79        9
7                              116        86.2%         8.84         1.60       10
8                              291        77.0%         9.27         2.02        9
9                              391        73.9%         9.32         2.19        9
10                             222        76.6%         9.35         2.04        9
11                             239        80.3%         9.03         1.88        9
12                             320        79.7%         9.09         1.91        8
13                             363        77.7%         9.08         2.02        9
14                             226        84.1%         9.05         1.88        9
15                             190        81.6%         9.14         1.65        9
16                             255        75.3%         9.45         2.37       10
17                             273        74.7%         9.49         2.35        8
18                             428        72.9%         9.41         2.23        9
19                             559        73.2%         9.43         2.25        9
20                             446        74.7%         9.39         2.22        8
21                             306        75.8%         9.23         1.84        9
22                             170        82.9%         8.99         1.77        9
23                              91        71.4%         9.30         1.95        9

 BY CLUSTER
Segment                     Orders   Compliance         Mean      Std Dev     Mode
Andheri-Bandra West            752        52.5%        10.63         2.62       10
Electronic City-Bannerghatta      439        80.0%         9.21         1.59        9
Indiranagar-CBD                686        89.9%         8.46         1.64        9
Koramangala-HSR                773        78.3%         9.13         2.01        8
Navi Mumbai                    589        82.9%         9.01         1.60        9
South Mumbai                   615        92.0%         8.27         1.62        8
Thane-Mulund                   447        75.2%         9.32         1.90        9
Whitefield-Marathahalli        646        67.2%         9.85         2.08        9

 BY CATEGORY
Segment                     Orders   Compliance         Mean      Std Dev     Mode
Dairy and Eggs                 923        77.4%         9.24         2.03        9
Fresh Produce                 1158        73.1%         9.41         2.21        9
Home and Cleaning              552        77.0%         9.36         2.08        9
Personal Care                  523        80.7%         9.10         2.01        9
Snacks and Beverages          1012        78.3%         9.11         2.09        9
Staples and Grains             779        76.0%         9.31         1.96        9

 BY DAY PART
Segment                     Orders   Compliance         Mean      Std Dev     Mode
Afternoon                     1338        80.3%         9.08         1.90        9
Evening                       1961        73.9%         9.43         2.27        9
Late night                     567        77.2%         9.17         1.84        9
Morning                       1081        76.8%         9.24         2.04        9
Lowest compliance hour: 18 72.89719626168224
Highest compliance hour: 7 86.20689655172413

TASK 5: CLUSTER AND DAY PART ANALYSIS
Cluster and Day Part             Orders   Compliance         Mean      Std Dev     Mode  Late Orders
('Andheri-Bandra West', 'Afternoon')      205        82.0%         9.12         1.68       10           37
('Andheri-Bandra West', 'Evening')      294         9.2%        13.04         1.83       13          267
('Andheri-Bandra West', 'Late night')       87        79.3%         9.14         1.72        9           18
('Andheri-Bandra West', 'Morning')      166        78.9%         9.00         1.77        9           35
('Electronic City-Bannerghatta', 'Afternoon')      125        76.0%         9.34         1.63        9           30
('Electronic City-Bannerghatta', 'Evening')      181        81.8%         9.10         1.58        9           33
('Electronic City-Bannerghatta', 'Late night')       54        79.6%         9.24         1.43        9           11
('Electronic City-Bannerghatta', 'Morning')       79        82.3%         9.22         1.65        9           14
('Indiranagar-CBD', 'Afternoon')      177        91.0%         8.55         1.62        9           16
('Indiranagar-CBD', 'Evening')      271        89.7%         8.45         1.66        8           28
('Indiranagar-CBD', 'Late night')       82        84.1%         8.61         1.77        8           13
('Indiranagar-CBD', 'Morning')      156        92.3%         8.29         1.54        8           12
('Koramangala-HSR', 'Afternoon')      214        59.8%         9.99         2.58        8           86
('Koramangala-HSR', 'Evening')      293        83.6%         8.78         1.73        8           48
('Koramangala-HSR', 'Late night')       94        85.1%         8.94         1.43        8           14
('Koramangala-HSR', 'Morning')      172        88.4%         8.79         1.53        9           20
('Navi Mumbai', 'Afternoon')        158        80.4%         9.17         1.61        8           31
('Navi Mumbai', 'Evening')          238        82.8%         8.96         1.60        9           41
('Navi Mumbai', 'Late night')        71        85.9%         8.72         1.65        9           10
('Navi Mumbai', 'Morning')          122        84.4%         9.07         1.50        9           19
('South Mumbai', 'Afternoon')       174        94.8%         8.10         1.60        8            9
('South Mumbai', 'Evening')         260        91.9%         8.26         1.59        8           21
('South Mumbai', 'Late night')       56        91.1%         8.45         1.55        9            5
('South Mumbai', 'Morning')         125        88.8%         8.46         1.71        9           14
('Thane-Mulund', 'Afternoon')       111        82.9%         8.98         1.67        9           19
('Thane-Mulund', 'Evening')         177        85.3%         8.90         1.61        9           26
('Thane-Mulund', 'Late night')       49        10.2%        12.08         1.64       11           44
('Thane-Mulund', 'Morning')         110        80.0%         9.11         1.60        9           22
('Whitefield-Marathahalli', 'Afternoon')      174        79.3%         9.22         1.63        9           36
('Whitefield-Marathahalli', 'Evening')      247        81.0%         9.26         1.57       10           47
('Whitefield-Marathahalli', 'Late night')       74        81.1%         9.09         1.47        9           14
('Whitefield-Marathahalli', 'Morning')      151        23.8%        11.90         2.22       12          115
Qualifying cells: 23
Rank 1 : ('Andheri-Bandra West', 'Evening') Compliance: 9.2
Rank 2 : ('Whitefield-Marathahalli', 'Morning') Compliance: 23.8
Rank 3 : ('Koramangala-HSR', 'Afternoon') Compliance: 59.8

Late orders in the three bottleneck cells:
('Andheri-Bandra West', 'Evening') : 267
('Whitefield-Marathahalli', 'Morning') : 115
('Koramangala-HSR', 'Afternoon') : 86
Lowest non-qualifying cell: ('Thane-Mulund', 'Late night') Orders: 49

TASK 6: PYTHON BOTTLENECK RESULTS
('Andheri-Bandra West', 'Evening') | Orders: 294 | Compliance: 9.2 | Late orders: 267
('Whitefield-Marathahalli', 'Morning') | Orders: 151 | Compliance: 23.8 | Late orders: 115
('Koramangala-HSR', 'Afternoon') | Orders: 214 | Compliance: 59.8 | Late orders: 86

TASK 7: BOTTLENECK DIAGNOSIS

Cell: ('Andheri-Bandra West', 'Evening')
Mean pick time: 7.59
Mean ride time: 5.45
Pick excess: 3.73
Ride excess: 0.05
Main bottleneck stage: picking
Category analysis:
Dairy and Eggs | Orders: 46 | Compliance: 6.5 | Gap: 2.7
Fresh Produce | Orders: 71 | Compliance: 9.9 | Gap: -0.7
Home and Cleaning | Orders: 36 | Compliance: 13.9 | Gap: -4.7
Personal Care | Orders: 36 | Compliance: 11.1 | Gap: -1.9
Snacks and Beverages | Orders: 61 | Compliance: 6.6 | Gap: 2.6
Staples and Grains | Orders: 44 | Compliance: 9.1 | Gap: 0.1
Category-driven: No

Cell: ('Whitefield-Marathahalli', 'Morning')
Mean pick time: 3.58
Mean ride time: 8.32
Pick excess: -0.28
Ride excess: 2.92
Main bottleneck stage: riding
Category analysis:
Dairy and Eggs | Orders: 34 | Compliance: 20.6 | Gap: 3.3
Fresh Produce | Orders: 37 | Compliance: 29.7 | Gap: -5.9
Snacks and Beverages | Orders: 34 | Compliance: 20.6 | Gap: 3.3
Category-driven: No

Cell: ('Koramangala-HSR', 'Afternoon')
Mean pick time: 4.83
Mean ride time: 5.16
Pick excess: 0.97
Ride excess: -0.25
Main bottleneck stage: picking
Category analysis:
Dairy and Eggs | Orders: 32 | Compliance: 90.6 | Gap: -30.8
Fresh Produce | Orders: 71 | Compliance: 8.5 | Gap: 51.4
Category mean pick time: 7.52
Other orders mean pick time: 3.49
Home and Cleaning | Orders: 25 | Compliance: 76.0 | Gap: -16.2
Personal Care | Orders: 20 | Compliance: 95.0 | Gap: -35.2
Snacks and Beverages | Orders: 42 | Compliance: 88.1 | Gap: -28.3
Staples and Grains | Orders: 24 | Compliance: 75.0 | Gap: -15.2
Category-driven: Yes

TASK 8: CITY WEEKLY COMPLIANCE

City: Bengaluru
All orders
Weeks 1-2: 562 orders | 84.9 %
Weeks 7-8: 698 orders | 72.6 %
Compliance fall: 12.2 percentage points
Outside bottleneck cells
Weeks 1-2: 475 orders | 89.1 %
Weeks 7-8: 590 orders | 78.0 %
Compliance fall: 11.1 percentage points

City: Mumbai
All orders
Weeks 1-2: 574 orders | 80.8 %
Weeks 7-8: 639 orders | 66.7 %
Compliance fall: 14.2 percentage points
Outside bottleneck cells
Weeks 1-2: 512 orders | 87.7 %
Weeks 7-8: 547 orders | 77.5 %
Compliance fall: 10.2 percentage points

PART B COMPLETE
Python version: 3.13.5 (main, Jul 15 2026, 20:25:40) [GCC 14.2.0]
```


Python analysis was completed using the standard Python library and the generated dataset.

### Task 1: Day-part test

| Hour | Day part |
|---:|---|
| 6 | Morning |
| 10 | Morning |
| 11 | Afternoon |
| 15 | Afternoon |
| 16 | Evening |
| 20 | Evening |
| 21 | Late night |
| 23 | Late night |

Day-part mismatches: **0**

### Task 2: Lookup dictionaries

| Metric | Result |
|---|---:|
| Stores with orders | 16 |
| Stores without orders | 1 |
| Total orders | 4,947 |

Store without orders:

| Store ID | Store name | Cluster | City |
|---:|---|---|---|
| 17 | Thane East Pilot DS-17 | Thane-Mulund | Mumbai |

### Task 3: Overall statistics

Actual five-value tuple printed by `analysis.py`:

```python
(4947, 76.65251667677381, 9.262583383869012, 2.082680715296182, 9)
```

| Metric | Result |
|---|---:|
| Total orders | 4,947 |
| Compliance | 76.65% |
| Mean delivery time | 9.26 minutes |
| Population standard deviation | 2.08 minutes |
| Mode | 9 minutes |

Compliance flag mismatches: **0**

### Task 4: Segment analysis

#### By hour

| Hour | Orders | Compliance | Mean | Std Dev | Mode |
|---:|---:|---:|---:|---:|---:|
| 6 | 61 | 77.0% | 8.95 | 1.79 | 9 |
| 7 | 116 | 86.2% | 8.84 | 1.60 | 10 |
| 8 | 291 | 77.0% | 9.27 | 2.02 | 9 |
| 9 | 391 | 73.9% | 9.32 | 2.19 | 9 |
| 10 | 222 | 76.6% | 9.35 | 2.04 | 9 |
| 11 | 239 | 80.3% | 9.03 | 1.88 | 9 |
| 12 | 320 | 79.7% | 9.09 | 1.91 | 8 |
| 13 | 363 | 77.7% | 9.08 | 2.02 | 9 |
| 14 | 226 | 84.1% | 9.05 | 1.88 | 9 |
| 15 | 190 | 81.6% | 9.14 | 1.65 | 9 |
| 16 | 255 | 75.3% | 9.45 | 2.37 | 10 |
| 17 | 273 | 74.7% | 9.49 | 2.35 | 8 |
| 18 | 428 | 72.9% | 9.41 | 2.23 | 9 |
| 19 | 559 | 73.2% | 9.43 | 2.25 | 9 |
| 20 | 446 | 74.7% | 9.39 | 2.22 | 8 |
| 21 | 306 | 75.8% | 9.23 | 1.84 | 9 |
| 22 | 170 | 82.9% | 8.99 | 1.77 | 9 |
| 23 | 91 | 71.4% | 9.30 | 1.95 | 9 |

Lowest compliance hour overall: **23 — 71.4% (91 orders)**

Lowest compliance hour among hours with at least 100 orders: **18 — 72.9% (428 orders)**

Highest compliance hour: **7 — 86.2%**

#### By cluster

| Cluster | Orders | Compliance | Mean | Std Dev | Mode |
|---|---:|---:|---:|---:|---:|
| Andheri-Bandra West | 752 | 52.5% | 10.63 | 2.62 | 10 |
| Electronic City-Bannerghatta | 439 | 80.0% | 9.21 | 1.59 | 9 |
| Indiranagar-CBD | 686 | 89.9% | 8.46 | 1.64 | 9 |
| Koramangala-HSR | 773 | 78.3% | 9.13 | 2.01 | 8 |
| Navi Mumbai | 589 | 82.9% | 9.01 | 1.60 | 9 |
| South Mumbai | 615 | 92.0% | 8.27 | 1.62 | 8 |
| Thane-Mulund | 447 | 75.2% | 9.32 | 1.90 | 9 |
| Whitefield-Marathahalli | 646 | 67.2% | 9.85 | 2.08 | 9 |

#### By category

| Category | Orders | Compliance | Mean | Std Dev | Mode |
|---|---:|---:|---:|---:|---:|
| Dairy and Eggs | 923 | 77.4% | 9.24 | 2.03 | 9 |
| Fresh Produce | 1,158 | 73.1% | 9.41 | 2.21 | 9 |
| Home and Cleaning | 552 | 77.0% | 9.36 | 2.08 | 9 |
| Personal Care | 523 | 80.7% | 9.10 | 2.01 | 9 |
| Snacks and Beverages | 1,012 | 78.3% | 9.11 | 2.09 | 9 |
| Staples and Grains | 779 | 76.0% | 9.31 | 1.96 | 9 |

#### By day part

| Day part | Orders | Compliance | Mean | Std Dev | Mode |
|---|---:|---:|---:|---:|---:|
| Afternoon | 1,338 | 80.3% | 9.08 | 1.90 | 9 |
| Evening | 1,961 | 73.9% | 9.43 | 2.27 | 9 |
| Late night | 567 | 77.2% | 9.17 | 1.84 | 9 |
| Morning | 1,081 | 76.8% | 9.24 | 2.04 | 9 |

### Task 5: Cluster and day-part analysis

| Cluster | Day part | Orders | Compliance | Late orders | Mean delivery time (min) | Population standard deviation (min) | Mode (min) |
|---|---|---:|---:|---:|---:|---:|---:|
| Andheri-Bandra West | Afternoon | 205 | 82.0% | 37 | 9.12 | 1.68 | 10 |
| Andheri-Bandra West | Evening | 294 | 9.2% | 267 | 13.04 | 1.83 | 13 |
| Andheri-Bandra West | Late night | 87 | 79.3% | 18 | 9.14 | 1.72 | 9 |
| Andheri-Bandra West | Morning | 166 | 78.9% | 35 | 9.00 | 1.77 | 9 |
| Electronic City-Bannerghatta | Afternoon | 125 | 76.0% | 30 | 9.34 | 1.63 | 9 |
| Electronic City-Bannerghatta | Evening | 181 | 81.8% | 33 | 9.10 | 1.58 | 9 |
| Electronic City-Bannerghatta | Late night | 54 | 79.6% | 11 | 9.24 | 1.43 | 9 |
| Electronic City-Bannerghatta | Morning | 79 | 82.3% | 14 | 9.22 | 1.65 | 9 |
| Indiranagar-CBD | Afternoon | 177 | 91.0% | 16 | 8.55 | 1.62 | 9 |
| Indiranagar-CBD | Evening | 271 | 89.7% | 28 | 8.45 | 1.66 | 8 |
| Indiranagar-CBD | Late night | 82 | 84.1% | 13 | 8.61 | 1.77 | 8 |
| Indiranagar-CBD | Morning | 156 | 92.3% | 12 | 8.29 | 1.54 | 8 |
| Koramangala-HSR | Afternoon | 214 | 59.8% | 86 | 9.99 | 2.58 | 8 |
| Koramangala-HSR | Evening | 293 | 83.6% | 48 | 8.78 | 1.73 | 8 |
| Koramangala-HSR | Late night | 94 | 85.1% | 14 | 8.94 | 1.43 | 8 |
| Koramangala-HSR | Morning | 172 | 88.4% | 20 | 8.79 | 1.53 | 9 |
| Navi Mumbai | Afternoon | 158 | 80.4% | 31 | 9.17 | 1.61 | 8 |
| Navi Mumbai | Evening | 238 | 82.8% | 41 | 8.96 | 1.60 | 9 |
| Navi Mumbai | Late night | 71 | 85.9% | 10 | 8.72 | 1.65 | 9 |
| Navi Mumbai | Morning | 122 | 84.4% | 19 | 9.07 | 1.50 | 9 |
| South Mumbai | Afternoon | 174 | 94.8% | 9 | 8.10 | 1.60 | 8 |
| South Mumbai | Evening | 260 | 91.9% | 21 | 8.26 | 1.59 | 8 |
| South Mumbai | Late night | 56 | 91.1% | 5 | 8.45 | 1.55 | 9 |
| South Mumbai | Morning | 125 | 88.8% | 14 | 8.46 | 1.71 | 9 |
| Thane-Mulund | Afternoon | 111 | 82.9% | 19 | 8.98 | 1.67 | 9 |
| Thane-Mulund | Evening | 177 | 85.3% | 26 | 8.90 | 1.61 | 9 |
| Thane-Mulund | Late night | 49 | 10.2% | 44 | 12.08 | 1.64 | 11 |
| Thane-Mulund | Morning | 110 | 80.0% | 22 | 9.11 | 1.60 | 9 |
| Whitefield-Marathahalli | Afternoon | 174 | 79.3% | 36 | 9.22 | 1.63 | 9 |
| Whitefield-Marathahalli | Evening | 247 | 81.0% | 47 | 9.26 | 1.57 | 10 |
| Whitefield-Marathahalli | Late night | 74 | 81.1% | 14 | 9.09 | 1.47 | 9 |
| Whitefield-Marathahalli | Morning | 151 | 23.8% | 115 | 11.90 | 2.22 | 12 |

Qualifying cells with at least 100 orders: **23**

Three lowest-compliance qualifying cells:

1. Andheri-Bandra West — Evening: 9.2%
2. Whitefield-Marathahalli — Morning: 23.8%
3. Koramangala-HSR — Afternoon: 59.8%

Lowest non-qualifying cell: Thane-Mulund — Late night, with 49 orders and 10.2% compliance.

### Task 6: Python/SQL reconciliation

The following table compares the Python results from `analysis.py` with the SQL C5 results from `queries.sql`.

| Cell | Python orders | SQL orders | Python compliance | SQL compliance | Python late orders | SQL late orders | Match |
|---|---:|---:|---:|---:|---:|---:|---|
| Andheri-Bandra West — Evening | 294 | 294 | 9.2% | 9.2% | 267 | 267 | Yes |
| Whitefield-Marathahalli — Morning | 151 | 151 | 23.8% | 23.8% | 115 | 115 | Yes |
| Koramangala-HSR — Afternoon | 214 | 214 | 59.8% | 59.8% | 86 | 86 | Yes |

All three bottleneck cells match across Python and SQL for order counts, compliance percentages and late-order counts.

### Task 7: Bottleneck diagnosis

#### Andheri-Bandra West — Evening

| Metric | Value |
|---|---:|
| Mean pick time | 7.59 minutes |
| Mean ride time | 5.45 minutes |
| Pick excess | 3.73 minutes |
| Ride excess | 0.05 minutes |
| Main bottleneck | picking |
| Category-driven | No |

Category analysis:

| Category | Orders | Compliance | Gap |
|---|---:|---:|---:|
| Dairy and Eggs | 46 | 6.5% | 2.7 |
| Fresh Produce | 71 | 9.9% | -0.7 |
| Home and Cleaning | 36 | 13.9% | -4.7 |
| Personal Care | 36 | 11.1% | -1.9 |
| Snacks and Beverages | 61 | 6.6% | 2.6 |
| Staples and Grains | 44 | 9.1% | 0.1 |

#### Whitefield-Marathahalli — Morning

| Metric | Value |
|---|---:|
| Mean pick time | 3.58 minutes |
| Mean ride time | 8.32 minutes |
| Pick excess | -0.28 minutes |
| Ride excess | 2.92 minutes |
| Main bottleneck | riding |
| Category-driven | No |

Category analysis:

| Category | Orders | Compliance | Gap |
|---|---:|---:|---:|
| Dairy and Eggs | 34 | 20.6% | 3.3 |
| Fresh Produce | 37 | 29.7% | -5.9 |
| Snacks and Beverages | 34 | 20.6% | 3.3 |

#### Koramangala-HSR — Afternoon

| Metric | Value |
|---|---:|
| Mean pick time | 4.83 minutes |
| Mean ride time | 5.16 minutes |
| Pick excess | 0.97 minutes |
| Ride excess | -0.25 minutes |
| Main bottleneck | picking |
| Category-driven | Yes |

Category analysis:

| Category | Orders | Compliance | Gap |
|---|---:|---:|---:|
| Dairy and Eggs | 32 | 90.6% | -30.8 |
| Fresh Produce | 71 | 8.5% | 51.4 |
| Home and Cleaning | 25 | 76.0% | -16.2 |
| Personal Care | 20 | 95.0% | -35.2 |
| Snacks and Beverages | 42 | 88.1% | -28.3 |
| Staples and Grains | 24 | 75.0% | -15.2 |

Fresh Produce mean pick time: **7.52 minutes**

Other orders mean pick time: **3.49 minutes**

Fresh Produce is the category-driven issue in this cell.

### Task 8: City weekly compliance

#### Bengaluru

| Period | Orders | Compliance |
|---|---:|---:|
| Weeks 1–2, all orders | 562 | 84.9% |
| Weeks 7–8, all orders | 698 | 72.6% |
| Weeks 1–2, outside bottlenecks | 475 | 89.1% |
| Weeks 7–8, outside bottlenecks | 590 | 78.0% |

- All-orders compliance fall: **12.2 percentage points**
- Compliance fall outside bottleneck cells: **11.1 percentage points**

#### Mumbai

| Period | Orders | Compliance |
|---|---:|---:|
| Weeks 1–2, all orders | 574 | 80.8% |
| Weeks 7–8, all orders | 639 | 66.7% |
| Weeks 1–2, outside bottlenecks | 512 | 87.7% |
| Weeks 7–8, outside bottlenecks | 547 | 77.5% |

- All-orders compliance fall: **14.2 percentage points**
- Compliance fall outside bottleneck cells: **10.2 percentage points**

---

## Part C

### C1 — Compliance by city

| City | Orders | Compliance % | Average delivery minutes |
|---|---:|---:|---:|
| Bengaluru | 2,544 | 78.9% | 9.15 |
| Mumbai | 2,403 | 74.3% | 9.39 |

Mumbai has lower compliance and a higher average delivery time than Bengaluru.

### C2 — Compliance by hour

| Hour | Orders | Compliance % | Average delivery minutes |
|---:|---:|---:|---:|
| 6 | 61 | 77.0% | 8.95 |
| 7 | 116 | 86.2% | 8.84 |
| 8 | 291 | 77.0% | 9.27 |
| 9 | 391 | 73.9% | 9.32 |
| 10 | 222 | 76.6% | 9.35 |
| 11 | 239 | 80.3% | 9.03 |
| 12 | 320 | 79.7% | 9.09 |
| 13 | 363 | 77.7% | 9.08 |
| 14 | 226 | 84.1% | 9.05 |
| 15 | 190 | 81.6% | 9.14 |
| 16 | 255 | 75.3% | 9.45 |
| 17 | 273 | 74.7% | 9.49 |
| 18 | 428 | 72.9% | 9.41 |
| 19 | 559 | 73.2% | 9.43 |
| 20 | 446 | 74.7% | 9.39 |
| 21 | 306 | 75.8% | 9.23 |
| 22 | 170 | 82.9% | 8.99 |
| 23 | 91 | 71.4% | 9.30 |

Hour 23 has the lowest compliance at 71.4%, but has only 91 orders. Among hours with at least 100 orders, hour 18 has the lowest compliance at 72.9%.

### C3 — Compliance by cluster

| Cluster | City | Orders | Compliance % | Average delivery minutes |
|---|---|---:|---:|---:|
| Andheri-Bandra West | Mumbai | 752 | 52.5% | 10.63 |
| Whitefield-Marathahalli | Bengaluru | 646 | 67.2% | 9.85 |
| Thane-Mulund | Mumbai | 447 | 75.2% | 9.32 |
| Koramangala-HSR | Bengaluru | 773 | 78.3% | 9.13 |
| Electronic City-Bannerghatta | Bengaluru | 439 | 80.0% | 9.21 |
| Navi Mumbai | Mumbai | 589 | 82.9% | 9.01 |
| Indiranagar-CBD | Bengaluru | 686 | 89.9% | 8.46 |
| South Mumbai | Mumbai | 615 | 92.0% | 8.27 |

Andheri-Bandra West has the lowest cluster compliance, followed by Whitefield-Marathahalli.

### C4 — Compliance by category

| Category | Orders | Compliance % | Average delivery minutes |
|---|---:|---:|---:|
| Fresh Produce | 1,158 | 73.1% | 9.41 |
| Staples and Grains | 779 | 76.0% | 9.31 |
| Home and Cleaning | 552 | 77.0% | 9.36 |
| Dairy and Eggs | 923 | 77.4% | 9.24 |
| Snacks and Beverages | 1,012 | 78.3% | 9.11 |
| Personal Care | 523 | 80.7% | 9.10 |

Fresh Produce has the lowest overall category compliance.

### C5 — Three bottleneck patterns

| Cluster | Day part | Orders | Compliance % | Rank |
|---|---|---:|---:|---:|
| Andheri-Bandra West | Evening | 294 | 9.2% | 1 |
| Whitefield-Marathahalli | Morning | 151 | 23.8% | 2 |
| Koramangala-HSR | Afternoon | 214 | 59.8% | 3 |

### C6 — Worst cluster in each city

| City | Cluster | Orders | Compliance % |
|---|---|---:|---:|
| Bengaluru | Whitefield-Marathahalli | 646 | 67.2% |
| Mumbai | Andheri-Bandra West | 752 | 52.5% |

### C7 — Stores far below network compliance

| Store ID | Store name | Orders | Compliance % |
|---:|---|---:|---:|
| 1 | Andheri West DS-1 | 339 | 52.2% |
| 2 | Bandra West DS-2 | 413 | 52.8% |

Both stores have compliance more than 20 percentage points below the overall network compliance.

### C8 — Weekly compliance by city

| City | Week | Orders | Compliance % |
|---|---:|---:|---:|
| Bengaluru | 1 | 273 | 85.0% |
| Bengaluru | 2 | 289 | 84.8% |
| Bengaluru | 3 | 296 | 83.1% |
| Bengaluru | 4 | 302 | 78.5% |
| Bengaluru | 5 | 339 | 80.2% |
| Bengaluru | 6 | 347 | 77.2% |
| Bengaluru | 7 | 343 | 72.6% |
| Bengaluru | 8 | 355 | 72.7% |
| Mumbai | 1 | 287 | 83.6% |
| Mumbai | 2 | 287 | 78.0% |
| Mumbai | 3 | 297 | 75.8% |
| Mumbai | 4 | 308 | 75.6% |
| Mumbai | 5 | 288 | 74.7% |
| Mumbai | 6 | 297 | 74.7% |
| Mumbai | 7 | 317 | 62.8% |
| Mumbai | 8 | 322 | 70.5% |

Both cities show a decline in compliance over the eight weeks. Mumbai experiences a particularly sharp decline in week 7.

### C9 — Where the late orders come from

| Cluster | Day part | Late orders | Late order value (INR) |
|---|---|---:|---:|
| Andheri-Bandra West | Evening | 267 | 100,062 |
| Whitefield-Marathahalli | Morning | 115 | 39,178 |
| Koramangala-HSR | Afternoon | 86 | 28,377 |

### C9b — Total late orders

| Metric | Value |
|---|---:|
| Total late orders | 1,155 |

### C10 — Index analysis

#### C10(a): Distinct counts and selectivity

| Column | Distinct count | Selectivity |
|---|---:|---:|
| order_id | 4,947 | 1.0000 |
| store_id | 16 | 0.0032 |
| category_id | 6 | 0.0012 |
| order_hour | 18 | 0.0036 |
| day_part | 4 | 0.0008 |

`day_part` has the lowest selectivity among the listed non-primary-key columns, at 0.0008.

A low-selectivity column is generally a poor standalone index because many records share the same value, so the index may not reduce the number of rows that must be examined.

`store_id` and `order_hour` also have low individual selectivity. The composite index is justified by their combined use in filtering rather than by either column alone.

#### C10(b): Composite index

Index name: `idx_orders_store_hour`

| Key name | Sequence in index | Column name | Cardinality |
|---|---:|---|---:|
| idx_orders_store_hour | 1 | store_id | 16 |
| idx_orders_store_hour | 2 | order_hour | 287 |

The composite index uses `store_id` as its first column and `order_hour` as its second column.

#### C10(c): Index usage

| Query filter | Can the composite index serve the filter? | Explanation |
|---|---|---|
| `store_id = 5` | Yes, eligible | `store_id` is the leftmost column. The optimizer may still choose a full table scan based on estimated cost. |
| `store_id = 5 AND order_hour = 19` | Yes | Both columns are used in the same order as the composite index. |
| `order_hour = 19` | Not efficiently | The query filters only on the second column, so it cannot efficiently use the leftmost-prefix structure. |

The EXPLAIN output showed a full table scan for `store_id = 5`, while the combined filter used `idx_orders_store_hour`. The `order_hour = 19` filter also used a full table scan.

---

## D1 — Diagnosis

### 1. Bottleneck pattern table

| Rank | Cluster | City | Day part | Orders | Compliance % | Late orders | Share of all late orders (%) | Slow stage | Category-driven |
|---:|---|---|---|---:|---:|---:|---:|---|---|
| 1 | Andheri-Bandra West | Mumbai | Evening | 294 | 9.2% | 267 | 23.1% | picking | No |
| 2 | Whitefield-Marathahalli | Bengaluru | Morning | 151 | 23.8% | 115 | 10.0% | riding | No |
| 3 | Koramangala-HSR | Bengaluru | Afternoon | 214 | 59.8% | 86 | 7.4% | picking | Yes |

The three patterns contain 659 orders, which is 13.3% of all orders. Together, they account for 468 late orders, or 40.5% of all late orders.

### 2. Hypothesis tests

#### H1 — In each of the three bottleneck patterns the delay comes from one stage only.

**Hypothesis:** In each of the three bottleneck patterns, the delay comes from one stage only.

**Test:** Part B Task 7 — stage excess analysis.

**Numbers:**

| Bottleneck pattern | Pick excess | Ride excess | Verdict |
|---|---:|---:|---|
| Andheri-Bandra West Evening | 3.73 min | 0.05 min | Confirmed |
| Whitefield-Marathahalli Morning | -0.28 min | 2.92 min | Confirmed |
| Koramangala-HSR Afternoon | 0.97 min | -0.25 min | Confirmed |

**Verdict:** Confirmed for all three patterns.

**Interpretation:** Each bottleneck has one main slow stage: picking in Andheri and Koramangala, and riding in Whitefield.

#### H2 — Fresh Produce orders are slow in every cluster, not in one place only.

**Hypothesis:** Fresh Produce orders are slow in every cluster, not in one place only.

**Test:** D1-H2 — comparison of Fresh Produce and all other categories outside Koramangala-HSR Afternoon.

**Numbers:**

| Category group | Orders | Compliance % |
|---|---:|---:|
| All other categories | 3,646 | 77.4% |
| Fresh Produce | 1,087 | 77.4% |

Compliance difference: **0.0 percentage points**

**Verdict:** Rejected.

**Interpretation:** Fresh Produce does not have a general network-wide compliance problem. Its major issue is concentrated in Koramangala-HSR Afternoon.

#### H3 — The three bottleneck patterns explain the fall in compliance between weeks 1–2 and weeks 7–8 in both cities.

**Hypothesis:** The three bottleneck patterns explain the fall in compliance between weeks 1–2 and weeks 7–8 in both cities.

**Test:** Part B Task 8 — city weekly compliance comparison.

**Numbers:**

| City | All-orders fall | Fall outside bottlenecks | Difference |
|---|---:|---:|---:|
| Bengaluru | 12.2 pp | 11.1 pp | 1.1 pp |
| Mumbai | 14.2 pp | 10.2 pp | 4.0 pp |

**Verdict:** Rejected for both cities.

**Interpretation:** Removing the three bottleneck patterns reduces the observed decline by 1.1 percentage points in Bengaluru and 4.0 percentage points in Mumbai. However, compliance still falls by 11.1 and 10.2 percentage points respectively. Therefore, a broader decline remains that the three targeted fixes alone will not address.

### 3. Diagnosis summary

The analysis identifies three major delivery bottlenecks. Andheri-Bandra West Evening has the lowest compliance at 9.2%, mainly due to picking delays. Whitefield-Marathahalli Morning has 23.8% compliance, with riding delays as the main issue. Koramangala-HSR Afternoon has 59.8% compliance, mainly due to picking delays in Fresh Produce orders. Fresh Produce has a mean picking time of 7.52 minutes in this cell compared with 3.49 minutes for other orders.

Together, these three patterns represent 13.3% of all orders but contribute 40.5% of all late orders. The findings also show that compliance is declining outside these patterns, so wider operational monitoring and improvements are necessary.

---

## D2 — Dashboard specification

# Regional Ops Review

The dashboard contains exactly four sheets.

### Sheet 1: Weekly compliance by city

**Chart type:** Line chart

**Data source:** C8

**Fields and roles:**

| Field | Role |
|---|---|
| order_week | Dimension |
| city | Dimension |
| orders | Measure |
| compliance_pct | Measure |

**Chart configuration:**
- Horizontal axis: `order_week`
- Vertical axis: `compliance_pct`
- Colour: `city`
- One line per city.

**Values displayed:**

| City | Week | Orders | Compliance % |
|---|---:|---:|---:|
| Bengaluru | 1 | 273 | 85.0% |
| Bengaluru | 2 | 289 | 84.8% |
| Bengaluru | 3 | 296 | 83.1% |
| Bengaluru | 4 | 302 | 78.5% |
| Bengaluru | 5 | 339 | 80.2% |
| Bengaluru | 6 | 347 | 77.2% |
| Bengaluru | 7 | 343 | 72.6% |
| Bengaluru | 8 | 355 | 72.7% |
| Mumbai | 1 | 287 | 83.6% |
| Mumbai | 2 | 287 | 78.0% |
| Mumbai | 3 | 297 | 75.8% |
| Mumbai | 4 | 308 | 75.6% |
| Mumbai | 5 | 288 | 74.7% |
| Mumbai | 6 | 297 | 74.7% |
| Mumbai | 7 | 317 | 62.8% |
| Mumbai | 8 | 322 | 70.5% |

**Conclusion:** Compliance is declining in both cities, with Mumbai showing a particularly sharp drop in week 7.

### Sheet 2: Compliance by hour

**Chart type:** Bar chart

**Data source:** C2

**Fields and roles:**

| Field | Role |
|---|---|
| order_hour | Dimension |
| orders | Measure |
| compliance_pct | Measure |

**Chart configuration:**
- Horizontal axis: `order_hour`
- Vertical axis: `compliance_pct`
- Bar height: compliance percentage.
- Order count can be displayed as a data label.

**Values displayed:**

| Hour | Orders | Compliance % |
|---:|---:|---:|
| 6 | 61 | 77.0% |
| 7 | 116 | 86.2% |
| 8 | 291 | 77.0% |
| 9 | 391 | 73.9% |
| 10 | 222 | 76.6% |
| 11 | 239 | 80.3% |
| 12 | 320 | 79.7% |
| 13 | 363 | 77.7% |
| 14 | 226 | 84.1% |
| 15 | 190 | 81.6% |
| 16 | 255 | 75.3% |
| 17 | 273 | 74.7% |
| 18 | 428 | 72.9% |
| 19 | 559 | 73.2% |
| 20 | 446 | 74.7% |
| 21 | 306 | 75.8% |
| 22 | 170 | 82.9% |
| 23 | 91 | 71.4% |

**Conclusion:** Hour 23 has the lowest compliance, but hour 18 is the weakest among hours with at least 100 orders.

### Sheet 3: Cluster by day-part heat map

**Chart type:** Heat map

**Data source:** Part B Task 5

**Fields and roles:**

| Field | Role |
|---|---|
| Cluster name | Dimension |
| Day part | Dimension |
| Compliance | Measure |
| Orders | Measure |

**Chart configuration:**
- Rows: Cluster name.
- Columns: Day part.
- Colour intensity: Compliance percentage.
- Cell label: Order count.
- Mark every cell with fewer than 100 orders.

**Values displayed:**

| Cluster | Afternoon | Evening | Late night | Morning |
|---|---|---|---|---|
| Andheri-Bandra West | 82.0% (205) | **9.2% (294)** | 79.3% (87) * | 78.9% (166) |
| Electronic City-Bannerghatta | 76.0% (125) | 81.8% (181) | 79.6% (54) * | 82.3% (79) * |
| Indiranagar-CBD | 91.0% (177) | 89.7% (271) | 84.1% (82) * | 92.3% (156) |
| Koramangala-HSR | **59.8% (214)** | 83.6% (293) | 85.1% (94) * | 88.4% (172) |
| Navi Mumbai | 80.4% (158) | 82.8% (238) | 85.9% (71) * | 84.4% (122) |
| South Mumbai | 94.8% (174) | 91.9% (260) | 91.1% (56) * | 88.8% (125) |
| Thane-Mulund | 82.9% (111) | 85.3% (177) | 10.2% (49) * | 80.0% (110) |
| Whitefield-Marathahalli | 79.3% (174) | 81.0% (247) | 81.1% (74) * | **23.8% (151)** |

*An asterisk indicates fewer than 100 orders. Bold values identify the three qualifying bottleneck patterns.*

**Conclusion:** The three main bottlenecks are Andheri-Bandra West Evening, Whitefield-Marathahalli Morning and Koramangala-HSR Afternoon. Thane-Mulund Late night also has low compliance but does not meet the 100-order threshold.

### Sheet 4: Where the late orders come from

**Chart type:** Pie chart

**Data source:** C9 and C9b

**Fields and roles:**

| Field | Role |
|---|---|
| Pattern | Dimension |
| Late orders | Measure |
| Share of all late orders | Measure |

**Chart configuration:**
- Segments: Three bottleneck patterns and all other cells.
- Segment size: Late-order count.
- Segment label: Percentage share of all late orders.

**Values displayed:**

| Pattern | Late orders | Share |
|---|---:|---:|
| Andheri-Bandra West Evening | 267 | 23.1% |
| Whitefield-Marathahalli Morning | 115 | 10.0% |
| Koramangala-HSR Afternoon | 86 | 7.4% |
| All other cells | 687 | 59.5% |
| **Total** | **1,155** | **100.0%** |

**Conclusion:** The three bottleneck patterns contribute 40.5% of all late orders, while the remaining cells contribute 59.5%.

---

## D3 — Prioritised fixes

### Baseline compliance

The three bottleneck patterns contain:

- Total orders: 659
- Late orders: 468

Outside the three bottleneck patterns:

- Total orders: 4,947 − 659 = 4,288
- Late orders: 1,155 − 468 = 687
- Compliant orders: 4,288 − 687 = 3,601

Therefore:

**B = (3,601 ÷ 4,288) × 100 = 83.9552% ≈ 84.0%**

The target for each fix is to bring its cell's compliance up to 84.0%.

### Prioritised fixes table

| Priority | Target cell | Evidence | Concrete action | Target and expected gain | Effort | Side-effect / risk | Verification |
|---:|---|---|---|---|---|---|---|
| 1 | Andheri-Bandra West — Evening | Picking excess is 3.73 minutes and riding excess is 0.05 minutes. Not category-driven. | Increase evening picker capacity and introduce dedicated picking zones during peak demand. | Target: 84.0%. Gain: 294 × (84.0 − 9.2) ÷ 100 = **220 orders**. | Medium — requires staffing and store-operation adjustments. | Additional staffing may increase operating costs and create congestion inside the store. | Re-run Part B Task 7 and C5; monitor picking excess, compliance and late orders. |
| 2 | Whitefield-Marathahalli — Morning | Riding excess is 2.92 minutes and picking excess is -0.28 minutes. Not category-driven. | Increase morning rider availability and review delivery routes and delivery radius. | Target: 84.0%. Gain: 151 × (84.0 − 23.8) ÷ 100 = **91 orders**. | Medium — requires rider allocation and route planning changes. | Additional riders may be underutilised when morning demand falls. | Re-run Part B Task 7 and C5; monitor riding excess, compliance and late orders. |
| 3 | Koramangala-HSR — Afternoon | Picking excess is 0.97 minutes. Fresh Produce compliance is 8.5%, with mean picking time of 7.52 minutes compared with 3.49 minutes for other orders. Category-driven. | Create a dedicated Fresh Produce picking area, pre-sort frequently ordered produce and allocate a picker during afternoon demand. | Target: 84.0%. Gain: 214 × (84.0 − 59.8) ÷ 100 = **52 orders**. | Medium — requires changes to picking arrangements and category handling. | Pre-sorting may increase produce waste or delay the picking of other categories. | Re-run Part B Task 7 and C5; monitor Fresh Produce picking time, cell compliance and late orders. |

### Expected impact

| Priority | Expected late orders recovered |
|---:|---:|
| 1 | 220 |
| 2 | 91 |
| 3 | 52 |
| **Total** | **363** |

The three fixes have an estimated combined potential to recover **363 late orders over the eight-week period**, if each bottleneck reaches the outside-pattern baseline compliance of 84.0%.

These are estimates based on the observed data, not guaranteed improvements.
