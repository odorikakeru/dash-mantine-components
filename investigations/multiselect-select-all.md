# MultiSelect Select All investigation

## Conclusion

Do not add `selectAll` to the current wrapper yet. Mantine 9.7.4's
`MultiSelect` does not expose a documented slot for an independent control in
its dropdown. A solution that preserves its existing behavior would require
either changing Mantine, rebuilding the component with `Combobox`, or relying
on fragile implementation details. This is an investigation only: there is no
new API or behavior.

## Evidence

- DMC's [MultiSelect wrapper](../src/ts/components/core/combobox/MultiSelect.tsx)
  delegates rendering and individual selection to Mantine. It keeps local
  selected and option state, synchronizes Dash `value` and `searchValue`, and
  implements the existing debounce and persistence conventions. `filter` and
  `renderOption` functions are resolved through
  [parseFuncProps](../src/ts/utils/prop-functions.ts).
- Mantine's [MultiSelect documentation](https://mantine.dev/core/multi-select/)
  describes it as an opinionated component with limited features and recommends
  building advanced controls with
  [Combobox](https://mantine.dev/core/combobox/). `renderOption` only replaces
  the content of an existing option. The `filter` callback filters and sorts
  options; it is not a dropdown content slot.
- In the pinned [Mantine 9.7.4 MultiSelect source](https://github.com/mantinedev/mantine/blob/9.7.4/packages/%40mantine/core/src/components/MultiSelect/MultiSelect.tsx),
  MultiSelect creates its own Combobox store and OptionsDropdown. It supplies
  Combobox children itself, so `comboboxProps.children` cannot insert a header
  or footer. Mantine's
  [OptionsDropdown](https://github.com/mantinedev/mantine/blob/9.7.4/packages/%40mantine/core/src/components/Combobox/OptionsDropdown/OptionsDropdown.tsx)
  owns the option list, filtering, empty state and scrolling.
- `Combobox.Header` and `Combobox.Footer` are available when composing a
  Combobox directly, but MultiSelect does not expose a documented way to place
  either in its internal dropdown. Changing `renderOption` instead nests
  content in a real option, which remains subject to option submission and
  keyboard handling.

## Alternatives

| Approach                                                           | Advantages                                                                                                        | Disadvantages                                                                                                                                                                                                                                                                                                                                                   |
| ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Add a dropdown slot or bulk-selection API to Mantine               | Retains a single owner of dropdown, focus, selection and filtering; best opportunity for long-term compatibility. | Requires a Mantine change and a future DMC upgrade; availability and semantics are not guaranteed.                                                                                                                                                                                                                                                              |
| Compose a new control with public Combobox primitives              | Full control of header, accessible keyboard interactions and bulk behavior.                                       | Reimplements MultiSelect selection, pills, search, clear, disabled/read-only, styles and other behavior; must track future Mantine changes. Outside this task's constraints.                                                                                                                                                                                    |
| Add a separate adjacent button and update the controlled value     | No synthetic option and no fork; an application can implement a narrower, explicit bulk action.                   | Not a native dropdown control. Input blur closes the dropdown and clears search in Mantine, complicating keyboard use and filtered selection. Correctly matching custom filters, `limit`, groups and hidden picked options requires a separate view of Mantine's filtering and selection semantics. It also must respect DMC debounce and programmatic updates. |
| Inject a synthetic option or put a button in `renderOption`        | Appears inside the existing dropdown.                                                                             | Options are treated as actual values by Mantine. Avoiding collisions and preventing selection, callback leakage and incorrect keyboard or screen-reader behavior requires intercepting internal control flow; custom filters and empty results can hide the control.                                                                                            |
| Use DOM insertion, internal contexts or override Combobox handlers | May appear to work with a particular release.                                                                     | Depends on private rendering details or replaces handlers responsible for normal selection. Fragile across updates and incompatible with the requested maintenance constraints.                                                                                                                                                                                 |

An application-specific external button can still be useful when the data and
selection rules are known, but it does not satisfy the requested generic,
filtered, keyboard-accessible native feature.

## Behavior requiring a future design

- **Search and custom filters:** apply the same eligible set for mouse and
  keyboard, retain selections outside that set, and avoid using a stale query
  after blur. DMC supports function-valued custom filters. Mantine also applies
  `limit` and `hidePickedOptions`; whether a bulk action covers all matching
  options or only rendered options must be defined explicitly, especially when
  selected options are hidden.
- **Disabled and read-only:** do not add disabled options; decide explicitly
  whether already-selected disabled options are untouched. Disable the bulk
  action when the whole input is disabled or read-only.
- **Maximum values:** Mantine prevents individual additions once `maxValues` is
  reached. A bulk operation needs a documented, deterministic policy when not
  all matches fit, including how a subsequent toggle behaves.
- **Controlled state and clear:** publish only real values through the normal
  Dash `value` path, preserve programmatic changes and existing debounce
  semantics, and leave the clear button independent.
- **Keyboard and accessibility:** provide an identifiable control with an
  accessible name and state, usable without a mouse while preserving the
  current search. Do not nest an interactive button inside an option.
- **Data:** support grouped options and unusual string values without reserving
  a sentinel. Mantine validates and rejects duplicate option values; a future
  implementation should preserve that behavior rather than silently deduplicate.

## Validation and follow-up

The investigation inspected the installed `@mantine/core` 9.7.4 declarations
and implementation, as well as the documented API. Existing MultiSelect tests:
`python -m pytest tests/combobox/test_multi_select.py tests/combobox/test_multi_select_debounce.py -q`
completed with **5 passed and 1 skipped**.

The baseline `tsc --noEmit` check failed in installed Mantine declaration files:
the installed React type definitions lack several event handler types, and the
configured TypeScript libraries lack `ReadonlySetLike`. Prettier's check of the
unchanged MultiSelect wrapper also reported formatting differences. Neither
failure is caused by this investigation; no production code was changed.

Revisit when Mantine exposes a supported dropdown slot or bulk selection
mechanism. At that point, test filtered and unfiltered selection, partial and
maximum-limited selection, disabled options, groups, unusual values, clear,
programmatic updates, debounce, and keyboard and screen-reader interaction.
