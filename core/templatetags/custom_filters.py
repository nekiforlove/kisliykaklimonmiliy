from django import template
from django.utils import timezone

register = template.Library()

@register.filter(name='filter_expired')
def filter_expired(homeworks):
    """Фильтрует просроченные домашние задания"""
    if not homeworks:
        return []
    today = timezone.now().date()
    return [hw for hw in homeworks if hw.date_due < today]

@register.filter(name='filter_due_today')
def filter_due_today(homeworks):
    """Фильтрует домашние задания, которые нужно сдать сегодня"""
    if not homeworks:
        return []
    today = timezone.now().date()
    return [hw for hw in homeworks if hw.date_due == today]

@register.filter(name='filter_future')
def filter_future(homeworks):
    """Фильтрует будущие домашние задания"""
    if not homeworks:
        return []
    today = timezone.now().date()
    return [hw for hw in homeworks if hw.date_due > today]

@register.filter
def get_item(dictionary, key):
    """Получение значения из словаря по ключу"""
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None

@register.filter(name='dict_get')
def dict_get(dictionary, key):
    """Альтернативная функция получения из словаря"""
    return dictionary.get(key, None) if dictionary else None

@register.filter
def zip_lists(list1, list2):
    """Объединяет два списка в список кортежей (аналог zip в Python)"""
    if list1 and list2:
        return zip(list1, list2)
    return []

@register.filter(name='zip')
def zip_filter(list1, list2):
    """Фильтр zip для объединения списков в шаблоне"""
    return zip(list1, list2)

@register.filter
def multiply(value, arg):
    """Умножение"""
    try:
        return float(value) * float(arg)
    except:
        return 0

@register.filter
def divide(value, arg):
    """Деление"""
    try:
        return float(value) / float(arg)
    except:
        return 0