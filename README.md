# Lightning translations

Translations of the Lightning screen reader for Android. Everything a user hears or reads in
the app comes from the files here, in 30+ languages. Corrections and new languages are welcome.

## How to help

### On Weblate (no git needed)

Open **https://www.zg-productions.com/amaln_translate/projects/lightning/**, sign in with your
GitHub account, pick your language and translate or fix sentences one by one. Weblate sends the
changes to this repository as a pull request.

### On GitHub

1. Fork this repository and edit the files of your language (see below).
2. Open a pull request. An automatic check runs on it; fix what it reports.

## Where the texts are

| Path | What it holds |
|---|---|
| `res/values/` | The English source. **Do not edit**: it is updated from the app. |
| `res/values-XX/` | One folder per language, `XX` is the language code (`values-ar` Arabic, `values-pt-rBR` Brazilian Portuguese). |
| `strings.xml` | Almost every text of the app. |
| `izinler.xml` | The "Set up permissions" screen. |
| `plurals.xml` | Texts with a number ("3 notifications"). |
| `arrays.xml` | Nothing to translate: lists that point at texts in `strings.xml`. |
| `menu_siralama.xml`, `rotor_groups.xml`, `native_role_announce.xml`, `web_portu.xml` | Smaller screens. |
| `res/raw/changelog_XX.html` | "What's new" notes of each release. |

A missing text falls back to English, so a partial translation is fine.

## Rules

- Change only the text between `>` and `</string>`. Never change `name="..."`.
- Keep the placeholders: `%1$s`, `%2$d`, `%d`, `%s`, `%1$.1f` are filled in by the app (a
  name, a number). You may move them inside the sentence, but not drop or add them.
- Write an apostrophe as `\'` (`l\'écran`) and a double quote as `\"` (`say \"2\"`): a bare
  `"` is silently dropped by Android. Start a text with `\@` or `\?` if it begins with `@` or
  `?`. On Weblate, just type the characters; it adds the backslashes for you.
- Leave out strings marked `translatable="false"`; they are not shown to users.
- Word lists are one text with the words separated by `|`: `assistant_yes_keywords` is
  `yes|confirm|ok`. They are the words the assistant listens for (`assistant_*`) and the words
  found on call buttons (`voip_metin_*`). Write the words people really say or see in your
  language, as many as you like; they do not need to match the English ones one to one.
- In `plurals.xml` use the forms your language has (`zero`, `one`, `two`, `few`, `many`,
  `other`). `other` is always required.
- Screen reader users hear these texts: prefer short, plain sentences, and put the important
  word first.

## Check locally

```
python tools/check.py res
```

It reports broken XML, lost or extra placeholders and unescaped apostrophes, the same way the
pull request check does.
