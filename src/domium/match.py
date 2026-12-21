"""Turkish letters fold to plain ones, so "gunes" finds "Güneş"."""

_FOLD = str.maketrans({"ı": "i", "İ": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g", "ç": "c", "Ç": "c", "ö": "o", "Ö": "o",
                       "ü": "u", "Ü": "u", "â": "a", "î": "i", "û": "u", "\u0307": None})


def fold(text: str) -> str:
    return text.translate(_FOLD).lower()
