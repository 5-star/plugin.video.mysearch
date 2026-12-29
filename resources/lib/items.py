# -*- coding: utf-8 -*-
"""The list items of the titles found. They carry the type and the id of the library: with those, Kodi and the other
add-ons show their context menus for them."""
import xbmc
import xbmcgui

TYPES = {'movies': 'movie', 'tvshows': 'tvshow', 'seasons': 'season', 'episodes': 'episode'}
# key of the library: method of the video tag
TEXTS = {'title': 'setTitle', 'originaltitle': 'setOriginalTitle', 'sorttitle': 'setSortTitle', 'plot': 'setPlot',
         'plotoutline': 'setPlotOutline', 'tagline': 'setTagLine', 'mpaa': 'setMpaa', 'trailer': 'setTrailer', 'set': 'setSet',
         'premiered': 'setPremiered', 'firstaired': 'setFirstAired', 'showtitle': 'setTvShowTitle', 'lastplayed': 'setLastPlayed',
         'dateadded': 'setDateAdded', 'imdbnumber': 'setIMDBNumber', 'genre': 'setGenres', 'studio': 'setStudios',
         'country': 'setCountries', 'director': 'setDirectors', 'writer': 'setWriters', 'year': 'setYear',
         'runtime': 'setDuration', 'userrating': 'setUserRating', 'playcount': 'setPlaycount'}


def _line(name, year, *more):
    """The name, the year and, in grey, what else is known."""
    more = [str(part) for part in more if part]
    return (name + (' ({0})'.format(year) if year else '')
            + ('  [COLOR grey]{0}[/COLOR]'.format(' · '.join(more)) if more else ''))


def _rating(value):
    return '{0:.1f}'.format(float(value)) if value else ''


def _people(details, kind, text):
    """The actors the search found, with their role; without a search, or for a director, the directors."""
    if kind == 'actor':
        words = ' {0} '.format(text.lower())
        return ', '.join('{0} ({1})'.format(actor['name'], actor['role']) if actor.get('role') else actor['name']
                         for actor in details.get('cast') or [] if words in ' {0} '.format(actor['name'].lower().replace('-', ' ')))
    return ', '.join((details.get('director') or [])[:2])


def found_label(library, details, kind='', text='', note=''):
    """The line of a title found. kind: 'actor' when it was searched by actor."""
    name, rating, people = details.get('title') or details['label'], _rating(details.get('rating')), _people(details, kind, text)
    if library[0] == 'episodes':
        name = '{0} - {1}x{2:02d}. {3}'.format(details['showtitle'], details['season'], details['episode'], name)
        return _line(name, (details.get('firstaired') or '')[:4], rating, note)
    minutes = (details.get('runtime') or 0) // 60
    return _line(name, details.get('year'), people, '{0} min'.format(minutes) if minutes else '', rating,
                 ', '.join((details.get('genre') or [])[:2]), note)


def _streams(tag, details):
    for video in details.get('video') or []:
        tag.addVideoStream(xbmc.VideoStreamDetail(video.get('width') or 0, video.get('height') or 0, video.get('aspect') or 0.0,
                                                  video.get('duration') or 0, video.get('codec') or '',
                                                  video.get('stereomode') or '', video.get('language') or '', video.get('hdrtype') or ''))
    for audio in details.get('audio') or []:
        tag.addAudioStream(xbmc.AudioStreamDetail(audio.get('channels') or 0, audio.get('codec') or '', audio.get('language') or ''))
    for subtitle in details.get('subtitle') or []:
        tag.addSubtitleStream(xbmc.SubtitleStreamDetail(subtitle.get('language') or ''))


def site_item(library, title):
    """A title of StarMovies that is not in the library: with its type and IMDb id, for the context menus."""
    original = title.get('originalTitle')
    item = xbmcgui.ListItem(_line(title['title'], title.get('year'), original if original != title['title'] else '',
                                  _rating(title.get('avgRating'))), offscreen=True)
    tag = item.getVideoInfoTag()
    tag.setMediaType(TYPES[library[0]])
    tag.setTitle(title['title'])
    if title.get('originalTitle'):
        tag.setOriginalTitle(title['originalTitle'])
    if title.get('year'):
        tag.setYear(title['year'])
    if title.get('avgRating'):
        tag.setRating(float(title['avgRating']), title.get('numVotes') or 0, 'imdb', True)
    if title.get('overview'):
        tag.setPlot(title['overview'])
    tag.setIMDBNumber(title['id'])
    tag.setUniqueIDs({'imdb': title['id']}, 'imdb')
    icon = 'DefaultMovies.png' if library[0] == 'movies' else 'DefaultTVShows.png'
    poster = title.get('poster') or ''
    item.setArt({'icon': icon, 'thumb': poster or icon, 'poster': poster})
    item.setProperty('IsPlayable', 'false')
    return item


def person_item(person):
    """No video tag: the skin would show every person as not watched."""
    jobs = ', '.join((person.get('job') or '').replace('_', ' ').split(',')[:3])
    item = xbmcgui.ListItem(_line(person['name'], person.get('birthYear'), jobs), offscreen=True)
    picture = person.get('photo') or 'DefaultActor.png'
    item.setArt({'icon': 'DefaultActor.png', 'thumb': picture, 'poster': picture})
    return item


def item_of(library, details, label=None):
    kind, dbid = library[0], details[library[2]]
    if not label:
        label = details.get('title') or details['label']
        if kind == 'episodes':
            label = '{0}x{1:02d}. {2}'.format(details['season'], details['episode'], label)
    item = xbmcgui.ListItem(label, offscreen=True)
    tag = item.getVideoInfoTag()
    tag.setMediaType(TYPES[kind])
    tag.setDbId(dbid)
    for key, method in TEXTS.items():
        if details.get(key):
            getattr(tag, method)(details[key])
    if details.get('rating'):
        tag.setRating(float(details['rating']), int(str(details.get('votes') or 0).replace(',', '') or 0), 'default', True)
    ids = dict((name, str(value)) for name, value in (details.get('uniqueid') or {}).items() if value)
    if ids:
        tag.setUniqueIDs(ids, 'imdb' if 'imdb' in ids else '')
    if kind in ('episodes', 'seasons'):
        tag.setSeason(details['season'])
    if kind == 'episodes':
        tag.setEpisode(details['episode'])
        tag.setTvShowTitle(details['showtitle'])
    if details.get('cast'):
        tag.setCast([xbmc.Actor(actor['name'], actor.get('role') or '', actor.get('order') or 0, actor.get('thumbnail') or '')
                     for actor in details['cast']])
    if details.get('resume', {}).get('position'):
        tag.setResumePoint(details['resume']['position'], details['resume'].get('total') or 0)
    _streams(tag, details.get('streamdetails') or {})
    if kind in ('tvshows', 'seasons'):
        total, seen = details.get('episode') or 0, details.get('watchedepisodes') or 0
        item.setProperties({'totalepisodes': str(total), 'watchedepisodes': str(seen), 'unwatchedepisodes': str(total - seen)})
        if kind == 'tvshows':
            item.setProperty('totalseasons', str(details.get('season') or 0))
    else:
        item.setProperty('IsPlayable', 'true')
    art = dict(details.get('art') or {})
    art.setdefault('icon', 'DefaultMovies.png' if kind == 'movies' else 'DefaultTVShows.png')
    if 'thumb' not in art:
        art['thumb'] = art.get('poster') or art.get('season.poster') or art.get('tvshow.poster') or art['icon']
    item.setArt(art)
    return item
