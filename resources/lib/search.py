# -*- coding: utf-8 -*-
"""What is searched in the library, and the titles found."""
import json

import xbmc

COMMON = ['title', 'originaltitle', 'plot', 'rating', 'votes', 'userrating', 'playcount', 'lastplayed', 'dateadded',
          'art', 'file', 'uniqueid', 'cast']
WORK = ['year', 'genre', 'mpaa', 'studio', 'sorttitle', 'imdbnumber']
PLAYED = ['runtime', 'resume', 'streamdetails', 'director', 'writer']
# kind, JSON-RPC method, id, sort, properties
MOVIES = ('movies', 'VideoLibrary.GetMovies', 'movieid', 'sorttitle',
          COMMON + WORK + PLAYED + ['plotoutline', 'tagline', 'country', 'premiered', 'trailer', 'set'])
SHOWS = ('tvshows', 'VideoLibrary.GetTVShows', 'tvshowid', 'sorttitle',
         COMMON + WORK + ['runtime', 'premiered', 'season', 'episode', 'watchedepisodes'])
EPISODES = ('episodes', 'VideoLibrary.GetEpisodes', 'episodeid', 'tvshowtitle',
            COMMON + PLAYED + ['firstaired', 'showtitle', 'season', 'episode', 'tvshowid'])
SEASONS = ('seasons', 'VideoLibrary.GetSeasons', 'seasonid', 'season',
           ['title', 'season', 'showtitle', 'episode', 'watchedepisodes', 'playcount', 'userrating', 'art', 'tvshowid'])

# label, icon, library, fields searched, whether they hold the name of a person
CATEGORIES = (
    (30010, 'DefaultMovies.png', MOVIES, ('title', 'originaltitle'), False),
    (30011, 'DefaultTVShows.png', SHOWS, ('title', 'originaltitle'), False),
    (30012, 'DefaultTVShows.png', EPISODES, ('title',), False),
    (30013, 'DefaultActor.png', MOVIES, ('actor',), True),
    (30014, 'DefaultActor.png', SHOWS, ('actor',), True),
    (30015, 'DefaultDirector.png', MOVIES, ('director',), True),
)


def rules(text, fields, person):
    """Titles: every word, in any order ("la strada" finds "Strada, La"). People: the text as it is, because the
    words apart would be found in two different people of the same movie."""
    words = [text] if person else (text.replace(',', ' ').split() or [text])
    return {'or': [{'and': [{'field': field, 'operator': 'contains', 'value': word} for word in words]}
                   for field in fields]}


def ask(library, **params):
    """The answer of the library; an empty one when it fails."""
    request = {'jsonrpc': '2.0', 'id': 1, 'method': library[1], 'params': params}
    answer = json.loads(xbmc.executeJSONRPC(json.dumps(request)))
    if 'error' in answer:
        xbmc.log('[plugin.video.mysearch] {0}: {1}'.format(library[1], answer['error']), xbmc.LOGWARNING)
    return answer.get('result') or {}


def results(text):
    """[(number of the category, label, icon, how many)] of the categories where something was found."""
    out = []
    for number, (label, icon, library, fields, person) in enumerate(CATEGORIES):
        found = ask(library, filter=rules(text, fields, person), limits={'start': 0, 'end': 1})
        total = found.get('limits', {}).get('total', 0)
        if total:
            out.append((number, label, icon, total))
    return out


def titles(number, text):
    """(library, [details]) of a category."""
    _label, _icon, library, fields, person = CATEGORIES[number]
    found = ask(library, filter=rules(text, fields, person), properties=library[4],
                sort={'method': library[3], 'order': 'ascending', 'ignorearticle': True})
    return library, found.get(library[0]) or []


def seasons(show):
    return ask(SEASONS, tvshowid=show, properties=SEASONS[4], sort={'method': 'season', 'order': 'ascending'}).get('seasons') or []


def episodes(show, season):
    return ask(EPISODES, tvshowid=show, season=season, properties=EPISODES[4],
               sort={'method': 'episode', 'order': 'ascending'}).get('episodes') or []
