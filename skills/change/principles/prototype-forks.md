# Prototype forks

When a design choice could be settled by running something (which library handles the edge case, which shape keeps the call site simple, whether a query is fast enough), build the smallest throwaway prototype of each option and compare the results instead of arguing in prose. Record the result in the plan with the command that produced it. Choices of product or preference go to the person who owns them.

## For a person to decide

When someone must accept a screen (the operator, a client, a designer), show it before anyone builds it. Defaults, unless the project's `intent/PROJECT.md` says otherwise:

- **Built from the real code.** Read the files of the screens being changed and copy their markup, class names, colours, and fonts, citing file and line. Mark anything invented (a screen that does not exist yet, an icon you chose) as invented.
- **Current next to proposed**, at every width the screen is used (for example a 390 px phone frame and a desktop width). Open choices appear side by side, labelled, with the recommended one marked.
- **Clickable states** for the rules that change what the user sees (empty, error, disabled, the fallbacks), each labelled with its rule ID.
- **Labelled as sample data**, with a link back to the spec.
- **Checked in a browser** at each width, and exported as images for people who will not open the file.
- Throwaway: outside the repo, never imported by product code.
