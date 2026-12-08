"""Изменения затрагивают только дерево текущего сеанса."""

import copy
import posixpath


def rmdir(shell, path):
    target = shell.absolute(path)
    item = shell.node(target)
    if not isinstance(item, dict) or item:
        raise ValueError("rmdir ожидает пустой каталог")
    if target in ("/", shell.cwd):
        raise ValueError("Каталог занят")
    del shell.node(posixpath.dirname(target))[posixpath.basename(target)]


ONE_PATH = 1
TWO_PATHS = 2


def destination(shell, source, dest):
    """Определить каталог назначения и имя будущей копии."""
    parent = shell.node(posixpath.dirname(dest))
    name = posixpath.basename(dest)
    if not isinstance(parent, dict):
        raise ValueError("Назначение не является каталогом")
    if dest == "/" or isinstance(parent.get(name), dict):
        parent = shell.node(dest)
        name = posixpath.basename(source)
        dest = posixpath.join(dest, name)
    return parent, name, dest


def duplicate(shell, args):
    recursive = args[:1] == ["-r"]
    paths = args[1:] if recursive else args
    if len(paths) != TWO_PATHS:
        raise ValueError("Использование: cp [-r] источник назначение")
    source, dest = map(shell.absolute, paths)
    item = shell.node(source)
    if source == "/" or isinstance(item, dict) and not recursive:
        raise ValueError("Нельзя копировать корень или каталог без -r")
    parent, name, dest = destination(shell, source, dest)
    if dest == source or dest.startswith(source + "/"):
        raise ValueError("Нельзя копировать в себя")
    if name in parent:
        check_replacement(item, parent[name])
    parent[name] = copy.deepcopy(item)


def check_replacement(item, previous):
    if isinstance(item, dict) or isinstance(previous, dict):
        raise ValueError("Конфликт имён или типов в каталоге назначения")


def apply_change(shell, name, args):
    if name == "cp":
        duplicate(shell, args)
    elif len(args) == ONE_PATH:
        rmdir(shell, args[0])
    else:
        raise ValueError("Использование: rmdir каталог")
