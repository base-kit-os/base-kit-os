# Use it like a user

## When to use it
Before delivering any output that a person will use, not only read: a Shopify listing, an email or campaign draft, a script or Power Query, a client deliverable. Tests and checks prove the parts; this proves the whole works for the person it is for.

## Inputs
- The output to try
- Who uses it and for what (the stage's "Purpose" or the ISA's "For whom and what for")
- A browser or a shell, if the tool has one

## Steps
1. **Name the person and the moment.** E.g. "a customer on their phone comparing two options", "a client's accountant closing the month", "the owner pasting this into the store admin".
2. **Do what they would do, in their medium.**
   - Shopify HTML: save the HTML block as a `.html` file outside `output/`, open it in a browser at phone width (about 390 px) and take a screenshot. Read it top to bottom as the customer.
   - Email or campaign draft: render the preview (or the HTML) and read the subject, the preview text and the first screen only.
   - Script or query: run it on real or sample input and look at the result, not only at the exit code.
   - Document for a client: read only the first page and the summary, as a busy reader would.
3. **Write down what you saw, not what you expected.** One line per problem: what the person tries, what happens.
4. **Fix and repeat** until a person could use it without asking you anything.
5. **Keep the evidence in `output/`:** the screenshot (`YYYY-MM-DD_[topic]_preview_vN.png`) or the command and its output pasted at the end of the delivered file.

## Output
- The evidence file or block, named in the verification block as evidence.
- If no browser or shell is available: say so in the verification block and mark `[[PENDING: try it as a user]]`. Do not describe a result you did not see.

## Common mistakes
- Calling "the tests pass" proof that it works for the person.
- Trying only the happy path. Try the long product name, the missing field, the phone screen.
- Publishing or sending to try it. Trying it never crosses a one-way door (`AGENTS.md`).
