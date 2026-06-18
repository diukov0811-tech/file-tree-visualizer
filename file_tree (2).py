# -*- coding: utf-8 -*-
"""
Визуализатор файловой системы.
Показывает папки и файлы в виде дерева.

Запуск:
    python file_tree.py        дерево текущей папки
    python file_tree.py -s     с размерами файлов
    python file_tree.py -d 2   только 2 уровня
    python file_tree.py -a     со скрытыми файлами
"""

import os
import argparse


# символы для рисования дерева
BRANCH = "├── "
LAST   = "└── "
PIPE   = "│   "
SPACE  = "    "


class Stats:
    """Счёт папок, файлов и общего размера."""

    def __init__(self):
        self.dirs = 0
        self.files = 0
        self.total_size = 0


def human_size(size_bytes):
    """Переводит размер из байтов в КБ, МБ и т.д."""
    units = ["Б", "КБ", "МБ", "ГБ", "ТБ"]
    size = float(size_bytes)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            if unit == "Б":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024


def list_dir(path, show_hidden):
    """Содержимое папки: сначала папки, потом файлы, по алфавиту."""
    try:
        entries = os.listdir(path)
    except PermissionError:
        return None
    except OSError:
        return None

    if not show_hidden:
        entries = [e for e in entries if not e.startswith(".")]

    def sort_key(name):
        full = os.path.join(path, name)
        return (not os.path.isdir(full), name.lower())

    entries.sort(key=sort_key)
    return entries


def print_tree(path, stats, prefix="", depth=0, max_depth=None,
               show_size=False, show_hidden=False):
    """Рисует дерево и заходит во вложенные папки (рекурсия)."""
    if max_depth is not None and depth >= max_depth:
        return

    entries = list_dir(path, show_hidden)
    if entries is None:
        print(prefix + LAST + "[нет доступа]")
        return

    total = len(entries)
    for index, name in enumerate(entries):
        full = os.path.join(path, name)
        is_last = (index == total - 1)
        connector = LAST if is_last else BRANCH

        if os.path.isdir(full):
            stats.dirs += 1
            print(prefix + connector + name + "/")

            # нашли папку — заходим внутрь
            extension = SPACE if is_last else PIPE
            print_tree(
                full, stats,
                prefix=prefix + extension,
                depth=depth + 1,
                max_depth=max_depth,
                show_size=show_size,
                show_hidden=show_hidden,
            )
        else:
            stats.files += 1
            try:
                size = os.path.getsize(full)
                stats.total_size += size
            except OSError:
                size = 0

            if show_size:
                print(prefix + connector + name + f"  ({human_size(size)})")
            else:
                print(prefix + connector + name)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Визуализатор файловой системы — выводит дерево папок и файлов."
    )
    parser.add_argument(
        "path", nargs="?", default=".",
        help="путь к папке (по умолчанию — текущая папка)"
    )
    parser.add_argument(
        "-d", "--depth", type=int, default=None,
        help="максимальная глубина вложенности"
    )
    parser.add_argument(
        "-s", "--size", action="store_true",
        help="показывать размеры файлов"
    )
    parser.add_argument(
        "-a", "--all", action="store_true",
        help="показывать скрытые файлы (начинающиеся с точки)"
    )
    return parser.parse_args()


def main():
    args = parse_args()
    root = args.path

    if root == "." and not os.path.exists(root):
        root = input("Введите путь к папке: ").strip() or "."

    if not os.path.exists(root):
        print(f"Ошибка: путь '{root}' не существует.")
        return
    if not os.path.isdir(root):
        print(f"Ошибка: '{root}' — это файл, а не папка.")
        return

    print(os.path.abspath(root))

    stats = Stats()
    print_tree(
        root, stats,
        max_depth=args.depth,
        show_size=args.size,
        show_hidden=args.all,
    )

    print()
    print(f"Папок: {stats.dirs}   Файлов: {stats.files}", end="")
    if args.size:
        print(f"   Общий размер: {human_size(stats.total_size)}")
    else:
        print()


if __name__ == "__main__":
    main()
