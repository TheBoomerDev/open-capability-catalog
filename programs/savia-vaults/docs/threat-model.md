# What it protects, and what it does not

| It protects | How |
|---|---|
| A dome from a path that escapes | Every access to the disk goes through one check: `..`, absolute and encoded paths, links that point out, `.git` and the trash are refused |
| What is N3 or N4 from a cloud model | It is refused unless whoever starts the server declares a local model, and asking for every dome never includes it |
| A note above the level of its dome, or whose level cannot be understood | It is kept back everywhere: reading, searching, relations, history |
| A dome from another one, and a document from who may not see it | Each call is authorised with the permissions of that moment, and what is denied is not revealed |
| A shared server | Tokens of each user, which expire and can be revoked; limits of use; a log of who did what |
| The browser of the person | Requests from a web page are refused unless its origin is allowed, and so is an unknown `Host` |
| The files of an encrypted dome, in a copy or a leak | Each one is sealed with its own key |
| The history of your projects | A dome commits only in a repository of its own, never in the one that contains it |

| It does not protect | Why |
|---|---|
| From somebody with your user account, or a program run by it | They can read the folder and the keys. This is a server, not a safe |
| From what a note says | It is served as it is, also if it holds an order written by somebody else. Whoever reads it treats it as data |
| The traffic outside this machine, by itself | It listens only here. Outside, put TLS: a proxy for A2A, or the certificate for files |
| The truth of a text | The history says who wrote it and when, not that it is right |

It starts closed: only this machine, writing only with a token, and encrypted from N3 up.
