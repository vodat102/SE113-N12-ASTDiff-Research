def extra_person_surcharge(adults, child_ages, nights):
    total_adults = adults
    children = 0
    for age in child_ages:
        if age >= 12:
            total_adults += 1
        else:
            children += 1
    extra_adults = max(0, total_adults - 2)
    return (extra_adults * 200000 + children * 100000) * nights
