# -*- coding: utf-8 -*-
"""What is searched in the library, and the titles found."""
import json
import re

import xbmc

from . import starmovies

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
    # only with the setting "plot" and without "starmovies"
    (30016, 'DefaultMovies.png', MOVIES, ('plot', 'plotoutline', 'tagline'), False),
    (30017, 'DefaultTVShows.png', SHOWS, ('plot',), False),
    (30018, 'DefaultTVShows.png', EPISODES, ('plot',), False),
)
PLOTS = (6, 7, 8)
# only with the setting "starmovies", the last three also with "plot". number of the category: (label, icon, library, kind
# of answer of the site)
SITE = {20: (30022, 'DefaultMovies.png', MOVIES, 'titleMovies'), 21: (30023, 'DefaultTVShows.png', SHOWS, 'titleShows'),
        22: (30027, 'DefaultMovies.png', MOVIES, 'movies'), 23: (30028, 'DefaultTVShows.png', SHOWS, 'shows'),
        24: (30029, 'DefaultActor.png', None, 'people')}


def rules(text, fields, person):
    """Titles: every word, in any order ("la strada" finds "Strada, La"). People: the text as it is, because the
    words apart would be found in two different people of the same movie, and only as whole words of the name ("jazz" is
    not "Jazzie Mahannah")."""
    if person:
        ends = (' ', '-')
        ways = ([('is', text)] + [('startswith', text + end) for end in ends] + [('endswith', start + text) for start in ends]
                + [('contains', start + text + end) for start in ends for end in ends])
        return {'or': [{'field': field, 'operator': operator, 'value': value} for field in fields for operator, value in ways]}
    return {'or': [{'and': [{'field': field, 'operator': 'contains', 'value': word}
                            for word in text.replace(',', ' ').split() or [text]]} for field in fields]}


def ask(library, **params):
    """The answer of the library; an empty one when it fails."""
    request = {'jsonrpc': '2.0', 'id': 1, 'method': library[1], 'params': params}
    answer = json.loads(xbmc.executeJSONRPC(json.dumps(request)))
    if 'error' in answer:
        xbmc.log('[plugin.video.mysearch] {0}: {1}'.format(library[1], answer['error']), xbmc.LOGWARNING)
    return answer.get('result') or {}


class Results(list):
    problem = 0  # the id of the text that says why StarMovies did not answer


def results(text, plot=False, site=False):
    """[(number of the category, label, icon, how many)] of the categories where something was found. plot: the plots of the
    library or, with site, the plots and biographies of StarMovies."""
    out = Results()
    for number, (label, icon, library, fields, person) in enumerate(CATEGORIES):
        if number in PLOTS and (site or not plot):
            continue
        found = ask(library, filter=rules(text, fields, person), limits={'start': 0, 'end': 1})
        total = found.get('limits', {}).get('total', 0)
        if total:
            out.append((number, label, icon, total))
    if site:
        found = starmovies.search(text, plot)
        out.problem = found.problem
        out += [(number, label, icon, len(found[kind])) for number, (label, icon, _library, kind) in sorted(SITE.items())
                if found.get(kind)]
    return out


def titles(number, text):
    """(library, [details]) of a category."""
    _label, _icon, library, fields, person = CATEGORIES[number]
    found = ask(library, filter=rules(text, fields, person), properties=library[4],
                sort={'method': library[3], 'order': 'ascending', 'ignorearticle': True})
    return library, found.get(library[0]) or []


def _found(text, kind):
    return starmovies.search(text, kind in starmovies.TEXTS).get(kind) or []


def site_people(text):
    return _found(text, 'people')


def site_titles(number, text):
    """(library, [(title of StarMovies, details of the library or None)])"""
    _label, _icon, library, kind = SITE[number]
    found = _found(text, kind)
    names = {name for title in found for name in (title.get('title'), title.get('originalTitle')) if name}
    either = [rule for name in sorted(names) for rule in rules(' '.join(re.findall(r'\w+', name)) or name,
                                                               ('title', 'originaltitle'), False)['or']]
    mine = ask(library, filter={'or': either}, properties=library[4]).get(library[0]) or [] if either else []
    by_id = {}
    for details in mine:
        by_id.setdefault((details.get('uniqueid') or {}).get('imdb') or details.get('imdbnumber'), details)
    return library, [(title, by_id.get(title['id'])) for title in found]


def seasons(show):
    return ask(SEASONS, tvshowid=show, properties=SEASONS[4], sort={'method': 'season', 'order': 'ascending'}).get('seasons') or []


def episodes(show, season):
    return ask(EPISODES, tvshowid=show, season=season, properties=EPISODES[4],
               sort={'method': 'episode', 'order': 'ascending'}).get('episodes') or []
