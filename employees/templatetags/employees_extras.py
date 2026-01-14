from django import template

register = template.Library()


@register.filter
def get_item(mapping, key):
    """
    Достаёт значение по ключу из dict в шаблоне.
    """
    if mapping is None:
        return None
    return mapping.get(key)


@register.filter
def subtract(value, arg):
    """
    Вычитает arg из value.
    """
    try:
        return int(value) - int(arg)
    except (ValueError, TypeError):
        return 0


