"""SessionStart hook: what waits for the assistant in this repository's
requirements. It reads with the plugin's own engine, so a plugin update takes
effect at the next session, before the repository's copy is refreshed. Prints
nothing when nothing waits, writes no file, and never fails a session."""
# implements: ARCH-OPENPAGE-083
# implements: REQ-ANSWERS-1200
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
sys.dont_write_bytecode = True      # the plugin folder may be read-only
AT_ONCE = 10


def note(start):
    """The text for the assistant, or "" when nothing waits."""
    from reqmap_engine.answers import unsorted_questions, waiting_answers
    from reqmap_engine.config import apply_config, load_config
    from reqmap_engine.openpage import find_repo
    from reqmap_engine.parse import load_requirements
    reqs_dir, _root = find_repo(start)
    if not reqs_dir:
        return ""
    apply_config(load_config(reqs_dir, []), problems=[])
    reqs = load_requirements(reqs_dir)
    old, given = unsorted_questions(reqs), waiting_answers(reqs)
    if not old and not given:
        return ""
    lines = ["Requirement Manager: work that waits in {}.".format(reqs_dir)]
    if given:
        lines.append("- {} answer(s) the user gave on the review page are not in the rules yet: {}."
                     .format(len(given), _ids(given)))
    if old:
        lines.append("- {} question(s) were written before the current rule for questions: {}."
                     .format(len(old), _ids(old)))
    steps = os.path.normpath(os.path.join(
        HERE, "..", "skills", "requirement-manager", "references", "assistant-steps.md"))
    lines.append(
        "Do this without waiting to be asked. First do what the user asks for in this session; "
        "then say in one line that you are going on with it, apply the answers and sort at most {} questions, as \"Applying "
        "answers\" and \"Sorting old questions\" in {} say. Leave the changes uncommitted, and "
        "end with the table of what happened to each.".format(AT_ONCE, steps))
    return "\n".join(lines)


def _ids(rows):
    ids = list(dict.fromkeys(row[0] for row in rows))
    more = len(ids) - AT_ONCE
    return ", ".join(ids[:AT_ONCE]) + (" and {} more".format(more) if more > 0 else "")


if __name__ == "__main__":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        text = note(os.environ.get("CLAUDE_PROJECT_DIR") or ".")
        if text:
            print(text)
    except Exception:  # a broken corpus is the gate's to report, not a session's
        pass
