"""Вычисление констант и выражений учебного языка."""

from cfgparse import ConfigError


def unescape(text):
    """Убрать кавычки и раскрыть простые побеги в строке."""
    body = text[1:-1]
    return body.replace('\\"', '"').replace("\\\\", "\\")


def statements_of(tree):
    """Раскрыть обёртки statement в сами объявления и выражения."""
    return [wrapper.children[0] for wrapper in tree.children]


def collect_defs(tree):
    """Собрать сырые правые части всех объявлений по порядку."""
    defs = {}
    order = []
    for stmt in statements_of(tree):
        if stmt.data == "const_def":
            name = stmt.children[0].value
            if name in defs:
                raise ConfigError("повторное объявление: %s" % name)
            defs[name] = stmt.children[1]
            order.append(name)
    return defs, order


def eval_number(node, defs, cache, busy):
    """Вычислить числовой узел в число."""
    del defs, cache, busy
    return float(node.children[0].value)


def eval_string(node, defs, cache, busy):
    """Вычислить строковый узел в строку."""
    del defs, cache, busy
    return unescape(node.children[0].value)


def eval_array(node, defs, cache, busy):
    """Вычислить массив поэлементно."""
    return [eval_node(kid, defs, cache, busy)
            for kid in node.children]


def eval_ref(node, defs, cache, busy):
    """Вычислить ссылку на константу."""
    return eval_name(node.children[0].value, defs, cache, busy)


def eval_wrapped(node, defs, cache, busy):
    """Вычислить узел-обёртку значения."""
    return eval_node(node.children[0], defs, cache, busy)


HANDLERS = {
    "number": eval_number,
    "string": eval_string,
    "array": eval_array,
    "ref": eval_ref,
    "value": eval_wrapped,
}


def eval_node(node, defs, cache, busy):
    """Вычислить узел значения в число, строку или массив."""
    try:
        handler = HANDLERS[node.data]
    except KeyError:
        raise ConfigError("неизвестный узел") from None
    return handler(node, defs, cache, busy)


def eval_name(name, defs, cache, busy):
    """Вычислить константу с запоминанием и проверкой циклов."""
    if name in cache:
        return cache[name]
    if name in busy:
        raise ConfigError("кольцевая ссылка: %s" % name)
    if name not in defs:
        raise ConfigError("неизвестное имя: %s" % name)
    busy.add(name)
    value = eval_node(defs[name], defs, cache, busy)
    busy.remove(name)
    cache[name] = value
    return value


def evaluate(tree):
    """Вычислить все объявления и выражения верхнего уровня."""
    defs, order = collect_defs(tree)
    cache = {}
    constants = {}
    for name in order:
        constants[name] = eval_name(name, defs, cache, set())
    results = []
    for stmt in statements_of(tree):
        if stmt.data == "expr_stmt":
            results.append(eval_node(stmt.children[0], defs,
                                     cache, set()))
    return constants, results
