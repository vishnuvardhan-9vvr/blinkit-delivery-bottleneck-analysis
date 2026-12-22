from generate_data import build_dataset

data = build_dataset()

orders = data['orders']
stores = data['dark_stores']
clusters = data['clusters']
categories = data['categories']


# ============================================================
# TASK 1: DAY PART FUNCTION
# ============================================================

def day_part(hour):
    if 6 <= hour <= 10:
        return "Morning"
    elif 11 <= hour <= 15:
        return "Afternoon"
    elif 16 <= hour <= 20:
        return "Evening"
    elif 21 <= hour <= 23:
        return "Late night"


print("\nTASK 1: DAY PART TEST")

test_hours = [6, 10, 11, 15, 16, 20, 21, 23]

for hour in test_hours:
    print(hour, ":", day_part(hour))

mismatch_count = 0

for order in orders:
    if order['day_part'] != day_part(order['order_hour']):
        mismatch_count += 1

print("Day part mismatches:", mismatch_count)


# ============================================================
# TASK 2: LOOKUP DICTIONARIES AND SET
# ============================================================

print("\nTASK 2: LOOKUP DICTIONARIES")

cluster_lookup = {}

for cluster in clusters:
    cluster_lookup[cluster['cluster_id']] = (
        cluster['cluster_name'],
        cluster['city']
    )

store_lookup = {}

for store in stores:
    cluster_name, city = cluster_lookup[store['cluster_id']]

    store_lookup[store['store_id']] = (
        store['store_name'],
        cluster_name,
        city
    )

category_lookup = {}

for category in categories:
    category_lookup[category['category_id']] = (
        category['category_name']
    )

stores_with_orders = set()

for order in orders:
    stores_with_orders.add(order['store_id'])

print("Stores with orders:", len(stores_with_orders))
print("Stores without orders:")

for store_id in store_lookup:
    if store_id not in stores_with_orders:
        print(store_id, store_lookup[store_id])

print("Total orders:", len(orders))


# ============================================================
# TASK 3: REUSABLE SEGMENT STATISTICS FUNCTION
# ============================================================

def segment_stats(rows):

    n = len(rows)

    if n == 0:
        return (0, 0, 0, 0, 0)

    times = [row['delivery_minutes'] for row in rows]

    on_time = 0

    for row in rows:
        if row['delivery_minutes'] <= 10:
            on_time += 1

    compliance_pct = (on_time / n) * 100

    mean_delivery = sum(times) / n

    variance = sum(
        (time - mean_delivery) ** 2 for time in times
    ) / n

    std_dev = variance ** 0.5

    frequency = {}

    for time in times:
        if time not in frequency:
            frequency[time] = 0

        frequency[time] += 1

    mode = min(
        frequency,
        key=lambda time: (-frequency[time], time)
    )

    return (
        n,
        compliance_pct,
        mean_delivery,
        std_dev,
        mode
    )


print("\nTASK 3: OVERALL STATISTICS")

overall_stats = segment_stats(orders)

print("Statistics:", overall_stats)

flag_mismatches = 0

for order in orders:
    calculated_flag = (
        1 if order['delivery_minutes'] <= 10 else 0
    )

    if calculated_flag != order['within_10_min']:
        flag_mismatches += 1

print("Compliance flag mismatches:", flag_mismatches)


# ============================================================
# TASK 4: GROUPING BY HOUR, CLUSTER, CATEGORY AND DAY PART
# ============================================================

print("\nTASK 4: SEGMENT ANALYSIS")


def print_segment_table(title, grouped):

    print("\n", title)
    print("{:<25} {:>8} {:>12} {:>12} {:>12} {:>8}".format(
        "Segment", "Orders", "Compliance", "Mean", "Std Dev", "Mode"
    ))

    for segment, rows in sorted(grouped.items()):

        n, compliance, mean, sd, mode = segment_stats(rows)

        print("{:<25} {:>8} {:>11.1f}% {:>12.2f} {:>12.2f} {:>8}".format(
            str(segment), n, compliance, mean, sd, mode
        ))


hour_groups = {}

cluster_groups = {}

category_groups = {}

daypart_groups = {}

for order in orders:

    hour = order['order_hour']

    cluster_name = store_lookup[order['store_id']][1]

    category_name = category_lookup[order['category_id']]

    part = order['day_part']

    hour_groups.setdefault(hour, []).append(order)

    cluster_groups.setdefault(cluster_name, []).append(order)

    category_groups.setdefault(category_name, []).append(order)

    daypart_groups.setdefault(part, []).append(order)


print_segment_table("BY HOUR", hour_groups)

print_segment_table("BY CLUSTER", cluster_groups)

print_segment_table("BY CATEGORY", category_groups)

print_segment_table("BY DAY PART", daypart_groups)


valid_hours = {}

for hour, rows in hour_groups.items():

    if len(rows) >= 100:
        valid_hours[hour] = segment_stats(rows)[1]

lowest_hour = min(valid_hours, key=valid_hours.get)

highest_hour = max(valid_hours, key=valid_hours.get)

print("Lowest compliance hour:", lowest_hour, valid_hours[lowest_hour])

print("Highest compliance hour:", highest_hour, valid_hours[highest_hour])


# ============================================================
# TASK 5: CLUSTER AND DAY PART COMBINATION
# ============================================================

print("\nTASK 5: CLUSTER AND DAY PART ANALYSIS")

cell_groups = {}

for order in orders:

    cluster_name = store_lookup[order['store_id']][1]

    part = order['day_part']

    key = (cluster_name, part)

    cell_groups.setdefault(key, []).append(order)


print("{:<30} {:>8} {:>12} {:>12} {:>12} {:>8} {:>12}".format(
    "Cluster and Day Part", "Orders", "Compliance", "Mean", "Std Dev", "Mode", "Late Orders"
))

for key, rows in sorted(cell_groups.items()):

    n, compliance, mean, sd, mode = segment_stats(rows)

    late_count = n - sum(
        1 for row in rows if row['delivery_minutes'] <= 10
    )

    print("{:<30} {:>8} {:>11.1f}% {:>12.2f} {:>12.2f} {:>8} {:>12}".format(
        str(key), n, compliance, mean, sd, mode, late_count
    ))


qualifying_cells = {}

for key, rows in cell_groups.items():

    if len(rows) >= 100:
        qualifying_cells[key] = segment_stats(rows)[1]


print("Qualifying cells:", len(qualifying_cells))

remaining = qualifying_cells.copy()

top_three = []

for rank in range(1, 4):

    lowest = min(remaining, key=remaining.get)

    top_three.append(lowest)

    print(
        "Rank", rank,
        ":", lowest,
        "Compliance:", round(remaining[lowest], 1)
    )

    del remaining[lowest]


print("\nLate orders in the three bottleneck cells:")

for key in top_three:

    rows = cell_groups[key]

    late_count = sum(
        1 for row in rows if row['delivery_minutes'] > 10
    )

    print(key, ":", late_count)


non_qualifying = {}

for key, rows in cell_groups.items():

    if len(rows) < 100:
        non_qualifying[key] = segment_stats(rows)[1]


lowest_non_qualifying = min(
    non_qualifying,
    key=non_qualifying.get
)

print(
    "Lowest non-qualifying cell:",
    lowest_non_qualifying,
    "Orders:",
    len(cell_groups[lowest_non_qualifying])
)


# ============================================================
# TASK 6: PYTHON RESULTS FOR SQL CROSS-CHECK
# ============================================================

print("\nTASK 6: PYTHON BOTTLENECK RESULTS")

for key in top_three:

    rows = cell_groups[key]

    n, compliance, mean, sd, mode = segment_stats(rows)

    late_count = sum(
        1 for row in rows if row['delivery_minutes'] > 10
    )

    print(
        key,
        "| Orders:", n,
        "| Compliance:", round(compliance, 1),
        "| Late orders:", late_count
    )


# ============================================================
# TASK 7: BOTTLENECK DIAGNOSIS
# ============================================================

print("\nTASK 7: BOTTLENECK DIAGNOSIS")

overall_pick_mean = sum(
    row['pick_minutes'] for row in orders
) / len(orders)

overall_ride_mean = sum(
    row['ride_minutes'] for row in orders
) / len(orders)

for key in top_three:

    rows = cell_groups[key]

    cell_pick_mean = sum(
        row['pick_minutes'] for row in rows
    ) / len(rows)

    cell_ride_mean = sum(
        row['ride_minutes'] for row in rows
    ) / len(rows)

    pick_excess = cell_pick_mean - overall_pick_mean

    ride_excess = cell_ride_mean - overall_ride_mean

    print("\nCell:", key)

    print("Mean pick time:", round(cell_pick_mean, 2))

    print("Mean ride time:", round(cell_ride_mean, 2))

    print("Pick excess:", round(pick_excess, 2))

    print("Ride excess:", round(ride_excess, 2))

    if pick_excess >= 0.5 and pick_excess > ride_excess:
        stage = "picking"

    elif ride_excess >= 0.5 and ride_excess > pick_excess:
        stage = "riding"

    else:
        stage = "neither"

    print("Main bottleneck stage:", stage)

    category_groups_in_cell = {}

    for row in rows:

        category_name = category_lookup[row['category_id']]

        category_groups_in_cell.setdefault(
            category_name, []
        ).append(row)

    category_driven = False

    print("Category analysis:")

    cell_compliance = segment_stats(rows)[1]

    for category_name, category_rows in sorted(
        category_groups_in_cell.items()
    ):

        if len(category_rows) >= 20:

            category_compliance = segment_stats(
                category_rows
            )[1]

            gap = cell_compliance - category_compliance

            print(
                category_name,
                "| Orders:", len(category_rows),
                "| Compliance:", round(category_compliance, 1),
                "| Gap:", round(gap, 1)
            )

            if gap >= 20:
                category_driven = True

                category_pick = sum(
                    row['pick_minutes'] for row in category_rows
                ) / len(category_rows)

                other_rows = [
                    row for row in rows
                    if category_lookup[row['category_id']] != category_name
                ]

                if other_rows:

                    other_pick = sum(
                        row['pick_minutes'] for row in other_rows
                    ) / len(other_rows)

                    print(
                        "Category mean pick time:",
                        round(category_pick, 2)
                    )

                    print(
                        "Other orders mean pick time:",
                        round(other_pick, 2)
                    )

    print("Category-driven:", "Yes" if category_driven else "No")


# ============================================================
# TASK 8: CITY WEEKLY COMPLIANCE COMPARISON
# ============================================================

print("\nTASK 8: CITY WEEKLY COMPLIANCE")

city_lookup = {}

for cluster in clusters:

    city_lookup[cluster['cluster_id']] = cluster['city']


def city_week_stats(city, weeks, excluded_cells=False):

    selected = []

    for row in orders:

        store = next(
            s for s in stores if s['store_id'] == row['store_id']
        )

        row_city = city_lookup[store['cluster_id']]

        cluster_name = cluster_lookup[store['cluster_id']][0]

        cell = (cluster_name, row['day_part'])

        if row_city == city and row['order_week'] in weeks:

            if excluded_cells and cell in top_three:
                continue

            selected.append(row)

    if not selected:
        return (0, 0)

    stats = segment_stats(selected)

    return (stats[0], stats[1])


cities = sorted(set(city_lookup.values()))

for city in cities:

    print("\nCity:", city)

    for excluded in [False, True]:

        label = (
            "Outside bottleneck cells"
            if excluded else "All orders"
        )

        week_1_2 = city_week_stats(
            city, [1, 2], excluded
        )

        week_7_8 = city_week_stats(
            city, [7, 8], excluded
        )

        compliance_fall = week_1_2[1] - week_7_8[1]

        print(label)

        print(
            "Weeks 1-2:",
            week_1_2[0],
            "orders |",
            round(week_1_2[1], 1),
            "%"
        )

        print(
            "Weeks 7-8:",
            week_7_8[0],
            "orders |",
            round(week_7_8[1], 1),
            "%"
        )

        print(
            "Compliance fall:",
            round(compliance_fall, 1),
            "percentage points"
        )


print("\nPART B COMPLETE")




import sys
print("Python version:", sys.version)
