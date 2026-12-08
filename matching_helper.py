from characteristics_helper import load_characteristics


def match_characteristics(user_input):
    database = load_characteristics()
    results = []

    for class_id, features in database.items():
        total = len(user_input)
        matched = 0

        for key, value in user_input.items():
            if value in features.get(key, []):
                matched += 1

        score = (matched / total) * 100 if total else 0

        results.append({
            "class_id": class_id,
            "score": round(score, 1)
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results