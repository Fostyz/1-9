"""Оболочка первого этапа: разбор строки и команды-заглушки."""

import shlex

from vfs import load


class Shell:
    def __init__(self, path=None):
        self.name, self.root = load(path)
        self.cwd = "/"
        self.closed = False

    def execute(self, line):
        words = shlex.split(line)
        if not words:
            return ""
        name, *args = words
        if name in ("ls", "cd"):
            return f"{name} {args!r}"
        if name == "exit":
            if args:
                raise ValueError("exit: неверные аргументы")
            self.closed = True
            return ""
        raise ValueError(f"Неизвестная команда: {name}")
