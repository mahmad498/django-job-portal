# templatetags/test_tags.py
from django import template

register = template.Library()

@register.filter
def get_option(question, option_num):
    options = {
        1: question.option1,
        2: question.option2,
        3: question.option3,
        4: question.option4
    }
    return options.get(option_num, "Invalid option")