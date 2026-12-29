# mySearch

Searches the Kodi video library: movies, TV shows and episodes by title, movies and TV shows by actor, movies by director.

The results have the context menus of the library: the ones of Kodi and the ones other addons add.
They do not share the "hide watched" filter of the movies and TV shows, so what was already watched is always found.

- Every word of a title is searched, in any order: "la strada" finds "Strada, La". The original title is searched too.
- **Search in StarMovies** (check box in the first screen, and in the settings): also the 25 closest movies and TV shows of
  StarMovies, by title. The ones in the library open and play as usual, the others open their StarMovies page.
- **Search in the plot / biography** (check box): with *Search in StarMovies*, the plots of its titles and the biographies of
  its people; without it, the plots of the library. Every word has to be there.
- StarMovies is asked through its site, with your account: it needs the Star Movies add-on, 7.3.0 or later, connected to it.
  Each search is one request of the limits of the account (by day and by minute), and its answer is kept for a day.
- Actors and directors are found by whole words of the name: "jazz" does not find "Jazzie".
- With a single kind of result its list opens at once; otherwise the kinds are shown with how many were found.
- The last 20 searches are kept; the context menu removes one or all.

To open it from a button of a skin: `RunScript(plugin.video.mysearch)`.
