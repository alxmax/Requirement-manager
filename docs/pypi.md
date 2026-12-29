# requirement-manager

**Stop your AI agent from drifting away from what you already agreed on.**

Every feature of your project gets one Markdown file that says what it should do. Your code
links back to it with a one-line comment, and `reqmap` checks that the two still agree, in a
pre-commit hook or in CI. It also draws a map of how everything connects.

```bash
pip install requirement-manager

reqmap init             # draft one requirement per capability from the code you have
reqmap gate             # do the code and the specs still agree? never writes
reqmap sync             # rebuild the drift baseline and the map
```

Python 3.9+, standard library only, no AI SDK. It works with any assistant or none.
A draft stays `status: draft` until a person has read and confirmed it.

- [Introduction](https://alxmax.github.io/Requirement-manager/)
- [Live requirement map](https://alxmax.github.io/Requirement-manager/map.html)
- [All commands](https://github.com/alxmax/requirement-manager/blob/main/docs/commands.md)
- [Writing a requirement](https://github.com/alxmax/requirement-manager/blob/main/docs/requirements.md)
- [CI action, MCP server and assistants](https://github.com/alxmax/requirement-manager/blob/main/docs/integrations.md)
- [Changelog](https://github.com/alxmax/requirement-manager/blob/main/CHANGELOG.md)
