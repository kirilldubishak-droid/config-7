"""Вывод значений в формате YAML без сторонних библиотек."""

INDENT_STEP = 2
SPECIALS = set(":#{}[],&*!|>'\"%@`")
FIRST_SPECIAL = "+-0123456789"
RESERVED = ("true", "false", "null", "~", "yes", "no")


def needs_quotes(text):
    """Проверить, нужны ли строке кавычки в YAML."""
    if not text or text != text.strip():
        return True
    if text[0] in FIRST_SPECIAL:
        return True
    if text.lower() in RESERVED:
        return True
    return any(char in SPECIALS for char in text)


def emit_null(value):
    """Вывести пустоту."""
    del value
    return "null"


def emit_bool(value):
    """Вывести логическое значение."""
    if value:
        return "true"
    return "false"


def emit_number(value):
    """Вывести число."""
    return repr(value)


def emit_string(value):
    """Вывести строку, при нужде в кавычках."""
    if needs_quotes(value):
        return '"%s"' % value.replace('"', '\\"')
    return value


SCALARS = {
    type(None): emit_null,
    bool: emit_bool,
    int: emit_number,
    float: emit_number,
    str: emit_string,
}


def emit_scalar(value):
    """Вывести число, строку или пустоту одной строкой."""
    handler = SCALARS.get(type(value))
    if handler is None:
        raise ValueError("не значение YAML: %r" % (value,))
    return handler(value)


def is_complex(node):
    """Проверить, что узел словарь или список."""
    return isinstance(node, (dict, list))


def emit_mapping(node, indent, pad):
    """Вывести словарь YAML списком строк."""
    lines = []
    for key, val in node.items():
        if is_complex(val):
            lines.append("%s%s:" % (pad, key))
            lines.extend(emit(val, indent + INDENT_STEP))
        else:
            lines.append("%s%s: %s" % (pad, key, emit_scalar(val)))
    return lines


def emit_sequence(node, indent, pad):
    """Вывести список YAML списком строк."""
    lines = []
    for item in node:
        if is_complex(item):
            lines.append(pad + "-")
            lines.extend(emit(item, indent + INDENT_STEP))
        else:
            lines.append("%s- %s" % (pad, emit_scalar(item)))
    return lines


def emit(node, indent):
    """Вывести узел YAML списком строк с заданным отступом."""
    pad = " " * indent
    if isinstance(node, dict):
        return emit_mapping(node, indent, pad)
    if isinstance(node, list):
        return emit_sequence(node, indent, pad)
    return [pad + emit_scalar(node)]


def dump(document):
    """Превратить словарь документа в текст YAML."""
    return "\n".join(emit(document, 0)) + "\n"
