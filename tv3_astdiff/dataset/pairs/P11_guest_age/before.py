from datetime import date


def age_at(dob, check_in):
    b = date.fromisoformat(dob)
    c = date.fromisoformat(check_in)
    return c.year - b.year


def classify(age):
    if age < 6:
        return "INFANT"
    if age < 12:
        return "CHILD"
    return "ADULT"


def guest_category(dob, check_in):
    return classify(age_at(dob, check_in))
