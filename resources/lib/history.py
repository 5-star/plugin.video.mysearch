# -*- coding: utf-8 -*-
"""The last searches, newest first."""
import json
import os

import xbmcaddon
import xbmcvfs

SIZE = 20


def _file():
    folder = xbmcvfs.translatePath(xbmcaddon.Addon('plugin.video.mysearch').getAddonInfo('profile'))
    if not os.path.isdir(folder):
        os.makedirs(folder)
    return os.path.join(folder, 'history.json')


def load():
    try:
        with open(_file(), encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    return [text for text in data if isinstance(text, str)] if isinstance(data, list) else []


def _save(items):
    with open(_file(), 'w', encoding='utf-8') as f:
        json.dump(items[:SIZE], f, ensure_ascii=False)


def remove(text):
    _save([item for item in load() if item.lower() != text.lower()])


def add(text):
    _save([text] + [item for item in load() if item.lower() != text.lower()])


def clear():
    _save([])
