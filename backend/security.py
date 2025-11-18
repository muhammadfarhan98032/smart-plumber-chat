def mask_phone(phone):
    if len(phone) < 4:
        return "***"
    return "*" * (len(phone) - 4) + phone[-4:]
