# Status: done

- **Tests:** `16 passed in 29.07s` (`uv run pytest`). One of them needs the downloaded data and is skipped without it.
- **Demo:** `uv run licencesort demo` (offline, about a second, writes `demo/index.html`)

| Criterion | Evidence |
|---|---|
| 1. Kind and broad answer | `test_made_up_licences`, `test_one_added_line_changes_the_kind` |
| 2. Sentences from the text | `test_reasons_come_from_the_text`, `test_shown_reasons_are_strict` |
| 3. Closest known licence | `test_near_copy_is_recognised`, `test_known_list_fits_together` |
| 4. Not sure, too short | `test_not_sure_is_said`, `test_command_line` |
| 5. Demo | `test_demo_page_is_self_contained` |
| 6. Measured on unseen owners | `scripts/final.py`, `src/licencesort/data/results.json`, `test_no_owner_on_both_sides` |

## Known gaps

- 42 of the 224 licences it called open had limits on use (6 of 61 when it was sure).
- It almost never names source-available or free with limits on use correctly.
