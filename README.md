# MySearch

Searches the Kodi video library: movies, TV shows and episodes by title, movies and TV shows by actor, movies by director.

The results have the context menus of the library: the ones of Kodi and the ones other addons add.
They do not share the "hide watched" filter of the movies and TV shows, so what was already watched is always found.

- Every word of a title is searched, in any order: "la strada" finds "Strada, La". The original title is searched too.
- With a single kind of result its list opens at once; otherwise the kinds are shown with how many were found.
- The last 20 searches are kept; the context menu removes one or all.

To open it from a button of a skin: `RunScript(plugin.video.mysearch)`.
