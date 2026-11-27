from .models import SiteText


def st(key, default_sw="", default_en=None):
    """Return staff-edited text for a key, falling back to the shipped default."""
    row = SiteText.objects.filter(key=key).values_list("sw", "en").first()
    if row:
        return row[0] or row[1] or str(default_sw)
    return default_en if default_en is not None else default_sw
