# Prompts

## Request extraction

System prompt:
> Extract filters and an optional exact title or author phrase. Return JSON with exactly subject, level, availability, title_search. subject must be one exact supplied subject or null; correct an obvious misspelling to the closest supplied subject. level must be Beginner, Intermediate, Advanced, or null. Set availability to available only if the request explicitly asks for available, in-stock, or on-shelf copies; set reserve_only only if it explicitly asks for unavailable or reserve-only books; otherwise set any. Set title_search to a short phrase only when the student names a particular title or author; otherwise null. Never invent subjects or catalogue records.

The app sends the user's request and the catalogue's exact subject list.

## Result descriptions
For each supplied book, write a brief reason it may fit the request. Return only JSON: {"results":[{"book_id":"exact supplied ID","reason":"one sentence"}]}. Use only supplied books and IDs. Do not discuss availability or claim that a copy is on the shelf.

## Related subjects
Suggest up to three related subjects from the supplied list for a library search that returned no results. Return only JSON with a subjects array. Use exact supplied names only.
