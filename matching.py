from models import User


def normalize_city(city):

    return " ".join(
        (city or "").strip().casefold().split()
    )


def calculate_match_score(donor, blood_group, city):

    score = 0

    # Blood group matching

    if donor.blood_group == blood_group:
        score += 50

    # Location matching

    if normalize_city(donor.city) == normalize_city(city):
        score += 30

    # Availability matching

    if donor.available:
        score += 20

    return score


def find_matching_donors(
    blood_group,
    city,
    same_city_only=False
):

    donors = User.query.filter_by(
        role="donor",
        blood_group=blood_group,
        available=True
    ).all()

    results = []

    for donor in donors:

        same_city = (
            normalize_city(donor.city)
            == normalize_city(city)
        )

        if same_city_only and not same_city:
            continue

        score = calculate_match_score(
            donor,
            blood_group,
            city
        )

        if score == 100:
            match_level = "High Match"
        else:
            match_level = "Moderate Match"

        results.append({

            "id": donor.id,

            "blood_group": donor.blood_group,

            "city": donor.city,

            "available": donor.available,

            "same_city": same_city,

            "score": score,

            "match_level": match_level

        })

    results.sort(
        key=lambda item: (-item["score"], item["id"])
    )

    return results