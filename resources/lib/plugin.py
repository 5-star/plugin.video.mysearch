# -*- coding: utf-8 -*-
"""Screens of MySearch: the last searches, the kinds of result of one search, and the titles of each kind.

The lists are declared as generic videos. Kodi keeps its "hide watched" filter for each type of content, so declared as
movies or TV shows they would share it with those views, and what was already watched could not be found. That is also why
the results are not the library lists of Kodi (videodb://).

RunScript(plugin.video.mysearch) asks for the text at once: it is what a search button of a skin should call."""
from urllib.parse import parse_qsl, urlencode

import xbmc
import xbmcaddon
import xbmcgui
import xbmcplugin

from . import history, items, search

ID = 'plugin.video.mysearch'
URL = 'plugin://{0}/'.format(ID)
ADDON = xbmcaddon.Addon(ID)
L = ADDON.getLocalizedString


def url(**query):
    return URL + '?' + urlencode(query)


def _open(path):
    """Show a path in the Videos window, where Back returns to what was there before."""
    if xbmc.getCondVisibility('Window.IsActive(videos)'):
        xbmc.executebuiltin('Container.Update("{0}")'.format(path))
    else:
        xbmc.executebuiltin('ActivateWindow(Videos,"{0}",return)'.format(path))


def _go(text):
    """The results of a search: straight to the list when there is only one kind of them."""
    found = search.results(text)
    if not found:
        xbmcgui.Dialog().notification('MySearch', L(30005).format(text), xbmcgui.NOTIFICATION_INFO, 4000)
        return
    _open(url(list=found[0][0], q=text) if len(found) == 1 else url(q=text))


def _ask():
    text = ' '.join(xbmcgui.Dialog().input(L(30001)).split())
    if text:
        history.add(text)
        _go(text)


def _item(label, icon):
    item = xbmcgui.ListItem(label, offscreen=True)
    item.setArt({'icon': icon, 'thumb': icon})
    return item


def _root(handle):
    xbmcplugin.addDirectoryItem(handle, url(action='new'), _item(L(30002), 'DefaultAddonsSearch.png'), False)
    for text in history.load():
        item = _item(text, 'DefaultAddonsSearch.png')
        item.addContextMenuItems([(L(30003), 'RunPlugin({0})'.format(url(action='remove', q=text))),
                                  (L(30004), 'RunPlugin({0})'.format(url(action='clear')))])
        xbmcplugin.addDirectoryItem(handle, url(action='go', q=text), item, False)
    xbmcplugin.endOfDirectory(handle, cacheToDisc=False)


def _kinds(handle, text):
    xbmcplugin.setPluginCategory(handle, text)
    for number, label, icon, total in search.results(text):
        xbmcplugin.addDirectoryItem(handle, url(list=number, q=text), _item('{0} ({1})'.format(L(label), total), icon), True)
    xbmcplugin.endOfDirectory(handle, cacheToDisc=False)


def _fill(handle, category, rows):
    """rows: [(path, item, whether it is a folder)]"""
    xbmcplugin.setPluginCategory(handle, category)
    xbmcplugin.setContent(handle, 'videos')  # see the top of the file
    for method in ('UNSORTED', 'TITLE', 'VIDEO_YEAR', 'DATEADDED', 'LASTPLAYED', 'VIDEO_RATING'):
        xbmcplugin.addSortMethod(handle, getattr(xbmcplugin, 'SORT_METHOD_' + method))
    xbmcplugin.addDirectoryItems(handle, rows, len(rows))
    xbmcplugin.endOfDirectory(handle, cacheToDisc=False)


def _titles(handle, number, text):
    library, found = search.titles(number, text)
    shows = library is search.SHOWS
    _fill(handle, text, [(url(show=details['tvshowid']) if shows else details['file'],
                          items.item_of(library, details, with_show=True), shows) for details in found])


def _show(handle, show):
    """The seasons, or the episodes at once when there is only one season."""
    seasons = search.seasons(show)
    if len(seasons) == 1:
        _season(handle, show, seasons[0]['season'])
        return
    _fill(handle, seasons[0]['showtitle'] if seasons else '',
          [(url(show=show, season=details['season']), items.item_of(search.SEASONS, details), True) for details in seasons])


def _season(handle, show, season):
    found = search.episodes(show, season)
    _fill(handle, found[0]['showtitle'] if found else '',
          [(details['file'], items.item_of(search.EPISODES, details), False) for details in found])


def run(argv):
    if not argv[0].startswith('plugin://'):  # RunScript: no list to fill
        _ask()
        return
    handle, query = int(argv[1]), dict(parse_qsl(argv[2].lstrip('?')))
    action, text = query.get('action'), query.get('q', '')
    if action == 'new':
        _ask()
    elif action == 'go':
        history.add(text)
        _go(text)
    elif action in ('remove', 'clear'):
        if action == 'remove':
            history.remove(text)
        else:
            history.clear()
        xbmc.executebuiltin('Container.Refresh')
    elif 'season' in query:
        _season(handle, int(query['show']), int(query['season']))
    elif 'show' in query:
        _show(handle, int(query['show']))
    elif 'list' in query:
        _titles(handle, int(query['list']), text)
    elif text:
        _kinds(handle, text)
    else:
        _root(handle)
