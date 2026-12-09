# -*- coding: utf-8 -*-
"""
Checks translated Android resources before they reach the build.

Usage:
    python ceviri_denetim.py <res dir>

<res dir> holds values/ (the English source) and values-XX/ folders. Exit code 1 when an error
is found. The same file runs in the translation repository's pull request check and in
ceviri_repo.py import, so a broken translation stops in both places.

Errors (aapt or a crash at run time would follow):
  - the file is not well-formed XML
  - a placeholder (%1$s, %d ...) the source does not have: String.format throws
  - a placeholder of the source is missing (plural forms may drop it: "one notification")
  - an unescaped apostrophe outside a quoted string: aapt rejects it
  - an unescaped double quote inside a string: aapt silently drops it
  - a value starting with @ or ? where the source has text: aapt looks up a resource
Warnings: names the source no longer has.
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

FILES = ["strings.xml", "arrays.xml", "plurals.xml", "izinler.xml", "menu_siralama.xml", "native_role_announce.xml", "rotor_groups.xml", "web_portu.xml", "help_strings.xml", "bd_overrides.xml"]
# No space flag: "75% of media volume" is text, not "% o".
SPEC = re.compile(r"%(?:(\d+)\$)?[-#+0,(]*\d*(?:\.\d+)?([a-zA-Z%])")


def placeholders(text):
    """Placeholders as {(argument index, conversion)}; unnumbered ones count up from 1."""
    found = set()
    auto = 0
    for m in SPEC.finditer(text or ""):
        conv = m.group(2)
        if conv in "%n":
            continue
        if m.group(1):
            found.add((int(m.group(1)), conv.lower()))
        else:
            auto += 1
            found.add((auto, conv.lower()))
    return found


def text_of(el):
    return "".join(el.itertext())


def entries(path):
    """{key: (text, is_plural_form)} for every translatable value in the file."""
    out = {}
    root = ET.parse(path).getroot()
    for el in root:
        name = el.get("name")
        if not name or el.get("translatable") == "false":
            continue
        if el.tag == "string":
            out[name] = (text_of(el), False)
        elif el.tag == "string-array":
            for i, item in enumerate(el.findall("item")):
                out["%s[%d]" % (name, i)] = (text_of(item), False)
        elif el.tag == "plurals":
            for item in el.findall("item"):
                out["%s{%s}" % (name, item.get("quantity"))] = (text_of(item), True)
    return out


def source_for(key, source):
    """(source text, placeholders a translation may use), or (None, None) when the source lacks the key."""
    if "{" in key:
        # Every form of a plural gets the same arguments, so any form may use any of them
        # (the English "one" says "one item", a translation may say "%2$d item").
        base = key.split("{")[0] + "{"
        forms = [t for k, (t, _) in source.items() if k.startswith(base)]
        if not forms:
            return None, None
        allowed = set()
        for t in forms:
            allowed |= placeholders(t)
        return source.get(key, source.get(base + "other}", (forms[0],)))[0], allowed
    if key in source:
        return source[key][0], placeholders(source[key][0])
    return None, None


def check(res):
    errors = []
    warnings = []
    source = {}
    for f in FILES:
        p = os.path.join(res, "values", f)
        if os.path.exists(p):
            source.update(entries(p))
    for folder in sorted(glob.glob(os.path.join(res, "values-*"))):
        loc = os.path.basename(folder)
        for f in FILES:
            p = os.path.join(folder, f)
            if not os.path.exists(p):
                continue
            where = "%s/%s" % (loc, f)
            try:
                items = entries(p)
            except ET.ParseError as e:
                errors.append("%s: not well-formed XML: %s" % (where, e))
                continue
            for key, (text, plural) in items.items():
                src, want = source_for(key, source)
                if src is None and "[" in key and key.split("[")[0] + "[0]" in source:
                    # Keyword lists may be longer than the English one; extra items are checked like the first.
                    src, want = source_for(key.split("[")[0] + "[0]", source)
                if src is None:
                    warnings.append("%s: %s is not in the source" % (where, key))
                    continue
                # A source without placeholders is read with getString(id) and never formatted:
                # "75%" is plain text there, and a "%s" in the translation is spoken as is.
                have = placeholders(text)
                if want:
                    extra = have - want
                    if extra:
                        errors.append("%s: %s has placeholders the source lacks: %s" % (where, key, fmt(extra)))
                    missing = want - have
                    if missing and not plural:
                        errors.append("%s: %s lost placeholders: %s" % (where, key, fmt(missing)))
                elif re.search(r"%(\d+\$)?[sd]", text) and not re.search(r"%(\d+\$)?[sd]", src):
                    errors.append("%s: %s has %s but the source is not formatted, it is read out as is" % (where, key, re.search(r"%(\d+\$)?[sd]", text).group(0)))
                quoted = len(text) >= 2 and text[0] == '"' and text[-1] == '"'
                if not quoted and re.search(r"(?<!\\)'", text):
                    errors.append("%s: %s has an apostrophe without a backslash (write \\')" % (where, key))
                # aapt drops a bare " as a quoting toggle: 'say "2"' would be read as 'say 2'.
                if not quoted and re.search(r'(?<!\\)"', text):
                    errors.append('%s: %s has a double quote without a backslash (write \\")' % (where, key))
                if text[:1] in "@?" and src[:1] not in "@?":
                    errors.append("%s: %s starts with %s (write \\%s)" % (where, key, text[:1], text[:1]))
    return errors, warnings


def fmt(specs):
    return ", ".join("%%%d$%s" % s for s in sorted(specs))


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    errors, warnings = check(sys.argv[1])
    for w in warnings:
        print("warning: " + w)
    for e in errors:
        print("error: " + e)
    print("%d errors, %d warnings" % (len(errors), len(warnings)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
