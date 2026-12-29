# -*- coding: utf-8 -*-
"""What is searched in StarMovies: always through the API of the site, with the key of the account that the Star Movies
add-on is connected to. The titles (also the original and the translated ones): the 25 closest. The plots of the titles
and the biographies of the people: up to 50 of each, the best known first.

The site limits the requests of each account, by day and, in the searches, by minute: a search is a single request, and
its answer is kept for a day."""
import json
import os
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import xbmc
import xbmcaddon
import xbmcvfs

ID = 'plugin.video.starmovies.org'
SITE = 'https://www.starmovies.org'
TITLES = ('titleMovies', 'titleShows')
TEXTS = ('movies', 'shows', 'people')
KEEP = 24 * 3600  # seconds
SIZE = 20  # searches kept, as many as in the history


class Found(dict):
    """{name of the list in the answer: [title or person]}. problem: the id of the text that says why there is no answer."""
    problem = 0


def _settings():
    """(address, key); no key when the add-on is missing, disabled or not connected."""
    try:
        addon = xbmcaddon.Addon(ID)
    except RuntimeError:
        return SITE, ''
    return (addon.getSetting('api_base').strip() or SITE).rstrip('/'), addon.getSetting('api_key').strip()


def ready():
    return bool(_settings()[1])


def _file():
    folder = xbmcvfs.translatePath(xbmcaddon.Addon('plugin.video.mysearch').getAddonInfo('profile'))
    if not os.path.isdir(folder):
        os.makedirs(folder)
    return os.path.join(folder, 'starmovies.json')


def _kept():
    """The answers kept: [{'text', 'texts', 'time', 'found'}], the newest first."""
    try:
        with open(_file(), encoding='utf-8') as f:
            return [answer for answer in json.load(f) if 0 <= time.time() - answer['time'] < KEEP]
    except (OSError, ValueError, KeyError, TypeError):
        return []


def _ask(text, texts):
    site, key = _settings()
    found = Found()
    if not key:
        found.problem = 30024
        return found
    query = urlencode({'q': text, 'titles': 'true', 'texts': 'true' if texts else 'false'})
    request = Request('{0}/api/kodi/search?{1}'.format(site, query),
                      headers={'Authorization': 'Bearer ' + key, 'Accept': 'application/json', 'User-Agent': 'Kodi mySearch'})
    try:
        with urlopen(request, timeout=20) as response:
            answer = json.loads(response.read().decode('utf-8'))
        for name in TITLES + (TEXTS if texts else ()):
            found[name] = [one for one in answer[name] if one.get('id')]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        xbmc.log('[plugin.video.mysearch] StarMovies: {0!r}'.format(exc), xbmc.LOGWARNING)
        found.clear()
        found.problem = 30025
        if isinstance(exc, HTTPError) and exc.code == 429:
            wait = exc.headers.get('Retry-After') or ''
            found.problem = 30030 if wait.isdigit() and int(wait) <= 60 else 30031  # too many in a minute, or in the day
    return found


def search(text, texts=False):
    """The Found of TITLES and, with texts, of TEXTS."""
    kept, wanted = _kept(), text.lower()
    for answer in kept:
        if answer['text'] == wanted and (answer['texts'] or not texts):
            return Found(answer['found'])
    found = _ask(text, texts)
    if not found.problem:
        kept = [{'text': wanted, 'texts': texts, 'time': time.time(), 'found': found}] + [a for a in kept if a['text'] != wanted]
        with open(_file(), 'w', encoding='utf-8') as f:
            json.dump(kept[:SIZE], f, ensure_ascii=False)
    return found
