from models import User
from collections import Counter
from datetime import datetime, timezone


BLOOD_GROUPS = [
    "A+", "A-", "B+", "B-",
    "AB+", "AB-", "O+", "O-",
    "Unknown"
]


def generate_analytics(BloodRequest):

    # Retrieve registered users

    donors = User.query.filter_by(
        role="donor"
    ).all()

    recipients = User.query.filter_by(
        role="recipient"
    ).all()

    requests_list = BloodRequest.query.all()

    # Basic statistics

    total_donors = len(donors)

    total_recipients = len(recipients)

    total_users = total_donors + total_recipients

    total_requests = len(requests_list)

    available_donors = sum(
        1 for donor in donors
        if donor.available
    )

    unavailable_donors = (
        total_donors - available_donors
    )

    availability_rate = round(
        available_donors / total_donors * 100,
        1
    ) if total_donors else 0

    # Blood group distribution

    blood_counts = Counter(
        donor.blood_group
        for donor in donors
    )

    blood_group_values = [
        blood_counts.get(group, 0)
        for group in BLOOD_GROUPS
    ]

    # Request status distribution

    status_counts = Counter(
        item.status
        for item in requests_list
    )

    pending_requests = status_counts.get(
        "Pending", 0
    )

    completed_requests = status_counts.get(
        "Completed", 0
    )

    cancelled_requests = status_counts.get(
        "Cancelled", 0
    )

    completion_rate = round(
        completed_requests / total_requests * 100,
        1
    ) if total_requests else 0

    # City-wise donor distribution

    city_counts = Counter(
        " ".join(
            (donor.city or "Unknown").strip().split()
        ).title() or "Unknown"
        for donor in donors
    )

    top_cities = city_counts.most_common(10)

    city_labels = [
        city for city, count in top_cities
    ]

    city_values = [
        count for city, count in top_cities
    ]

    # Request urgency distribution

    urgency_counts = Counter(
        item.urgency
        for item in requests_list
    )

    # Requested blood units by blood group

    requested_units = Counter()

    for item in requests_list:

        requested_units[item.blood_group] += item.units

    # Monthly trends for the last six months

    current_date = datetime.now(timezone.utc)

    month_keys = []

    month_labels = []

    for offset in range(5, -1, -1):

        month_index = (
            current_date.year * 12
            + current_date.month - 1
            - offset
        )

        year, month_zero = divmod(
            month_index, 12
        )

        month = month_zero + 1

        month_keys.append(
            f"{year}-{month:02d}"
        )

        month_labels.append(
            datetime(year, month, 1).strftime(
                "%b %Y"
            )
        )

    monthly_counts = Counter(
        item.created_at.strftime("%Y-%m")
        for item in requests_list
        if item.created_at
    )

    monthly_values = [
        monthly_counts.get(key, 0)
        for key in month_keys
    ]

    # Return analytics data

    return {

        "total_users": total_users,

        "total_donors": total_donors,

        "total_recipients": total_recipients,

        "total_requests": total_requests,

        "available_donors": available_donors,

        "unavailable_donors": unavailable_donors,

        "availability_rate": availability_rate,

        "completion_rate": completion_rate,

        "pending_requests": pending_requests,

        "completed_requests": completed_requests,

        "cancelled_requests": cancelled_requests,

        "blood_groups": {
            "labels": BLOOD_GROUPS,
            "values": blood_group_values
        },

        "user_roles": {
            "labels": [
                "Donors",
                "Recipients"
            ],
            "values": [
                total_donors,
                total_recipients
            ]
        },

        "availability": {
            "labels": [
                "Available",
                "Unavailable"
            ],
            "values": [
                available_donors,
                unavailable_donors
            ]
        },

        "request_status": {
            "labels": [
                "Pending",
                "Completed",
                "Cancelled"
            ],
            "values": [
                pending_requests,
                completed_requests,
                cancelled_requests
            ]
        },

        "cities": {
            "labels": city_labels,
            "values": city_values
        },

        "monthly_trends": {
            "labels": month_labels,
            "values": monthly_values
        },

        "urgency": {
            "labels": [
                "Normal",
                "Urgent",
                "Critical"
            ],
            "values": [
                urgency_counts.get("Normal", 0),
                urgency_counts.get("Urgent", 0),
                urgency_counts.get("Critical", 0)
            ]
        },

        "requested_units": {
            "labels": BLOOD_GROUPS[:-1],
            "values": [
                requested_units.get(group, 0)
                for group in BLOOD_GROUPS[:-1]
            ]
        }

    }